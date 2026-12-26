"""
Tests for the Mark on a Site Built from Staging Data

`deploy.yml` puts `staging-data.txt` in a site built from Fisqua staging's
export. Both upload scripts have to upload it before any other file, so a
bucket whose upload stopped partway is marked too, and their copy mode has
to refuse a bucket that holds it, before anything is written.

Version: v1.4.0
"""

import argparse
import importlib.util
from pathlib import Path

import pytest

DEPLOY = Path(__file__).resolve().parents[1]
MARKER = "staging-data.txt"


@pytest.fixture(params=["upload-to-b2.py", "upload-to-r2.py"])
def script(request, s3_client, monkeypatch):
    spec = importlib.util.spec_from_file_location("uploader", DEPLOY / request.param)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "_build_s3_client", lambda *a, **k: s3_client)
    return module


def args(**given):
    return argparse.Namespace(**{
        "prefix": "", "diff": True, "dry_run": False, "no_delete": False,
        "confirm_deletes": True, "concurrency": 2, "copy_from": None, **given})


def keys(s3_client, bucket):
    return {o["Key"] for o in s3_client.list_objects_v2(Bucket=bucket).get("Contents", [])}


def test_copy_refuses_a_marked_bucket(script, s3_client, src_bucket, dst_bucket, capsys):
    for key in ("index.html", MARKER):
        s3_client.put_object(Bucket=src_bucket, Key=key, Body=b"test")
    s3_client.put_object(Bucket=dst_bucket, Key="live.html", Body=b"live")
    with pytest.raises(SystemExit) as stop:
        script._main_copy_mode(args(copy_from=src_bucket, bucket=dst_bucket), None, "k", "s")
    assert stop.value.code == 1
    assert "test data" in capsys.readouterr().err
    assert keys(s3_client, dst_bucket) == {"live.html"}


def test_copy_takes_an_unmarked_bucket(script, s3_client, src_bucket, dst_bucket):
    s3_client.put_object(Bucket=src_bucket, Key="index.html", Body=b"site")
    script._main_copy_mode(args(copy_from=src_bucket, bucket=dst_bucket), None, "k", "s")
    assert keys(s3_client, dst_bucket) == {"index.html"}


def test_the_mark_is_uploaded_first_and_removed_by_the_next_deploy(
        script, s3_client, dst_bucket, tmp_path, monkeypatch):
    for name in ("a.css", "index.html", MARKER, "z.js"):
        (tmp_path / name).write_text(name)
    sent = []
    upload = script.upload_file
    monkeypatch.setattr(script, "upload_file",
                        lambda s3, bucket, path, key, *a: (sent.append(key), upload(s3, bucket, path, key, *a))[1])
    script._main_upload_mode(args(source_dir=str(tmp_path), bucket=dst_bucket), None, "k", "s")
    assert sent[0] == MARKER and len(sent) == 4
    (tmp_path / MARKER).unlink()
    script._main_upload_mode(args(source_dir=str(tmp_path), bucket=dst_bucket), None, "k", "s")
    assert MARKER not in keys(s3_client, dst_bucket)


@pytest.mark.parametrize("fails", ["upload", "delete"])
def test_the_mark_stays_when_the_next_deploy_is_incomplete(
        script, s3_client, dst_bucket, tmp_path, monkeypatch, fails):
    for key in ("old.html", MARKER):
        s3_client.put_object(Bucket=dst_bucket, Key=key, Body=b"test")
    for name in ("a.css", "index.html"):
        (tmp_path / name).write_text(name)
    if fails == "upload":
        upload = script.upload_file

        def failing(s3, bucket, path, key, *a):
            if key == "index.html":
                raise RuntimeError("refused")
            return upload(s3, bucket, path, key, *a)
        monkeypatch.setattr(script, "upload_file", failing)
    else:
        remove = script.delete_keys_batch
        monkeypatch.setattr(script, "delete_keys_batch", lambda s3, bucket, names: (
            (0, 1, [("old.html", "refused")]) if "old.html" in names else remove(s3, bucket, names)))
    try:
        script._main_upload_mode(args(source_dir=str(tmp_path), bucket=dst_bucket), None, "k", "s")
    except SystemExit:
        pass
    assert MARKER in keys(s3_client, dst_bucket)


def test_the_mark_stays_when_a_copy_over_it_is_incomplete(
        script, s3_client, src_bucket, dst_bucket, monkeypatch):
    s3_client.put_object(Bucket=src_bucket, Key="index.html", Body=b"site")
    for key in ("index.html", MARKER):
        s3_client.put_object(Bucket=dst_bucket, Key=key, Body=b"test")
    copy = script.copy_objects_batch
    copy_args = args(copy_from=src_bucket, bucket=dst_bucket)
    monkeypatch.setattr(script, "copy_objects_batch", lambda *a, **k: {
        "copied": 0, "failed": 1, "failed_keys": [("index.html", "refused")]})
    try:
        script._main_copy_mode(copy_args, None, "k", "s")
    except SystemExit:
        pass
    assert MARKER in keys(s3_client, dst_bucket)
    monkeypatch.setattr(script, "copy_objects_batch", copy)
    script._main_copy_mode(copy_args, None, "k", "s")
    assert keys(s3_client, dst_bucket) == {"index.html"}


def test_the_workflow_writes_the_same_name():
    text = (DEPLOY.parent / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
    assert f"> public/{MARKER}" in text
    assert text.index(f"> public/{MARKER}") < text.index("id: upload")
