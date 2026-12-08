# Bench & Bolt | Shared project record

## Review 1 · Plan

**Team:** Ashlee and Olu  
**Scenario:** Bench & Bolt, a fictional neighborhood bike repair shop  
**Simulated customer feedback — Maya Chen (paraphrased):** Repair inquiries arrive on paper and in messages. The shop needs one queue to review them and give riders an accurate status.

| Option | Who enters inquiries | Tradeoff |
| --- | --- | --- |
| A · Staff intake (chosen) | Shop coordinator | One staff workflow and one interface. Staff enter each request. |
| B · Rider intake | Riders submit a separate form | Riders can submit directly. A public form and a tested permission boundary add work. |

We chose A because it is easier to build and better serves the shop workers who need to enter and manage repair inquiries. Scope covers staff intake, review, status updates, and saved inquiry details. Rider self-service, appointment booking, payments, quotes, inventory, and automated messages are outside this version.

Customer agreements will be linked in the team's single `customer-kit/CUSTOMER-NOTES.md` once it is added.

## Stories in build order

The team confirmed these four stories. Checks below are planned.

| Story | Expected result | What comes first | Owner | Reviewer |
| --- | --- | --- | --- | --- |
| 1. Enter a repair inquiry as staff | Valid input saves a new ID with **Pending review**. Blank, unsupported, or overlong input creates no record. | Define the fields and storage interface together. | Olu | Ashlee |
| 2. Find a saved inquiry as staff | Queue shows the saved ID, details, and status after an app restart. | Story 1 saves a record. | Ashlee | Olu |
| 3. Decide on a repair as staff | Staff can accept or decline a pending request and complete an accepted one. A direct invalid transition leaves saved data unchanged. | Story 2 can load the saved inquiry. | Ashlee | Olu |
| 4. Check the status and next step as staff | Queue and details show the same saved status. The preferred day is labeled as a request. | Stories 2 and 3 provide the saved record and updated status. | Ashlee | Olu |

Both teammates design the shared fields and how the form connects to storage. Olu builds and checks the form and validation. Ashlee builds and checks storage, the queue, and status changes. Each reviews the other teammate's work.

## Data and status rules

Save a generated inquiry ID, fictional rider label, bike type (`city`, `road`, or `other`), problem description (1–240 nonblank characters), optional preferred-day text (up to 40 characters), current status, and creation order.

- **Pending review → Accepted or Declined**
- **Accepted → Completed**
- **Declined and Completed** are final.
- **Accepted** means the shop agreed to take the job. The preferred day records the rider's preference.

## Proposed technical plan

**Architecture:** Staff form → validation → workflow rules → persistent storage. The queue and details both read the stored record.

| Part | Responsibility |
| --- | --- |
| Form, queue, and details | Collect input, display errors, and show saved information and permitted actions. |
| Validation | Check the required fields, valid bike types, and text length limits. |
| Workflow | Assign the initial status and enforce allowed status changes. |
| Storage | Save and reload inquiries, including after restart. |

Each part has one main responsibility. For the pattern comparison, try a State pattern against a small transition table using the same valid and invalid status tests. Compare readability and how much code each needs before choosing.

| Candidate | Tools and cost | Hosting and privacy |
| --- | --- | --- |
| Local staff app | Candidate stack is Python, Flask, and SQLite. The tools are free and the prototype needs no hosting fee. | Run locally for a trusted coordinator using fictional records. |
| Hosted staff app | Could use the same web framework with persistent storage. Hosting cost depends on the provider and plan. | A publicly reachable version requires tested server-side coordinator permissions and protection for the private queue. |

Stack, hosting, and pattern are proposals for the team to review before coding.

## Planned checks

| Level | Planned checks |
| --- | --- |
| Unit | Accept a city bike with a 240-character description and reject 241 characters, whitespace-only text, and an unknown bike type. Check the 40-character preferred-day limit. Test allowed and rejected status transitions. |
| Integration | Save a fictional inquiry and load it from the queue and detail views. Reject a direct Pending review → Completed attempt and verify the stored record is unchanged. |
| End-to-end | Create a city-bike inquiry for Rider A with a loose chain. Find it, accept it, complete it, restart the app, and confirm the saved details and status match. Try submitting a blank description. |

**If the Python stack is chosen:** Run `python -m pytest`, `python -m ruff check .`, and `python -m ruff format --check .` locally and in CI on pushes and pull requests once configured. Ruff checks common mistakes without running the app. Fix reported issues, rerun the failed command, and verify CI passes. Run phone, keyboard, and classmate checks manually. Commands and CI are proposals pending setup and verification.

- **Phone:** Complete intake and find the saved inquiry at a narrow phone width.
- **Keyboard:** Complete intake using Tab, Shift+Tab, and Enter. Check focus visibility and whether errors are easy to find.
- **Privacy:** Use fictional rider labels and repair details. Keep real names and contact details out of test records.
- **Measure:** Use a stopwatch to record the seconds a classmate takes to enter and locate a valid inquiry. Record where they hesitate.

## Review and evidence

- **AI review:** AI helped compare scope and draft four stories from the kit. The team chose Option A and confirmed the four stories. Review the proposed technical plan before asking for code.
- **Peer task:** Ask a real classmate to enter a city-bike inquiry and find it in the repair list without coaching. Record what confused them in a GitHub issue. Reply with the team's decision to act, investigate, defer, or decline. Link any resulting change and check, then ask the classmate to retry before closing an issue that received a change.
- **Repository:** [IS218_GroupCustomer](https://github.com/ab2855/IS218_GroupCustomer)
- **Current work:** [Local staff queue prototype](repair_queue.py) and [automated tests](test_repair_queue.py). [Starter revision and tests](https://github.com/ab2855/IS218_GroupCustomer/commit/993f83921eb04608d9bd272c8f9bb088d065609c).
- **Real classmate review, issue, resulting change, and retest:** Pending.
- **Changed:** Added an AI-assisted local Python and SQLite prototype for the staff queue. It saves and lists fictional inquiries and enforces status changes.
- **Checked:** See the First Working Slice below for the latest local test results.
- **Next:** Ashlee runs the checks and reviews the code, then coordinates with Olu to connect the staff intake form. Phone and keyboard form checks and CI are pending.

## Run the starter locally

From the repository root with Python 3, run these commands against a fresh demo database. Replace `1` with the ID printed by the demo command if reusing a database.

```sh
python repair_queue.py --db demo.sqlite3 demo
python repair_queue.py --db demo.sqlite3 list
python repair_queue.py --db demo.sqlite3 status 1 Completed
python repair_queue.py --db demo.sqlite3 status 1 Accepted
python repair_queue.py --db demo.sqlite3 status 1 Completed
python repair_queue.py --db demo.sqlite3 list
python -m unittest -v
```

The first attempt to mark the inquiry Completed should fail because it is still Pending review. The starter uses a command-line queue and Python's built-in SQLite and unittest modules so it can run without installing packages. The browser interface, hosted access, and Olu's staff intake form are pending. Keep demo database files local.

## First Working Slice

- **App:** [Local command-line staff queue](repair_queue.py)
- **Repository:** [IS218_GroupCustomer](https://github.com/ab2855/IS218_GroupCustomer)
- **Relevant check:** [Automated staff entry, queue, invalid input, and restart test](test_repair_queue.py)

**Changed:** The local queue accepts staff-entered fictional inquiries and displays saved records.  
**Checked:** Codex ran `python -m unittest -v` locally. All four tests passed.  
**Next:** Ashlee and Olu review each other's work, connect the staff form, and have a real classmate try intake and review.

### Try the slice

Use an unused SQLite filename. Run each command from the repository root. Each command starts a fresh process.

```text
python repair_queue.py --db slice-demo.sqlite3 add "Rider Q" city "Loose chain" --preferred-day Friday
python repair_queue.py --db slice-demo.sqlite3 list
python repair_queue.py --db slice-demo.sqlite3 add "Rider R" city " "
python repair_queue.py --db slice-demo.sqlite3 list
python -m unittest -v
```

| Check | Observed in the automated run |
| --- | --- |
| Enter a valid request and find it | Rider Q appeared with the saved problem, requested day, and Pending review status. |
| Try an invalid entry | The whitespace-only problem was rejected. |
| Restart and check the queue | A fresh process displayed the same queue, including Rider Q and no Rider R. |

### Design pattern and contributions

Codex tried a table-driven approach for status changes and compared it with an if/else version. Both returned the same answer for all 16 pairs of existing and requested statuses. The prototype uses the table so allowed changes are visible in one place.

| Part | Team owner | Assigned reviewer | Work and checks so far |
| --- | --- | --- | --- |
| Repair queue and storage | Ashlee | Olu | Codex built and locally tested the CLI starter. Ashlee's personal build or check and Olu's review are pending confirmation. |
| Staff intake form | Olu | Ashlee | Form implementation and review are pending confirmation. The command-line entry command supports this checkpoint's local test. |

**Simulated customer input (Maya Chen, paraphrased):** Staff need one queue to review requests and communicate an accurate status.

**Real classmate review:** Pending. Ask a classmate to enter a fictional city-bike repair request, find it in the queue, and describe where they got confused. Record the actual result and link the issue here when available.

## Integrated Build

[Local app](repair_queue.py) · [Repository](https://github.com/ab2855/IS218_GroupCustomer) · [Tested revision and workflow test](https://github.com/ab2855/IS218_GroupCustomer/blob/4ba2bf4e3eb1a108529d2d87dae81a5379d761b8/test_repair_queue.py)

- **Changed** — Added a `show` command so staff can read a saved inquiry and its next step. Accepted inquiries direct staff to arrange a time, and completed inquiries direct them to check about pickup. The requested day is labeled as a preference.
- **Checked** — Codex ran `python -m unittest -v` locally. All four tests passed. A fictional request was saved and listed as Pending review. A direct attempt to complete it was rejected and left the queue unchanged. The request then moved through Accepted and Completed. A fresh process retrieved the same completed handoff and queue status from SQLite.
- **Next** — Confirm Olu's intake work, cross-check the integrated workflow, and record a real classmate's observations.

### Run the workflow

Use Python 3 in the repository folder. Choose a new database filename or use the ID printed when you add the inquiry. Each command starts a separate process.

```text
python repair_queue.py --db integrated-demo.sqlite3 add "Rider A" city "Loose chain" --preferred-day Friday
python repair_queue.py --db integrated-demo.sqlite3 list
python repair_queue.py --db integrated-demo.sqlite3 status 1 Completed
python repair_queue.py --db integrated-demo.sqlite3 status 1 Accepted
python repair_queue.py --db integrated-demo.sqlite3 show 1
python repair_queue.py --db integrated-demo.sqlite3 status 1 Completed
python repair_queue.py --db integrated-demo.sqlite3 show 1
python repair_queue.py --db integrated-demo.sqlite3 list
python -m unittest -v
```

The first attempt to mark the request Completed should be rejected. Use the final `show` and `list` outputs to compare the handoff with the queue.

### Customer change and reviews

**Simulated customer change from the Bench & Bolt kit** — Maya asks for a **Needs follow-up** flag so staff can find pending inquiries that need more information. The flag would be editable while Pending review and read-only afterward.

**Proposed deferral for team review** — Keep the checkpoint focused on the original workflow and teammate testing. The flag needs an additional storage field and checks for persistence and when editing is allowed. Team decision and customer review are pending.

| Review | Evidence |
| --- | --- |
| Teammate check | Olu is assigned to review Ashlee's queue and handoff. Ashlee is assigned to review Olu's intake form. Both checks are pending confirmation. |
| Real classmate | Pending. Ask them to enter a fictional inquiry, find it in the queue, and use the handoff to explain what the rider should do next. Record their actual observations and link the issue or check. |

This revision runs locally from the command line. Codex assisted with the handoff and automated checks. Each teammate records what they personally built or checked.

## Improve and Hand Off

[Runnable local app](repair_queue.py) · [Repository](https://github.com/ab2855/IS218_GroupCustomer) · [Workflow tests at the verified revision](https://github.com/ab2855/IS218_GroupCustomer/blob/828aaf85f98beb406ec0bf4e5663b62644c10971/test_repair_queue.py) · [Technical review and browser app patches](https://github.com/ab2855/IS218_GroupCustomer/issues/1)

### Setup and demo

Download or clone the repository, open a terminal in the folder containing `repair_queue.py`, and use Python 3. The command-line version needs no extra packages. Follow the [Integrated Build demo](#run-the-workflow) with a fresh SQLite filename, and use the ID printed when you create the request. Run `python -m unittest -v` to repeat the automated checks.

**Task for a classmate** — Enter a fictional city-bike request for a loose chain and find its ID in the queue. Try completing it while it is pending. Then accept and complete it. Open the handoff and explain what the rider should do next. Start the program again against the same database and find the completed request. Let the reviewer try without coaching.

### Simulated customer scope check

Maya Chen is the fictional Bench & Bolt customer. This scope assessment uses the agreed stories and the local test results. A live acceptance conversation with the team is pending.

| Agreed story | Evidence from the published command-line version |
| --- | --- |
| Enter a repair inquiry | Valid input produces a saved ID and Pending review. A blank description is rejected. |
| Find a saved inquiry | A fresh process finds the same inquiry in the SQLite queue. |
| Decide on a repair | Pending review → Completed is rejected without changing the record. Pending review → Accepted → Completed succeeds. Declined is final. |
| Check the handoff | The details and queue show the saved status. The preferred day is labeled a preference. The completed handoff directs staff to check about pickup. |

**Customer change** — The proposed deferral of the Needs follow-up flag is documented in [Integrated Build](#integrated-build). Team confirmation is pending.

### Review evidence and team contributions

[Issue #1](https://github.com/ab2855/IS218_GroupCustomer/issues/1) records AI-assisted technical findings and links proposed browser intake and queue patches. The browser patches are available in the issue discussion. The tested main-branch deliverable is the command-line app.

| Evidence | Current status |
| --- | --- |
| Real classmate's observation | Walkthrough completed. Ashlee reported that the classmate liked the simple design because it made the demo easier to navigate. |
| Fix tied to that observation | The feedback was positive. A specific issue or resulting fix was not reported. |
| Classmate's retry result | No retry result reported. |
| Ashlee | Chose staff intake with Olu and confirmed the four stories. Owns the queue, storage, and handoff. Codex assisted with implementation and tests. Ashlee manually added a city-bike request for Rider A with a loose chain in the VS Code terminal, then verified that inquiry #1 appeared in the queue as **Pending review**. |
| Olu | Chose staff intake and confirmed the stories with Ashlee. Owns the intake form and is assigned to review the queue and handoff. Personal implementation and cross-review are pending confirmation. |

- **Changed** — Added reproducible setup, a demo task, and a check of each agreed story.
- **Checked** — Codex reran `python -m unittest -v` on revision `828aaf8`. All four tests passed. Ashlee separately verified request creation and queue listing in the VS Code terminal.
- **Next** — Confirm the team’s decision on the Needs follow-up flag and record any remaining individual contributions or assigned cross-reviews.


## Hosted customer / owner browser demo

Open https://ab2855.github.io/IS218-Portfolio/bench-and-bolt/ . The customer screen accepts fictional requests; the simulated owner screen lists, filters and changes status and displays handoff text. Saved records persist in this browser's local storage after refresh/reopening. They do not sync across devices, and the owner screen is deliberately labeled a simulated role, not an authenticated staff account. Use fictional details only. The original Python/SQLite implementation remains unchanged.

This is an AI-assisted browser demo added in response to Ashlee's reported professor-feedback notes. It extends the demo presentation to include a customer screen; the original staff-intake selection and pending customer-change decision remain in the historical record.

Checked during preparation: node check-web.mjs passed valid intake, blank/unsupported/overlong input rejection, Pending review → Completed rejection, accepted/completed handoff, serialized reload and final-state rejection. Physical-phone testing and the Needs follow-up decision remain pending.


## December 7 — Python customer/owner website integration
Resolved the overlapping PR #2 changes by retaining the current browser demo and its record, while incorporating the PR's Flask templates, validation, queue, handoff and tests. The merge ancestry retains the PR commit. The new customer/owner extension is AI-assisted work requested by Ashlee; it is not evidence of a completed human cross-review.
- Added /customer intake and random private receipt links.
- Added /owner password verification, 30-minute sessions, five-attempt login throttling, CSRF protection and server-enforced owner-only queue/status access.
- Tested 19 local cases: existing storage/status workflow and browser HTTP tests, customer receipt persistence, wrong owner password, expired session and blocked customer queue access.
- Ruff check and formatting passed; manual browser use saved a customer request and reached owner sign-in when trying the queue.
- The GitHub Pages demo uses browser storage and a simulated owner role. The protected Python backend has not been publicly deployed. Hosting connection, production HTTPS/restart checks and real reviewer retry remain pending.

## Classmate walkthrough and team browser check

- **Classmate feedback** — A classmate walked through the browser demo. Ashlee reported that they liked its simplicity because it made the demo easier to navigate.
- **Team check** — Ashlee and Olu both tested Bench & Bolt in a web browser. Ashlee reported that it worked as they expected. Individual test steps, devices, and assigned cross-reviews were not specified.
