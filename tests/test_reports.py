"""Exercise the host handler and the same checker shipped to all three clients."""
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bumblebee", root / "__init__.py")
plugin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)

REPORT = """# Sakura Marginalia
The scan found no match.
## What we checked
We read the scan from May 1.
## What the evidence shows
The scan checked ten tools. None were on the list.
## What still needs a check
It may have missed some tools. We have no proof of a server check.
## What to do next
1. Check which tools you added since May 1.
2. Scan those tools if you made a change."""
HARD = "Check the authentication configuration with your administrator."


class ReportChecks(unittest.TestCase):
    def test_plain_report(self):
        result = plugin.check(REPORT)
        self.assertEqual(result["status"], "pass", result)
        self.assertEqual(result["action_count"], 2)

    def test_steps_must_pass_on_their_own(self):
        draft = REPORT.split("1. Check")[0] + "1. " + HARD
        result = plugin.check(draft)
        self.assertEqual(result["status"], "revise")
        self.assertLessEqual(result["grades"]["report"], 6)
        self.assertGreater(result["grades"]["actions"], 6)

    def test_lead_is_scored(self):
        lead = ("Comprehensive administrative authorization assessments require independent "
                "verification of authentication configurations, organizational responsibilities "
                "and infrastructure dependencies before establishing operational compliance.")
        draft = REPORT.replace("The scan found no match.", lead)
        self.assertGreater(plugin.check(draft)["grades"]["report"], 6)

    def test_no_pass_for_missing_or_extra_actions(self):
        for draft in [REPORT.split("1. Check")[0], REPORT + "\n3. Check it.\n4. Ask for help."]:
            self.assertEqual(plugin.check(draft)["status"], "revise")

    def test_unavailable_and_unrelated_chat(self):
        with patch.object(plugin.subprocess, "run", side_effect=OSError) as runner:
            self.assertIsNone(plugin.check_final("Tell me about Sakura Marginalia."))
            runner.assert_not_called()
            self.assertIn("could not run", plugin.check_final(REPORT))
