"""
Tests for Deletions that the Store Refuses

Backblaze can refuse a deletion because it is getting too many requests.
These tests check that `deploy/upload-to-b2.py` tries the refused ones again,
fewer at a time, that it does not do so when a great many have failed, and
that its summary line counts failed deletions apart from failed uploads, so
the workflow can tell that every file of the site was uploaded.

Version: v1.4.1
"""

import argparse
import threading

import pytest


class RefusingClient:
    """Refuses each key's deletion the given number of times, then allows it."""

    def __init__(self, client, refusals):
        self.client, self.refusals = client, dict(refusals)
        self.calls = []
        self.lock = threading.Lock()

    def __getattr__(self, name):
        return getattr(self.client, name)

    def delete_object(self, Bucket, Key):
        with self.lock:
            self.calls.append(Key)
            refuse = self.refusals.get(Key, 0) > 0
            if refuse:
                self.refusals[Key] -= 1
        if refuse:
            raise RuntimeError("SlowDown")
        return self.client.delete_object(Bucket=Bucket, Key=Key)


@pytest.fixture
def waits(upload_to_b2, monkeypatch):
    waited = []
    monkeypatch.setattr(upload_to_b2.time, "sleep", waited.append)
    return waited


def fill(s3_client, bucket, names):
    for name in names:
        s3_client.put_object(Bucket=bucket, Key=name, Body=b"old")


def left(s3_client, bucket):
    return {o["Key"] for o in s3_client.list_objects_v2(Bucket=bucket).get("Contents", [])}


def test_refused_deletions_are_tried_again(upload_to_b2, s3_client, dst_bucket, waits):
    fill(s3_client, dst_bucket, "abcd")
    client = RefusingClient(s3_client, {"a": 1, "b": 2})
    assert upload_to_b2.delete_keys_batch(client, dst_bucket, list("abcd")) == (4, 0, [])
    assert left(s3_client, dst_bucket) == set()
    # Only the refused keys are sent again, after a longer wait each time.
    assert sorted(client.calls) == ["a", "a", "b", "b", "b", "c", "d"]
    assert waits == list(upload_to_b2.DELETE_RETRY_WAITS[:2])
    assert waits == sorted(waits)


def test_retries_send_fewer_at_a_time(upload_to_b2, s3_client, dst_bucket, waits, monkeypatch):
    pools = []
    real = upload_to_b2.ThreadPoolExecutor
    monkeypatch.setattr(upload_to_b2, "ThreadPoolExecutor",
                        lambda max_workers: (pools.append(max_workers), real(max_workers=max_workers))[1])
    upload_to_b2.delete_keys_batch(RefusingClient(s3_client, {"a": 1}), dst_bucket, ["a", "b"])
    assert pools == [100, upload_to_b2.DELETE_RETRY_CONCURRENCY]


def test_a_deletion_always_refused_is_reported_once(upload_to_b2, s3_client, dst_bucket, waits):
    fill(s3_client, dst_bucket, "ab")
    client = RefusingClient(s3_client, {"a": 99})
    assert upload_to_b2.delete_keys_batch(client, dst_bucket, ["a", "b"]) == (1, 1, [("a", "SlowDown")])
    assert client.calls.count("a") == 1 + len(upload_to_b2.DELETE_RETRY_WAITS)


def test_a_great_many_failures_are_not_retried(upload_to_b2, s3_client, dst_bucket, waits, monkeypatch):
    monkeypatch.setattr(upload_to_b2, "DELETE_RETRY_LIMIT", 2)
    client = RefusingClient(s3_client, dict.fromkeys("abc", 99))
    deleted, failed, _ = upload_to_b2.delete_keys_batch(client, dst_bucket, list("abc"))
    assert (deleted, failed, waits, len(client.calls)) == (0, 3, [], 3)


def run(upload_to_b2, client, bucket, tmp_path, monkeypatch, copy_from=None, no_delete=False,
        dry_run=False):
    monkeypatch.setattr(upload_to_b2, "_build_s3_client", lambda *a, **k: client)
    args = argparse.Namespace(
        source_dir=str(tmp_path), bucket=bucket, prefix="", diff=True, dry_run=dry_run,
        no_delete=no_delete, confirm_deletes=True, concurrency=2, copy_from=copy_from)
    mode = upload_to_b2._main_copy_mode if copy_from else upload_to_b2._main_upload_mode
    try:
        mode(args, "e", "k", "s")
    except SystemExit as stop:
        return stop.code
    return 0


def summary(capsys):
    return [line for line in capsys.readouterr().out.splitlines() if line.startswith("r2-upload ")][-1]


def test_the_summary_counts_failed_deletions_apart(
        upload_to_b2, s3_client, dst_bucket, tmp_path, waits, monkeypatch, capsys):
    (tmp_path / "index.html").write_text("new")
    fill(s3_client, dst_bucket, ["old.html"])
    client = RefusingClient(s3_client, {"old.html": 99})
    assert run(upload_to_b2, client, dst_bucket, tmp_path, monkeypatch) == 1
    line = summary(capsys)
    assert " failed=1 " in line and line.endswith(" delete_failed=1")
    # The next deploy finds the same file again and deletes it.
    assert run(upload_to_b2, s3_client, dst_bucket, tmp_path, monkeypatch) == 0
    assert "delete_failed" not in summary(capsys)
    assert left(s3_client, dst_bucket) == {"index.html"}


def test_copy_mode_counts_them_too(
        upload_to_b2, s3_client, src_bucket, dst_bucket, tmp_path, waits, monkeypatch, capsys):
    fill(s3_client, src_bucket, ["index.html"])
    fill(s3_client, dst_bucket, ["old.html"])
    client = RefusingClient(s3_client, {"old.html": 99})
    assert run(upload_to_b2, client, dst_bucket, tmp_path, monkeypatch, copy_from=src_bucket) == 1
    assert summary(capsys).endswith(" delete_failed=1")


def test_a_failed_copy_holds_back_the_deletions(
        upload_to_b2, s3_client, src_bucket, dst_bucket, tmp_path, waits, monkeypatch, capsys):
    fill(s3_client, src_bucket, ["index.html"])
    fill(s3_client, dst_bucket, ["old.css"])
    monkeypatch.setattr(upload_to_b2, "copy_objects_batch", lambda *a, **k: {
        "copied": 0, "failed": 1, "failed_keys": [("index.html", "refused")]})
    assert run(upload_to_b2, s3_client, dst_bucket, tmp_path, monkeypatch, copy_from=src_bucket) == 1
    assert left(s3_client, dst_bucket) == {"old.css"}
    assert "delete_failed" not in summary(capsys)


def test_a_copy_told_not_to_delete_does_not(
        upload_to_b2, s3_client, src_bucket, dst_bucket, tmp_path, waits, monkeypatch, capsys):
    fill(s3_client, src_bucket, ["index.html"])
    fill(s3_client, dst_bucket, ["other.html"])
    assert run(upload_to_b2, s3_client, dst_bucket, tmp_path, monkeypatch,
               copy_from=src_bucket, no_delete=True, dry_run=True) == 0
    out = capsys.readouterr().out
    assert "would_delete=0 " in out and " delete=0" in out
    assert run(upload_to_b2, s3_client, dst_bucket, tmp_path, monkeypatch,
               copy_from=src_bucket, no_delete=True) == 0
    assert left(s3_client, dst_bucket) == {"index.html", "other.html"}
