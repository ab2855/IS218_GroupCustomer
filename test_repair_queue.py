import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from repair_queue import create_inquiry, list_inquiries, open_database


class StaffQueueTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db_path = Path(directory.name) / "test.sqlite3"

    def run_queue(self, *arguments):
        script = Path(__file__).with_name("repair_queue.py")
        return subprocess.run(
            [sys.executable, str(script), "--db", str(self.db_path), *arguments],
            capture_output=True,
            text=True,
        )

    def test_staff_entry_rejects_blank_and_survives_restart(self):
        created = self.run_queue(
            "add", "Rider Q", "city", "Loose chain", "--preferred-day", "Friday"
        )
        self.assertEqual(created.returncode, 0, created.stderr)
        self.assertIn("Inquiry #1: Pending review", created.stdout)
        queue = self.run_queue("list")
        self.assertEqual(queue.returncode, 0, queue.stderr)
        self.assertIn(
            "#1 | Pending review | Rider Q | city | Loose chain", queue.stdout
        )
        self.assertIn("Requested day: Friday", queue.stdout)

        invalid = self.run_queue("add", "Rider R", "city", " ")
        self.assertEqual(invalid.returncode, 1)
        self.assertIn("problem description", invalid.stderr)
        reopened = self.run_queue("list")
        self.assertEqual(reopened.returncode, 0, reopened.stderr)
        self.assertEqual(reopened.stdout, queue.stdout)

    def test_workflow_persists_across_processes(self):
        self.assertEqual(
            self.run_queue(
                "add", "Rider A", "city", "Loose chain", "--preferred-day", "Friday"
            ).returncode,
            0,
        )
        pending = self.run_queue("list")
        self.assertEqual(pending.returncode, 0)
        self.assertIn(
            "#1 | Pending review | Rider A | city | Loose chain", pending.stdout
        )
        self.assertIn("Requested day: Friday", pending.stdout)

        rejected = self.run_queue("status", "1", "Completed")
        self.assertEqual(rejected.returncode, 1)
        self.assertIn("Cannot change Pending review to Completed.", rejected.stderr)
        self.assertEqual(self.run_queue("list").stdout, pending.stdout)

        self.assertEqual(self.run_queue("status", "1", "Accepted").returncode, 0)
        accepted = self.run_queue("show", "1")
        self.assertEqual(accepted.returncode, 0, accepted.stderr)
        self.assertIn("Inquiry #1: Accepted", accepted.stdout)
        self.assertIn("Requested day (preference only): Friday", accepted.stdout)
        self.assertIn("Ask shop staff to arrange a repair time.", accepted.stdout)

        self.assertEqual(self.run_queue("status", "1", "Completed").returncode, 0)
        handoff = self.run_queue("show", "1")
        self.assertEqual(handoff.returncode, 0, handoff.stderr)
        self.assertIn("Inquiry #1: Completed", handoff.stdout)
        self.assertIn("Problem: Loose chain", handoff.stdout)
        self.assertIn("Check with shop staff about pickup.", handoff.stdout)
        self.assertEqual(self.run_queue("show", "1").stdout, handoff.stdout)
        completed = self.run_queue("list")
        self.assertIn("#1 | Completed | Rider A | city | Loose chain", completed.stdout)
        self.assertEqual(self.run_queue("status", "1", "Accepted").returncode, 1)
        self.assertEqual(self.run_queue("list").stdout, completed.stdout)

    def test_declined_is_final(self):
        self.assertEqual(self.run_queue("demo").returncode, 0)
        self.assertEqual(self.run_queue("status", "1", "Declined").returncode, 0)
        self.assertEqual(self.run_queue("status", "1", "Accepted").returncode, 1)
        self.assertIn("#1 | Declined", self.run_queue("list").stdout)

    def test_input_boundaries(self):
        with closing(open_database(self.db_path)) as database:
            create_inquiry(database, "Rider A", "city", "x" * 240, "x" * 40)
            invalid_inputs = (
                ("city", "   ", ""),
                ("city", "x" * 241, ""),
                ("city", "Loose chain", "x" * 41),
                ("mountain", "Loose chain", ""),
            )
            for bike_type, problem, preferred_day in invalid_inputs:
                with self.subTest(bike_type=bike_type, length=len(problem)):
                    with self.assertRaises(ValueError):
                        create_inquiry(
                            database, "Rider B", bike_type, problem, preferred_day
                        )
            self.assertEqual(len(list_inquiries(database)), 1)


if __name__ == "__main__":
    unittest.main()
