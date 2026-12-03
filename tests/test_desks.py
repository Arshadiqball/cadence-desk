import contextlib
import importlib.util
import io
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "cadence-router",
    "daily-desk",
    "reply-desk",
    "day-close",
    "weekly-desk",
    "proof-calendar",
    "community-match",
    "pipeline-board",
    "approval-log",
    "monthly-desk",
    "client-one-pager",
    "renewal-roll",
)


def load(name):
    script = ROOT / "skills" / name / "scripts" / "check.py"
    spec = importlib.util.spec_from_file_location(f"gate_{name.replace('-', '_')}", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def example(name, filename="input.json"):
    path = ROOT / "skills" / name / "examples" / filename
    return json.loads(path.read_text(encoding="utf-8"))


class DeskTests(unittest.TestCase):
    def test_examples_pass(self):
        for name in SKILLS:
            result = load(name).check(example(name))
            self.assertTrue(result["pass"], (name, result["violations"]))

    def test_router_week(self):
        router = load("cadence-router")
        friday = router.check(example("cadence-router", "friday.json"))
        self.assertEqual(friday["desk"], "weekly-desk")
        self.assertEqual(
            friday["also"],
            ["proof-calendar", "community-match", "pipeline-board", "approval-log"],
        )
        self.assertEqual(friday["reason"], "Friday is the weekly desk.")

        month = router.check(example("cadence-router", "month-open.json"))
        self.assertEqual(month["desk"], "monthly-desk")
        self.assertEqual(month["also"], ["client-one-pager", "renewal-roll"])
        self.assertEqual(month["reads"], ["ledger", "hours file"])

        thursday = router.check(example("cadence-router"))
        self.assertEqual(thursday["desk"], "daily-desk")
        self.assertEqual(thursday["also"], ["reply-desk"])
        self.assertEqual(thursday["reason"], "A working day before Friday is the daily desk.")

        closing = example("cadence-router", "friday.json")
        closing["part"] = "close"
        closed = router.check(closing)
        self.assertEqual(closed["desk"], "weekly-desk")
        self.assertIn("day-close", closed["also"])
        self.assertFalse(router.check({"date": "2026-12-04", "weekday_start": "monday", "month_close": "first-working-day", "part": "night"})["pass"])

    def test_router_edges(self):
        router = load("cadence-router")

        def route(day):
            return router.check({"date": day, "weekday_start": "monday", "month_close": "first-working-day"})

        self.assertEqual(route("2026-05-01")["desk"], "monthly-desk")
        self.assertNotIn("proof-calendar", route("2026-05-01")["also"])
        sunday = route("2026-02-01")
        self.assertEqual(sunday["desk"], "daily-desk")
        self.assertEqual(sunday["reason"], "Saturday and Sunday stay on the daily desk.")
        self.assertEqual(route("2026-02-02")["desk"], "monthly-desk")
        self.assertEqual(route("2026-12-05")["desk"], "daily-desk")

        broken = router.check({"date": "Thursday", "weekday_start": "sunday", "month_close": "first-working-day"})
        self.assertFalse(broken["pass"])
        self.assertIsNone(broken["desk"])
        self.assertTrue(any("YYYY-MM-DD" in item for item in broken["violations"]))
        self.assertTrue(any("weekday_start" in item for item in broken["violations"]))

    def test_companions_exist(self):
        for name in SKILLS:
            self.assertTrue((ROOT / "skills" / name / "SKILL.md").is_file())

    def test_added_desks_reject_a_mismatch(self):
        reply = load("reply-desk")
        packet = example("reply-desk")
        packet["replies"][0]["reply"] = "Happy to talk whenever you are free."
        self.assertIn("reply does not address the enquiry", reply.check(packet)["violations"])

        close = load("day-close")
        packet = example("day-close")
        packet["carry"][0]["due"] = "2026-12-03"
        self.assertIn("due date is not after today", close.check(packet)["violations"])

        match = load("community-match")
        packet = example("community-match")
        packet["next"] = {"id": "01", "community": "Python Developers"}
        self.assertIn("community does not admit that market", match.check(packet)["violations"])

        board = load("pipeline-board")
        packet = example("pipeline-board")
        packet["deals"] = [row for row in packet["deals"] if row["stage"] != "won"]
        self.assertIn("won deal is still in the notes", board.check(packet)["violations"])

        approval = load("approval-log")
        packet = example("approval-log")
        packet["posts"][0]["status"] = "live"
        packet["posts"][0]["note"] = "Harbour Travel Desk is pending."
        packet["posts"][0]["community"] = "Harbour Travel Desk"
        self.assertIn("live note is missing", approval.check(packet)["violations"])

        renewal = load("renewal-roll")
        packet = example("renewal-roll")
        packet["renewals"] = []
        self.assertIn("renewal date is still in the ledger", renewal.check(packet)["violations"])

    def test_daily_rejects_invented_lines(self):
        gate = load("daily-desk")
        packet = example("daily-desk")
        packet["unanswered"][0]["who"] = "Unknown Clinic"
        result = gate.check(packet)
        self.assertFalse(result["pass"])
        self.assertIn("who is not in the notes", result["violations"])

        packet = example("daily-desk")
        packet["follow_up"]["due"] = "2026-12-01"
        self.assertIn("due date is before today", gate.check(packet)["violations"])

        packet = example("daily-desk")
        packet["unanswered"] = []
        self.assertIn("unanswered enquiry is still in the notes", gate.check(packet)["violations"])

        packet = example("daily-desk")
        packet["follow_up"]["action"] = "Reply with revenue today"
        self.assertIn("banned phrase in the sheet", gate.check(packet)["violations"])

        packet = example("daily-desk")
        packet["calls"] = []
        self.assertIn("call time is still in the notes", gate.check(packet)["violations"])

        packet = example("daily-desk")
        packet["follow_up"]["action"] = "Reply to Harbour Clinic +601151437521"
        self.assertTrue(any("phone number" in item for item in gate.check(packet)["violations"]))

    def test_weekly_rejects_a_used_community(self):
        gate = load("weekly-desk")
        packet = example("weekly-desk")
        packet["week_of"] = "2026-12-03"
        self.assertIn("week_of must be a Monday", gate.check(packet)["violations"])

        packet = example("weekly-desk")
        packet["communities_used"] = ["AI Innovators Network"]
        self.assertIn("community already has a proof", gate.check(packet)["violations"])

        packet = example("weekly-desk")
        packet["proposals"] = []
        self.assertIn("proposal is still in the notes", gate.check(packet)["violations"])

        packet = example("weekly-desk")
        packet["stalled"][0]["owner"] = "Nia"
        self.assertIn("owner is not on the roster", gate.check(packet)["violations"])

    def test_monthly_hours_file(self):
        gate = load("monthly-desk")
        packet = example("monthly-desk")
        packet["hours_file"] = False
        result = gate.check(packet)
        self.assertIn("unbilled stays empty without an hours file", result["violations"])
        self.assertIn("hours file line is missing", result["violations"])

        packet = example("monthly-desk")
        packet["hours_file"] = False
        packet["unbilled"] = []
        packet["ledger"] += " Hours file was not provided."
        self.assertTrue(gate.check(packet)["pass"], gate.check(packet)["violations"])

        packet = example("monthly-desk")
        packet["unbilled"][0]["hours"] = 99
        self.assertIn("hours are not in the ledger", gate.check(packet)["violations"])

        packet = example("monthly-desk")
        packet["priorities"] = packet["priorities"][:2]
        self.assertIn("priorities must be three lines", gate.check(packet)["violations"])

    def test_proof_calendar(self):
        gate = load("proof-calendar")
        packet = example("proof-calendar")
        packet["log"].append({"id": "09", "community": "North Motors Group", "on": "2026-12-03"})
        self.assertIn("community already has a proof", gate.check(packet)["violations"])

        packet = example("proof-calendar")
        packet["next"] = {"id": "01", "community": "Second Motors Desk", "on": "2026-12-05"}
        self.assertTrue(gate.check(packet)["pass"], gate.check(packet)["violations"])

        packet = example("proof-calendar")
        packet["next"]["community"] = "North Motors Group"
        self.assertIn("community already has a proof", gate.check(packet)["violations"])

        packet = example("proof-calendar")
        packet["next"]["id"] = "99"
        self.assertIn("next id is not in the catalog", gate.check(packet)["violations"])

        packet = example("proof-calendar")
        packet["next"]["on"] = "2026-12-01"
        self.assertIn("date order", gate.check(packet)["violations"])

        catalog = json.loads(
            (ROOT / "skills" / "proof-calendar" / "examples" / "catalog.json").read_text(encoding="utf-8")
        )["catalog"]
        self.assertEqual(
            [row["id"] for row in catalog],
            ["01", "03", "05", "07", "09", "11", "13", "15", "17", "19", "21", "23", "25", "27", "29"],
        )
        full = {
            "catalog": catalog,
            "log": [],
            "next": {"id": "01", "community": "Sample Desk", "on": "2026-12-04"},
        }
        self.assertTrue(gate.check(full)["pass"], gate.check(full)["violations"])

    def test_client_amount_stays_blank(self):
        gate = load("client-one-pager")
        packet = example("client-one-pager")
        packet["invoice"]["amount"] = 40
        self.assertIn("amount stays blank until it is verified", gate.check(packet)["violations"])

        packet = example("client-one-pager")
        packet["invoice"]["verified"] = True
        packet["invoice"]["amount"] = 40
        packet["verified_amounts"] = []
        self.assertIn("amount is not in the verified list", gate.check(packet)["violations"])

        packet = example("client-one-pager")
        packet["invoice"]["verified"] = True
        packet["invoice"]["amount"] = 40
        packet["verified_amounts"] = [40]
        self.assertIn("amount is not in the ledger", gate.check(packet)["violations"])

        packet = example("client-one-pager")
        line = "Shipped the listing reply flow for Pin Homes at sam@example.com."
        packet["ledger"] += " " + line
        packet["shipped"] = [line]
        self.assertIn("email in shipped", gate.check(packet)["violations"])

        packet = example("client-one-pager")
        packet["ledger"] += " Invoice amount is 40."
        packet["invoice"] = {"hours": 12, "amount": 40, "verified": True}
        packet["verified_amounts"] = [40]
        self.assertTrue(gate.check(packet)["pass"], gate.check(packet)["violations"])

    def test_cli_usage(self):
        for name in SKILLS:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(load(name).main([]), 2)


if __name__ == "__main__":
    unittest.main()
