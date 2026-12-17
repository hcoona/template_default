"""Report native pytest IDs to the CI command only when loaded with -p."""

import json
import os
from pathlib import Path

import pytest


def pytest_collection_finish(session: pytest.Session) -> None:
    if session.config.option.collectonly:
        cases = [
            (item.nodeid, "models" if item.get_closest_marker("tlc") else "repository")
            for item in session.items
        ]
        Path(os.environ["CI_PYTEST_REPORT"]).write_text(
            json.dumps(cases), encoding="utf-8"
        )


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    # Preserve observations already made even if the process stops mid-suite.
    status = "inconclusive" if hasattr(report, "wasxfail") else report.outcome
    with Path(os.environ["CI_PYTEST_REPORT"]).open("a", encoding="utf-8") as stream:
        print(json.dumps([report.nodeid, report.when, status]), file=stream)
