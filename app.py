"""Local, staff-facing browser interface for the persistent repair queue."""

import argparse
import hmac
import os
import secrets
import sqlite3
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from repair_queue import (
    ALLOWED_CHANGES,
    BIKE_TYPES,
    NEXT_STEPS,
    create_inquiry,
    get_inquiry,
    list_inquiries,
    open_database,
    update_status,
)

STAFF_NEXT_STEPS = {
    "Pending review": "Review the repair details, then accept or decline this request.",
    "Accepted": "The shop agreed to take the job. Mark it completed when the repair is done.",
    "Declined": "This request is closed. No further status changes are available.",
    "Completed": "This repair is complete. No further status changes are available.",
}
FIELD_ERRORS = {
    "Enter a fictional rider label.": "rider_label",
    "Choose city, road, or other.": "bike_type",
    "Enter a problem description of 1 to 240 characters.": "problem",
    "Use at most 40 characters for the preferred day.": "preferred_day",
}


def _saved_secret(instance_path):
    """Keep local sessions valid across restarts without committing a secret."""
    directory = Path(instance_path)
    directory.mkdir(parents=True, exist_ok=True)
    secret_file = directory / "secret-key"
    try:
        with secret_file.open("x", encoding="utf-8") as output:
            output.write(secrets.token_hex(32))
    except FileExistsError:
        pass
    return secret_file.read_text(encoding="utf-8").strip()


def create_app(database_path=None, test_config=None):
    """Create an app using the same SQLite file and workflow as the CLI."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=str(
            database_path or Path(__file__).with_name("bench-and-bolt.sqlite3")
        ),
        SECRET_KEY=os.environ.get("BENCH_BOLT_SECRET_KEY"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        TRUSTED_HOSTS=["localhost", "127.0.0.1", "[::1]"],
        MAX_CONTENT_LENGTH=16 * 1024,
    )
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"]:
        app.config["SECRET_KEY"] = _saved_secret(app.instance_path)

    def database():
        if "database" not in g:
            g.database = open_database(app.config["DATABASE"])
        return g.database

    @app.teardown_appcontext
    def close_database(error=None):
        connection = g.pop("database", None)
        if connection is not None:
            connection.close()

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return session["csrf_token"]

    @app.before_request
    def protect_forms():
        if request.method == "POST":
            expected = session.get("csrf_token", "")
            supplied = request.form.get("csrf_token", "")
            if not expected or not hmac.compare_digest(
                expected.encode("utf-8"), supplied.encode("utf-8")
            ):
                abort(
                    400, description="This form expired. Reload the page and try again."
                )

    @app.context_processor
    def template_helpers():
        return {"csrf_token": csrf_token}

    @app.after_request
    def response_headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'none'; object-src 'none'; "
            "form-action 'self'; frame-ancestors 'none'"
        )
        return response

    def find_inquiry(inquiry_id):
        try:
            return get_inquiry(database(), inquiry_id)
        except ValueError:
            abort(404)

    def show_details(inquiry, error=None, code=200):
        status = inquiry["status"]
        actions = [
            candidate
            for candidate in ("Accepted", "Declined", "Completed")
            if candidate in ALLOWED_CHANGES[status]
        ]
        return (
            render_template(
                "detail.html",
                inquiry=inquiry,
                actions=actions,
                next_step=STAFF_NEXT_STEPS[status],
                rider_next_step=NEXT_STEPS[status],
                error=error,
            ),
            code,
        )

    @app.get("/")
    def queue():
        inquiries = list_inquiries(database())
        active = sum(
            row["status"] in ("Pending review", "Accepted") for row in inquiries
        )
        return render_template("queue.html", inquiries=inquiries, active=active)

    @app.route("/inquiries/new", methods=["GET", "POST"])
    def new_inquiry():
        values = {
            key: "" for key in ("rider_label", "bike_type", "problem", "preferred_day")
        }
        errors = {}
        if request.method == "POST":
            values = {key: request.form.get(key, "") for key in values}
            try:
                inquiry_id = create_inquiry(database(), **values)
            except ValueError as error:
                message = str(error)
                errors[FIELD_ERRORS.get(message, "problem")] = message
            else:
                flash(f"Inquiry #{inquiry_id} saved. It is ready for review.")
                return redirect(
                    url_for("inquiry_detail", inquiry_id=inquiry_id), code=303
                )
        return (
            render_template(
                "intake.html", values=values, errors=errors, bike_types=BIKE_TYPES
            ),
            400 if errors else 200,
        )

    @app.get("/inquiries/<int:inquiry_id>")
    def inquiry_detail(inquiry_id):
        return show_details(find_inquiry(inquiry_id))

    @app.post("/inquiries/<int:inquiry_id>/status")
    def change_status(inquiry_id):
        find_inquiry(inquiry_id)
        try:
            update_status(database(), inquiry_id, request.form.get("new_status", ""))
        except ValueError as error:
            return show_details(find_inquiry(inquiry_id), str(error), code=400)
        flash(f"Inquiry #{inquiry_id} is now {request.form['new_status']}.")
        return redirect(url_for("inquiry_detail", inquiry_id=inquiry_id), code=303)

    @app.errorhandler(400)
    def bad_request(error):
        return render_template(
            "error.html", title="Please reload this page", message=error.description
        ), 400

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "error.html",
            title="Inquiry not found",
            message="This inquiry is not in the saved queue.",
        ), 404

    @app.errorhandler(413)
    def too_large(error):
        return render_template(
            "error.html",
            title="That entry is too long",
            message="Shorten the entry and submit it again.",
        ), 413

    @app.errorhandler(sqlite3.Error)
    def unavailable(error):
        app.logger.error("Queue storage is unavailable: %s", type(error).__name__)
        return render_template(
            "error.html",
            title="The queue is unavailable",
            message="Check the local database and try again.",
        ), 503

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Bench & Bolt local staff app")
    parser.add_argument(
        "--db", help="SQLite file (defaults to bench-and-bolt.sqlite3 beside app.py)"
    )
    parser.add_argument(
        "--port", type=int, default=5000, help="Local port (default: 5000)"
    )
    options = parser.parse_args()
    create_app(options.db).run(host="127.0.0.1", port=options.port, debug=False)
