"""HTTP integration checks for staff intake and the persistent repair queue."""

import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import closing
from html.parser import HTMLParser
from pathlib import Path

from werkzeug.security import generate_password_hash

from app import create_app
from repair_queue import list_inquiries, open_database


class FormFields(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.inputs = {}
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "input" and "name" in attributes:
            self.inputs[attributes["name"]] = attributes.get("value", "")


class StaffAppTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db_path = Path(directory.name) / "staff.sqlite3"
        self.config = {
            "TESTING": True,
            "SECRET_KEY": "test-only-session-key",
            "OWNER_PASSWORD_HASH": generate_password_hash("synthetic-owner-password"),
        }
        self.app = create_app(self.db_path, self.config)
        self.client = self.app.test_client()
        with self.client.session_transaction() as login:
            login["owner"] = True
            login["owner_until"] = time.time() + 1800

    def token(self, path="/inquiries/new", client=None):
        client = client or self.client
        response = client.get(path)
        self.assertEqual(response.status_code, 200)
        fields = FormFields(response.get_data(as_text=True))
        self.assertTrue(fields.inputs.get("csrf_token"))
        return fields.inputs["csrf_token"]

    def saved(self):
        with closing(open_database(self.db_path)) as database:
            return [dict(row) for row in list_inquiries(database)]

    def add(self, **changes):
        data = {
            "rider_label": "Rider Web",
            "bike_type": "city",
            "problem": "Loose chain",
            "preferred_day": "Friday",
            "csrf_token": self.token(),
        }
        data.update(changes)
        return self.client.post("/inquiries/new", data=data)

    def change_status(self, status, inquiry_id=1):
        return self.client.post(
            f"/inquiries/{inquiry_id}/status",
            data={"new_status": status, "csrf_token": self.token()},
        )

    def assert_details_and_queue(self, expected_status):
        for path in ("/", "/inquiries/1"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                html = response.get_data(as_text=True)
                for expected in ("Rider Web", "Loose chain", "Friday", expected_status):
                    self.assertIn(expected, html)

    def assert_handoff_matches_cli(self, expected_status, expected_message):
        """A fresh CLI process must show the same saved browser inquiry."""
        shown = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("repair_queue.py")),
                "--db",
                str(self.db_path),
                "show",
                "1",
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(shown.returncode, 0, shown.stderr)
        for line in (
            f"Inquiry #1: {expected_status}",
            "Rider: Rider Web",
            "Bike: city",
            "Problem: Loose chain",
            "Requested day (preference only): Friday",
            expected_message,
        ):
            self.assertIn(line, shown.stdout)
        details = self.client.get("/inquiries/1")
        self.assertEqual(details.status_code, 200)
        html = details.get_data(as_text=True)
        for value in (
            "Rider Web",
            "Loose chain",
            "Friday",
            expected_status,
            expected_message,
        ):
            self.assertIn(value, html)

    def test_intake_saves_and_links_to_same_details_in_queue(self):
        empty = self.client.get("/")
        self.assertEqual(empty.status_code, 200)
        self.assertEqual(self.saved(), [])
        response = self.add()
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["Location"], "/inquiries/1")
        self.assertEqual(
            self.saved(),
            [
                {
                    "id": 1,
                    "rider_label": "Rider Web",
                    "bike_type": "city",
                    "problem": "Loose chain",
                    "preferred_day": "Friday",
                    "status": "Pending review",
                }
            ],
        )
        self.assert_details_and_queue("Pending review")
        self.assertIn(
            'href="/inquiries/1"', self.client.get("/").get_data(as_text=True)
        )

    def test_saved_details_and_status_survive_app_restart(self):
        self.assertEqual(self.add().status_code, 303)
        self.assertEqual(self.change_status("Accepted").status_code, 303)
        before = self.saved()
        restarted = create_app(self.db_path, self.config).test_client()
        with restarted.session_transaction() as login:
            login["owner"] = True
            login["owner_until"] = time.time() + 1800
        for path in ("/", "/inquiries/1"):
            response = restarted.get(path)
            self.assertEqual(response.status_code, 200)
            html = response.get_data(as_text=True)
            self.assertIn("Rider Web", html)
            self.assertIn("Loose chain", html)
            self.assertIn("Friday", html)
            self.assertIn("Accepted", html)
        self.assertEqual(self.saved(), before)

    def test_browser_entry_and_handoff_match_cli_across_workflow(self):
        self.assertEqual(self.add().status_code, 303)
        expected = (
            ("Pending review", "Shop staff will review the inquiry."),
            ("Accepted", "Ask shop staff to arrange a repair time."),
            ("Completed", "Check with shop staff about pickup."),
        )
        for status, message in expected:
            with self.subTest(status=status):
                if status != "Pending review":
                    self.assertEqual(self.change_status(status).status_code, 303)
                self.assert_handoff_matches_cli(status, message)

    def test_invalid_input_creates_no_record_and_keeps_other_fields(self):
        invalid = (
            {"rider_label": " "},
            {"bike_type": "mountain"},
            {"problem": " "},
            {"problem": "x" * 241},
            {"preferred_day": "x" * 41},
        )
        for changes in invalid:
            with self.subTest(changes=changes):
                response = self.add(**changes)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(self.saved(), [])
                html = response.get_data(as_text=True)
                if "rider_label" not in changes:
                    self.assertEqual(
                        FormFields(html).inputs["rider_label"], "Rider Web"
                    )
                if "problem" not in changes:
                    self.assertIn("Loose chain", html)

    def test_boundary_values_accepted_and_optional_day_can_be_blank(self):
        response = self.add(problem="x" * 240, preferred_day="x" * 40)
        self.assertEqual(response.status_code, 303)
        response = self.add(
            rider_label="Rider Other", bike_type="other", preferred_day=""
        )
        self.assertEqual(response.status_code, 303)
        rows = self.saved()
        self.assertEqual(len(rows[0]["problem"]), 240)
        self.assertEqual(len(rows[0]["preferred_day"]), 40)
        self.assertEqual(rows[1]["preferred_day"], "")

    def test_invalid_direct_status_post_preserves_entire_record(self):
        self.assertEqual(self.add().status_code, 303)
        before = self.saved()
        for status in ("Completed", "Unknown", "Pending review", ""):
            with self.subTest(status=status):
                response = self.change_status(status)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(self.saved(), before)
        self.assert_details_and_queue("Pending review")

    def test_accepted_can_complete_and_completed_is_final(self):
        self.assertEqual(self.add().status_code, 303)
        self.assertEqual(self.change_status("Accepted").status_code, 303)
        self.assert_details_and_queue("Accepted")
        self.assertEqual(self.change_status("Completed").status_code, 303)
        self.assert_details_and_queue("Completed")
        before = self.saved()
        for status in ("Accepted", "Declined", "Pending review", "Completed"):
            with self.subTest(status=status):
                self.assertEqual(self.change_status(status).status_code, 400)
                self.assertEqual(self.saved(), before)

    def test_declined_is_final(self):
        self.assertEqual(self.add().status_code, 303)
        self.assertEqual(self.change_status("Declined").status_code, 303)
        self.assert_details_and_queue("Declined")
        self.assert_handoff_matches_cli(
            "Declined", "Contact shop staff if you have questions."
        )
        before = self.saved()
        self.assertEqual(self.change_status("Accepted").status_code, 400)
        self.assertEqual(self.saved(), before)

    def test_unknown_inquiry_returns_not_found(self):
        self.assertEqual(self.client.get("/inquiries/999").status_code, 404)
        response = self.change_status("Accepted", inquiry_id=999)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.saved(), [])

    def test_missing_or_wrong_csrf_rejected_without_creating_record(self):
        data = {
            "rider_label": "Rider Web",
            "bike_type": "city",
            "problem": "Loose chain",
        }
        self.token()
        for token in (None, "not-the-session-token"):
            with self.subTest(token=token):
                attempted = dict(data)
                if token is not None:
                    attempted["csrf_token"] = token
                response = self.client.post("/inquiries/new", data=attempted)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(self.saved(), [])

    def test_status_requires_csrf_and_another_session_cannot_reuse_token(self):
        self.assertEqual(self.add().status_code, 303)
        before = self.saved()
        response = self.client.post(
            "/inquiries/1/status", data={"new_status": "Accepted"}
        )
        self.assertEqual(response.status_code, 400)
        other_client = self.app.test_client()
        stolen = self.token()
        response = other_client.post(
            "/inquiries/1/status", data={"new_status": "Accepted", "csrf_token": stolen}
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.saved(), before)

    def test_user_text_is_escaped_in_queue_and_details(self):
        rider = "Rider <script>alert(1)</script>"
        problem = '<img src=x onerror="alert(1)">'
        self.assertEqual(self.add(rider_label=rider, problem=problem).status_code, 303)
        for path in ("/", "/inquiries/1"):
            with self.subTest(path=path):
                html = self.client.get(path).get_data(as_text=True)
                self.assertNotIn("<script>", html)
                self.assertNotIn("<img src=x", html)
                self.assertIn("&lt;script&gt;", html)
                self.assertIn("&lt;img", html)
        self.assertEqual(self.saved()[0]["problem"], problem)


class CustomerOwnerTests(unittest.TestCase):
    setUp = StaffAppTests.setUp
    token = StaffAppTests.token
    saved = StaffAppTests.saved
    change_status = StaffAppTests.change_status

    def test_customer_cannot_read_queue_or_change_status(self):
        visitor = self.app.test_client()
        self.assertEqual(visitor.get("/owner").status_code, 303)
        self.assertEqual(visitor.get("/inquiries/1").status_code, 303)
        csrf = self.token("/customer", visitor)
        response = visitor.post(
            "/inquiries/1/status", data={"csrf_token": csrf, "new_status": "Accepted"}
        )
        self.assertEqual(response.status_code, 303)
        self.assertEqual(self.saved(), [])

    def test_customer_receipt_survives_restart_without_exposing_other_records(self):
        visitor = self.app.test_client()
        response = visitor.post(
            "/customer",
            data={
                "csrf_token": self.token("/customer", visitor),
                "rider_label": "Rider Public",
                "bike_type": "city",
                "problem": "Loose chain",
                "preferred_day": "Friday",
            },
        )
        self.assertEqual(response.status_code, 303)
        receipt = response.headers["Location"]
        self.assertIn("Pending review", visitor.get(receipt).get_data(as_text=True))
        self.assertEqual(visitor.get("/customer/receipt/guessed").status_code, 404)
        self.assertEqual(self.change_status("Accepted").status_code, 303)
        restarted = create_app(self.db_path, self.config).test_client()
        self.assertIn("Accepted", restarted.get(receipt).get_data(as_text=True))
        self.assertEqual(restarted.get("/owner").status_code, 303)

    def test_owner_login_wrong_password_expiry_and_logout(self):
        visitor = self.app.test_client()
        csrf = self.token("/owner/login", visitor)
        self.assertEqual(
            visitor.post(
                "/owner/login", data={"csrf_token": csrf, "password": "wrong"}
            ).status_code,
            401,
        )
        csrf = self.token("/owner/login", visitor)
        self.assertEqual(
            visitor.post(
                "/owner/login",
                data={"csrf_token": csrf, "password": "synthetic-owner-password"},
            ).status_code,
            303,
        )
        self.assertEqual(visitor.get("/owner").status_code, 200)
        with visitor.session_transaction() as login:
            login["owner_until"] = time.time() - 1
        self.assertEqual(visitor.get("/owner").status_code, 303)


if __name__ == "__main__":
    unittest.main()
