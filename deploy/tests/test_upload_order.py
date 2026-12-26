#!/usr/bin/env python3
"""
Tests for the order of a site upload: every other file, then the HTML.

A page names its scripts by an address that carries a content version
(`/js/place.js?v=87bd53a7ceab`), and browsers keep a script for seven days.
If a new page is live before its scripts are, a browser stores the old
script under the new address and keeps it after the deploy. These tests run
the whole upload mode against the moto mock and check that:

  - no HTML upload starts until every other upload has finished;
  - when another file fails, no HTML is uploaded and nothing is deleted, so
    the pages already live keep the files they name;
  - when a page fails, nothing is deleted either.

Version: v1.4.0
"""

import argparse
import threading
import time

import pytest

BUCKET = "zasqua-site-test"
PAGES = {"index.html", "co-x/index.html", "co-y/index.html"}
ASSETS = {"js/place.js", "js/header.js", "css/main.abc.css", "data/places.json"}
ORPHAN = "css/main.old.css"


class RecordingClient:
    """Pass calls to the mock client, and note when each PUT starts and ends."""

    def __init__(self, client, fail=()):
        self._client = client
        self._fail = set(fail)
        self._lock = threading.Lock()
        self.events = []

    def __getattr__(self, name):
        return getattr(self._client, name)

    def put_object(self, **kwargs):
        key = kwargs["Key"]
        with self._lock:
            self.events.append(("start", key))
        if not key.endswith(".html"):
            time.sleep(0.02)  # a page sent too early would start in this gap
        if key in self._fail:
            raise RuntimeError("upload refused")
        with self._lock:
            result = self._client.put_object(**kwargs)
            self.events.append(("end", key))
        return result


@pytest.fixture
def run(upload_to_b2, s3_client, dst_bucket, tmp_path, monkeypatch):
    """Return a function that uploads a small site, with some keys failing."""
    for key in PAGES | ASSETS:
        path = tmp_path / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"new {key}")
    s3_client.put_object(Bucket=dst_bucket, Key="index.html", Body=b"old")
    s3_client.put_object(Bucket=dst_bucket, Key=ORPHAN, Body=b"old")

    def _run(fail=()):
        client = RecordingClient(s3_client, fail)
        monkeypatch.setattr(upload_to_b2, "_build_s3_client",
                            lambda *a, **k: client)
        args = argparse.Namespace(
            source_dir=str(tmp_path), bucket=dst_bucket, prefix="", diff=True,
            dry_run=False, no_delete=False, confirm_deletes=True, concurrency=4)
        code = 0
        try:
            upload_to_b2._main_upload_mode(args, "e", "k", "s")
        except SystemExit as exc:
            code = exc.code
        live = {o["Key"]: s3_client.get_object(Bucket=dst_bucket, Key=o["Key"])["Body"].read()
                for o in s3_client.list_objects_v2(Bucket=dst_bucket)["Contents"]}
        return code, client.events, live

    return _run


def test_no_page_starts_before_every_other_file_has_finished(run, capsys):
    code, events, live = run()
    assert code == 0
    first_page = min(i for i, (what, key) in enumerate(events)
                     if what == "start" and key in PAGES)
    assert {key for what, key in events[:first_page] if what == "end"} == ASSETS
    assert set(live) == PAGES | ASSETS
    # Each file is sent once, the connection test's included.
    assert sorted(k for what, k in events if what == "start") == sorted(PAGES | ASSETS)
    assert "uploaded=7 " in capsys.readouterr().out


@pytest.mark.parametrize("failing", sorted(ASSETS))
def test_a_failed_file_holds_back_the_pages_and_the_deletes(run, capsys, failing):
    code, events, live = run(fail={failing})
    assert code == 1
    assert not any(key in PAGES for _, key in events)
    assert live["index.html"] == b"old"
    assert ORPHAN in live
    out = capsys.readouterr()
    # The first file sent is the connection test, which ends the run.
    assert "held=3" in out.out or "Connection test FAILED" in out.err


def test_a_failed_page_holds_back_the_deletes(run, capsys):
    code, _, live = run(fail={"co-x/index.html"})
    assert code == 1
    assert live["index.html"] == b"new index.html"
    assert ORPHAN in live
    assert "failed=1" in capsys.readouterr().out


def test_pages_last_keeps_every_file(upload_to_b2):
    files = [("a", "index.html", ""), ("b", "js/a.js", ""), ("c", "x/index.HTML", ""), ("d", "x.json", "")]
    assets, pages = upload_to_b2.split_pages(files)
    assert [k for _, k, _ in assets] == ["js/a.js", "x.json"]
    assert [k for _, k, _ in pages] == ["index.html", "x/index.HTML"]
