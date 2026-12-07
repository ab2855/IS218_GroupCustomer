# Bench & Bolt staff repair queue

A local staff app for a fictional bike repair shop. Enter repair inquiries, find saved details, and accept, decline, or complete a request. The browser app and command-line tool share the same SQLite storage and validation rules.

## Run the browser app

Use Python 3.12 or newer. From this folder on Windows:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe app.py
```

On macOS or Linux:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python app.py
```

Open [the local staff queue](http://127.0.0.1:5000). Choose **New inquiry**, enter a fictional rider label, and save. The saved detail page links back to the queue. Stop with Ctrl+C; use the same command again to restart. Saved records remain in `bench-and-bolt.sqlite3` beside `app.py`.

To use another database or port:

```sh
python app.py --db review.sqlite3 --port 5001
```

This prototype runs on this computer for a trusted coordinator. Use fictional records. It has no user login or public deployment; keep it on the default loopback address. Its local session key is generated in the ignored `instance/` folder. Form tokens, local host validation, escaped templates, and server-side workflow validation protect the local form flow.

## Rules

- City, road, and other bike types are supported.
- Rider label and problem are required. A trimmed problem is 1–240 characters; the optional requested day is at most 40 characters.
- New inquiries start **Pending review**. Staff may accept or decline pending inquiries, then complete accepted work. Declined and completed inquiries are final.
- A requested day records a preference, not a booked appointment.

The CLI still works without installing packages:

```sh
python repair_queue.py --db review.sqlite3 add "Rider A" city "Loose chain" --preferred-day Friday
python repair_queue.py --db review.sqlite3 list
python repair_queue.py --db review.sqlite3 show 1
```

## Checks

Use your virtual environment's Python for these commands:

```sh
python -m unittest -v
python -m ruff check .
python -m ruff format --check .
python compare_status_patterns.py
```

The 16-test suite exercises CLI persistence and validation plus HTTP intake, queue/details, shared rider handoffs, status rules, app restart, request tokens, and HTML escaping. The pattern experiment compares actual State classes against the production transition table for all 16 status pairs. GitHub Actions runs these commands on pushes and pull requests. See [VERIFICATION.md](VERIFICATION.md) for the observed local and fork CI results and remaining browser checks.

## Classmate review

The [feedback issue](https://github.com/ab2855/IS218_GroupCustomer/issues/1) distinguishes AI-executed checks from a human usability review. After starting the app, give a classmate this task without coaching:

> Enter a fictional city-bike repair inquiry, then find it in the repair queue. Tell us whether you succeeded, where you hesitated, and roughly how many seconds it took.

Record the actual observations in the issue. The team replies with a decision and links the change and checks. Have the classmate retry any changed interaction before closing the issue. Do not fill in a time or personal experience before the person tries it.

The shared [project record](PROJECT-RECORD.md) tracks scope, ownership, decisions, and evidence.
