import io
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import yaml


WORKFLOWS = Path(__file__).absolute().parents[1] / ".github" / "workflows"
BJ = timezone(timedelta(hours=8))
NOW = datetime(2026, 12, 13, 11, 37, tzinfo=BJ)


class DailyWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        workflow = yaml.load((WORKFLOWS / "auto-reading.yml").read_text(encoding="utf-8"),
                             Loader=yaml.BaseLoader)
        self.steps = workflow["jobs"]["auto-reading"]["steps"]
        self.guard = self.steps[0]["run"]
        self.run = {"id": 10, "path": ".github/workflows/reading-backup.yml",
                    "run_attempt": 1, "html_url": "https://example.org/run/10"}
        self.step = {"name": "Run WeRead Bot", "started_at": "2026-12-12T22:07:30Z",
                     "conclusion": "success"}

    def decision(self, event: str = "schedule", now: datetime = NOW) -> str:
        def response(request, timeout: int) -> io.StringIO:
            if "/jobs?" in request.full_url:
                data = {"total_count": 1, "jobs": [{"steps": [self.step]}]}
            else:
                data = {"total_count": 1, "workflow_runs": [self.run]}
            return io.StringIO(json.dumps(data))

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "output"
            payload = Path(tmp) / "payload"
            payload.write_text(json.dumps({"head_commit": {"message": "Daily reading request 2026-12-13"}}))
            env = {"GITHUB_EVENT_NAME": event, "GITHUB_EVENT_PATH": str(payload),
                   "GITHUB_API_URL": "https://example.org", "GITHUB_REPOSITORY": "owner/repo",
                   "GITHUB_OUTPUT": str(output), "GITHUB_STEP_SUMMARY": str(Path(tmp) / "summary"),
                   "GITHUB_RUN_ID": "11", "GH_TOKEN": ""}
            with patch.dict(os.environ, env), patch("datetime.datetime", wraps=datetime) as clock, \
                    patch("urllib.request.urlopen", side_effect=response):
                clock.now.return_value = now
                exec(self.guard, {})
            return output.read_text().strip()

    def test_duplicate_from_either_workflow_is_skipped(self) -> None:
        self.assertEqual(self.decision(), "start=false")
        self.run["path"] = ".github/workflows/auto-reading.yml"
        self.assertEqual(self.decision("push"), "start=false")
        self.assertEqual(self.decision("workflow_dispatch"), "start=false")
        self.run.update(id=11, run_attempt=2)
        self.assertEqual(self.decision(), "start=false")

    def test_skips_and_previous_beijing_day_do_not_block(self) -> None:
        self.step["started_at"] = "2026-12-12T15:59:59Z"
        self.assertEqual(self.decision(), "start=true")
        self.step.update(started_at="2026-12-12T23:10:00Z", conclusion="skipped")
        self.assertEqual(self.decision("push"), "start=true")
        self.assertEqual(self.decision("push", NOW + timedelta(days=1)), "start=false")
        self.assertEqual(self.decision("schedule", NOW.replace(hour=5)), "start=false")

    def test_failure_requires_explicit_retry(self) -> None:
        self.step["conclusion"] = "failure"
        self.assertEqual(self.decision("push"), "start=false")
        self.assertEqual(self.decision("workflow_dispatch"), "start=true")

    def test_only_guard_runs_when_duplicate(self) -> None:
        for step in self.steps[1:]:
            self.assertIn("steps.daily.outputs.start == 'true'", step["if"])
