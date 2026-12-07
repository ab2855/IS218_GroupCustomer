"""SQLite storage and a local command-line prototype for the staff queue."""

import argparse
import sqlite3
from contextlib import closing

BIKE_TYPES = ("city", "road", "other")
ALLOWED_CHANGES = {
    "Pending review": {"Accepted", "Declined"},
    "Accepted": {"Completed"},
    "Declined": set(),
    "Completed": set(),
}
NEXT_STEPS = {
    "Pending review": "Shop staff will review the inquiry.",
    "Accepted": "Ask shop staff to arrange a repair time.",
    "Declined": "Contact shop staff if you have questions.",
    "Completed": "Check with shop staff about pickup.",
}


def open_database(path):
    database = sqlite3.connect(path)
    database.row_factory = sqlite3.Row
    try:
        with database:
            database.execute("""
                CREATE TABLE IF NOT EXISTS inquiries (
                    id INTEGER PRIMARY KEY,
                    rider_label TEXT NOT NULL,
                    bike_type TEXT NOT NULL,
                    problem TEXT NOT NULL,
                    preferred_day TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Pending review'
                )
            """)
    except sqlite3.Error:
        database.close()
        raise
    return database


def create_inquiry(database, rider_label, bike_type, problem, preferred_day=""):
    """Save validated input and return the new inquiry ID."""
    rider_label = rider_label.strip()
    problem = problem.strip()
    preferred_day = preferred_day.strip()

    if not rider_label:
        raise ValueError("Enter a fictional rider label.")
    if bike_type not in BIKE_TYPES:
        raise ValueError("Choose city, road, or other.")
    if not 1 <= len(problem) <= 240:
        raise ValueError("Enter a problem description of 1 to 240 characters.")
    if len(preferred_day) > 40:
        raise ValueError("Use at most 40 characters for the preferred day.")

    with database:
        result = database.execute(
            """INSERT INTO inquiries (rider_label, bike_type, problem, preferred_day)
               VALUES (?, ?, ?, ?)""",
            (rider_label, bike_type, problem, preferred_day),
        )
        return result.lastrowid


def list_inquiries(database):
    return database.execute("SELECT * FROM inquiries ORDER BY id").fetchall()


def get_inquiry(database, inquiry_id):
    """Load the saved record used by both browser and CLI handoffs."""
    inquiry = database.execute(
        "SELECT * FROM inquiries WHERE id = ?", (inquiry_id,)
    ).fetchone()
    if inquiry is None:
        raise ValueError("Inquiry ID not found.")
    return inquiry


def update_status(database, inquiry_id, new_status):
    with database:
        inquiry = database.execute(
            "SELECT status FROM inquiries WHERE id = ?", (inquiry_id,)
        ).fetchone()
        if inquiry is None:
            raise ValueError("Inquiry ID not found.")
        previous_status = inquiry["status"]
        if new_status not in ALLOWED_CHANGES[previous_status]:
            raise ValueError(f"Cannot change {previous_status} to {new_status}.")

        result = database.execute(
            "UPDATE inquiries SET status = ? WHERE id = ? AND status = ?",
            (new_status, inquiry_id, previous_status),
        )
        if result.rowcount != 1:
            raise ValueError("The inquiry changed. List the queue and try again.")


def main():
    parser = argparse.ArgumentParser(description="Bench & Bolt staff queue")
    parser.add_argument("--db", default="bench-and-bolt.sqlite3", help="SQLite file")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="Add one fictional inquiry for testing")
    add = commands.add_parser("add", help="Enter a fictional repair inquiry")
    add.add_argument("rider")
    add.add_argument("bike_type", choices=BIKE_TYPES)
    add.add_argument("problem")
    add.add_argument("--preferred-day", default="")
    commands.add_parser("list", help="Show saved inquiries")
    details = commands.add_parser("show", help="Show the handoff for one inquiry")
    details.add_argument("id", type=int)
    status = commands.add_parser("status", help="Update a saved inquiry")
    status.add_argument("id", type=int)
    status.add_argument("new_status", choices=("Accepted", "Declined", "Completed"))

    options = parser.parse_args()
    try:
        with closing(open_database(options.db)) as database:
            if options.command == "demo":
                inquiry_id = create_inquiry(
                    database, "Rider A", "city", "Loose chain", "Friday"
                )
                print(f"Inquiry #{inquiry_id}: Pending review")
            elif options.command == "add":
                inquiry_id = create_inquiry(
                    database,
                    options.rider,
                    options.bike_type,
                    options.problem,
                    options.preferred_day,
                )
                print(f"Inquiry #{inquiry_id}: Pending review")
            elif options.command == "list":
                inquiries = list_inquiries(database)
                if not inquiries:
                    print("No repair inquiries yet.")
                for inquiry in inquiries:
                    print(
                        f"#{inquiry['id']} | {inquiry['status']} | "
                        f"{inquiry['rider_label']} | {inquiry['bike_type']} | "
                        f"{inquiry['problem']}"
                    )
                    if inquiry["preferred_day"]:
                        print(f"  Requested day: {inquiry['preferred_day']}")
            elif options.command == "show":
                inquiry = get_inquiry(database, options.id)
                print(f"Inquiry #{inquiry['id']}: {inquiry['status']}")
                print(f"Rider: {inquiry['rider_label']}")
                print(f"Bike: {inquiry['bike_type']}")
                print(f"Problem: {inquiry['problem']}")
                if inquiry["preferred_day"]:
                    print(
                        f"Requested day (preference only): {inquiry['preferred_day']}"
                    )
                print(NEXT_STEPS[inquiry["status"]])
            else:
                update_status(database, options.id, options.new_status)
                print(f"Inquiry #{options.id}: {options.new_status}")
    except (ValueError, sqlite3.Error) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
