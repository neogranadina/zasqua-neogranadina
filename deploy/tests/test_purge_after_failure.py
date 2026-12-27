"""
Tests for the Upload Step's Outputs in the Deploy Workflow

These tests run the shell code of the "Deploy site" step in
`.github/workflows/deploy.yml` with a stand-in for the uploader, and read
what the step writes to GITHUB_OUTPUT. The purge step reads `changed` from
there, so the output has to be right when the upload fails as well: files
already in the bucket are new, and Cloudflare would go on serving old copies
of them.

The code is taken from the workflow file itself, so the tests follow any
edit to it. `${{ … }}` expressions are replaced as GitHub would replace them.

Version: v1.4.0
"""

import os
import re
import subprocess
import textwrap
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "deploy.yml"
OK = "[10:00:00] Connection test OK: 80ms"


def step(step_id):
    """The text of one step, from its id to the next step."""
    text = WORKFLOW.read_text(encoding="utf-8")
    return re.search(rf"        id: {step_id}\n.*?(?=\n      - name: )", text, re.S).group(0)


def run_upload(tmp_path, log, status, dry_run="false"):
    code = textwrap.dedent(step("upload").split("        run: |\n", 1)[1])
    values = {"inputs.dry_run": dry_run, "inputs.target_bucket": "zasqua-staging"}
    code = re.sub(r"\$\{\{ (.*?) \}\}", lambda m: values.get(m.group(1), ""), code)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (tmp_path / "said.txt").write_text(log + "\n", encoding="utf-8")
    fake = bin_dir / "python3"
    fake.write_text(f"#!/bin/sh\ncat said.txt\nexit {status}\n", encoding="utf-8")
    fake.chmod(0o755)
    output = tmp_path / "output"
    output.touch()
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}",
           "GITHUB_OUTPUT": str(output), "STORAGE_BACKEND": "r2"}
    done = subprocess.run(["bash", "-e", "-c", code], cwd=tmp_path, env=env, capture_output=True)
    changed = re.search(r"^changed=(.*)$", output.read_text(encoding="utf-8"), re.M)
    return done.returncode, changed and changed.group(1)


@pytest.mark.parametrize("log, status, expected", [
    (f"{OK}\nr2-upload uploaded=5 skipped=1 deleted=0 failed=0", 0, "true"),
    ("r2-upload uploaded=0 skipped=6 deleted=0 failed=0", 0, "false"),
    # part of the upload failed
    (f"{OK}\nr2-upload uploaded=5 skipped=1 deleted=0 failed=2", 1, "true"),
    # stopped with no summary: after the first file, while deleting, and
    # before anything
    (OK, 1, "true"),
    ("r2-upload no changes detected, skipping connection test", 1, "true"),
    ("Error: credentials must be set", 1, "false"),
])
def test_changed_is_reported_and_the_status_kept(tmp_path, log, status, expected):
    assert run_upload(tmp_path, log, status) == (status, expected)


def test_dry_run_changes_nothing(tmp_path):
    log = "r2-upload mode=dry-run would_upload=5 would_delete=0"
    assert run_upload(tmp_path, log, 0, dry_run="true") == (0, "false")


def test_purge_runs_after_a_failed_step():
    condition = re.search(r"^        if: (.*)$", step("purge"), re.M).group(1)
    assert "!cancelled()" in condition
    assert "steps.upload.outputs.changed == 'true'" in condition
    assert "inputs.dry_run != true" in condition
