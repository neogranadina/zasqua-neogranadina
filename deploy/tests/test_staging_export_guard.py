"""
Tests for the Limits on Staging Data in the Deploy Workflow

Fisqua staging holds test values. `.github/workflows/deploy.yml` can build
from its export (`export_bucket=zasqua-export-staging`), but only for the
staging site, and never when it writes the authority records, whose bucket is
production's. These tests evaluate the condition of the step that refuses
such a run, and check that the step comes before every other one and that
the fetch reads the bucket the input names.

Version: v1.4.0
"""

import re
from pathlib import Path

import pytest

TEXT = (Path(__file__).resolve().parents[2] / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
STEPS = TEXT.split("    steps:\n", 1)[1]


def refused(**inputs):
    """The step's condition, with GitHub's operators written as Python's."""
    condition = re.search(r"^        if: (.*)$", STEPS, re.M).group(1)
    condition = condition.replace("&&", "and").replace("||", "or")
    condition = re.sub(r"inputs\.(\w+)", lambda m: repr(inputs[m.group(1)]), condition)
    return bool(eval(condition))  # the text is this repository's own workflow


@pytest.mark.parametrize("bucket, target, authority, expected", [
    ("zasqua-export-staging", "zasqua-staging", False, False),
    ("zasqua-export-staging", "zasqua-site", False, True),
    ("zasqua-export-staging", "zasqua-staging", True, True),
    ("zasqua-export-staging", "any-other", False, True),
    ("zasqua-export", "zasqua-site", True, False),
    ("zasqua-export", "zasqua-staging", False, False),
])
def test_staging_data_reaches_the_staging_site_only(bucket, target, authority, expected):
    assert refused(export_bucket=bucket, target_bucket=target, authority_exports=authority) is expected


def test_the_refusal_is_the_first_step_and_stops_the_run():
    first = STEPS.split("\n      - name: ", 2)[0]
    assert first.startswith("      - name: Refuse staging data")
    assert "exit 1" in first


def test_the_fetch_reads_the_chosen_bucket():
    assert "fetch-export-r2.py --bucket \"${{ inputs.export_bucket || 'zasqua-export' }}\"" in TEXT
