"""Configure the local demo owner; never commit the resulting instance file."""

import getpass
from pathlib import Path

from werkzeug.security import generate_password_hash

if __name__ == "__main__":
    password = getpass.getpass("Choose an owner password (12+ characters): ")
    confirmation = getpass.getpass("Confirm owner password: ")
    if len(password) < 12 or password != confirmation:
        raise SystemExit(
            "Use 12+ characters and matching passwords. Nothing was saved."
        )
    folder = Path(__file__).with_name("instance")
    folder.mkdir(exist_ok=True)
    (folder / "owner-password.hash").write_text(
        generate_password_hash(password), encoding="utf-8"
    )
    print("Owner access configured. Run python app.py.")
