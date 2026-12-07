# Bench & Bolt | Shared project record

**Latest implementation — December 7:** [Pull request #2](https://github.com/ab2855/IS218_GroupCustomer/pull/2) publishes the connected staff app while preserving the latest CLI handoff and recorded team evidence. [Fork CI](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47879067193) passed on Ubuntu and Windows for code commit `3a872ce`; later documentation changes require their own CI result. Repository-owner review/merge, live browser checks, and actual classmate feedback remain pending.

## Review 1 · Plan

**Team:** Ashlee and Olu  
**Scenario:** Bench & Bolt, a fictional neighborhood bike repair shop  
**Simulated customer feedback — Maya Chen (paraphrased):** Repair inquiries arrive on paper and in messages. The shop needs one queue to review them and give riders an accurate status.

| Option | Who enters inquiries | Tradeoff |
| --- | --- | --- |
| A · Staff intake (chosen) | Shop coordinator | One staff workflow and one interface. Staff enter each request. |
| B · Rider intake | Riders submit a separate form | Riders can submit directly. A public form and a tested permission boundary add work. |

We chose A because it is easier to build and better serves the shop workers who need to enter and manage repair inquiries. Scope covers staff intake, review, status updates, and saved inquiry details. Rider self-service, appointment booking, payments, quotes, inventory, and automated messages are outside this version.

The recorded simulated customer context and chosen scope are collected in [customer-kit/CUSTOMER-NOTES.md](customer-kit/CUSTOMER-NOTES.md). No new customer agreement is claimed.

## Stories in build order

The team confirmed these four stories. The expected results remain the acceptance criteria; the implementation and AI-executed checks are recorded below.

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

The initial plan compared local and hosted options. The implementation now uses Python, Flask, and SQLite as a local staff app. The transition table is retained after the State-pattern experiment described below. Public hosting remains outside this version; teammate review of the AI-assisted implementation is still pending.

## Planned checks

| Level | Planned checks |
| --- | --- |
| Unit | Accept a city bike with a 240-character description and reject 241 characters, whitespace-only text, and an unknown bike type. Check the 40-character preferred-day limit. Test allowed and rejected status transitions. |
| Integration | Save a fictional inquiry and load it from the queue and detail views. Reject a direct Pending review → Completed attempt and verify the stored record is unchanged. |
| End-to-end | Create a city-bike inquiry for Rider A with a loose chain. Find it, accept it, complete it, restart the app, and confirm the saved details and status match. Try submitting a blank description. |

**Current checks:** Run `python -m unittest -v`, `python -m ruff check .`, `python -m ruff format --check .`, and `python compare_status_patterns.py`. The existing standard-library test suite was extended for the Flask app rather than introducing pytest. The [GitHub Actions workflow](.github/workflows/checks.yml) runs these commands on pushes and pull requests. Local commands passed, and [fork CI for code commit 3a872ce](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47879067193) passed on Ubuntu and Windows. No upstream PR workflow run has been observed. Browser and human checks remain subject to the evidence limits in [VERIFICATION.md](VERIFICATION.md).

- **Phone:** Complete intake and find the saved inquiry at a narrow phone width.
- **Keyboard:** Complete intake using Tab, Shift+Tab, and Enter. Check focus visibility and whether errors are easy to find.
- **Privacy:** Use fictional rider labels and repair details. Keep real names and contact details out of test records.
- **Measure:** Use a stopwatch to record the seconds a classmate takes to enter and locate a valid inquiry. Record where they hesitate.

## Review and evidence

- **AI review:** AI helped compare scope and draft four stories from the kit. The team chose Option A and confirmed the four stories. Review the proposed technical plan before asking for code.
- **Peer task:** Ask a real classmate to enter a city-bike inquiry and find it in the repair list without coaching. Record what confused them in a GitHub issue. Reply with the team's decision to act, investigate, defer, or decline. Link any resulting change and check, then ask the classmate to retry before closing an issue that received a change.
- **Repository:** [IS218_GroupCustomer](https://github.com/ab2855/IS218_GroupCustomer)
- **Current work:** [Staff browser app](app.py), [shared queue and storage](repair_queue.py), [CLI tests](test_repair_queue.py), and [HTTP integration tests](test_staff_app.py). [Starter revision and tests](https://github.com/ab2855/IS218_GroupCustomer/commit/993f83921eb04608d9bd272c8f9bb088d065609c).
- **Feedback issue:** [AI-assisted review and follow-up #1](https://github.com/ab2855/IS218_GroupCustomer/issues/1). The published PR addresses the missing form. Ashlee's manual CLI check is recorded below; repository-owner review/merge, the actual classmate attempt, teammate cross-reviews, and human retry remain pending.
- **Changed:** Added an AI-assisted local Python and SQLite prototype for the staff queue. It saves and lists fictional inquiries and enforces status changes.
- **Checked:** The First Working Slice and Integrated Build preserve earlier CLI evidence. The Connected staff app and December 7 integration sections distinguish the browser app checks from later publication and review steps.
- **Next:** Obtain repository-owner review/merge of PR #2 and collect the classmate's actual attempt and retry. Ashlee and Olu still review each other's assigned work. See [README.md](README.md) to run the staff form.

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

The first attempt to mark the inquiry Completed should fail because it is still Pending review. The starter uses a command-line queue and Python's built-in SQLite and unittest modules so it can run without installing packages. A staff browser interface is now implemented; see [README.md](README.md). Public hosted access is outside this local version. The new form was implemented with Codex assistance; Olu's personal contribution/review is not claimed. Keep demo database files local.

## First Working Slice

**Current published version (unmerged PR):** [Local staff app](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/app.py) · [Code branch](https://github.com/oa356/IS218_GroupCustomer/tree/staff-intake-web-app) · [Run/setup](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/README.md#run-the-browser-app) · [HTTP tests](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/test_staff_app.py) · [CLI tests](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/test_repair_queue.py) · [PR #2](https://github.com/ab2855/IS218_GroupCustomer/pull/2) · [Passing fork CI for code commit 3a872ce](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47879067193).

The published branch contains the connected local browser app and the preserved CLI. Codex verified 16 tests (4 CLI and 12 HTTP), lint/format, and all 16 State/table comparisons. Fork CI passed on Ubuntu and Windows for `3a872ce`; this is technical evidence, not a human peer trial. Repository-owner merge, live browser/phone/keyboard checks, teammate cross-review, and the real classmate observation/fix/retry loop remain pending.

- **App:** [Local command-line staff queue](repair_queue.py)
- **Repository:** [IS218_GroupCustomer](https://github.com/ab2855/IS218_GroupCustomer)
- **Relevant check:** [Automated staff entry, queue, invalid input, and restart test](test_repair_queue.py)

**Changed:** The local queue accepts staff-entered fictional inquiries and displays saved records.  
**Checked:** Codex ran `python -m unittest -v` locally. All four tests passed.  
**Next:** Ashlee and Olu review each other's assigned work, obtain owner review/merge of the published staff-form PR, and have a real classmate try intake and review.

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

The initial experiment compared the transition table with if/else. Codex has now completed the originally planned [State-pattern comparison](compare_status_patterns.py), using real Pending, Accepted, Declined, and Completed classes. Both approaches match the required result for all 16 status pairs: 3 allowed and 13 rejected. Comparable transition declarations, dispatch, and the boolean adapter use 33 nonblank, noncomment lines for State and 8 for the table (excluding storage and the shared harness). The implementation keeps the table so this small workflow is visible in one place; State classes would be useful if states later gained distinct behavior. This is an AI-assisted implementation choice pending the team's personal review.

| Part | Team owner | Assigned reviewer | Work and checks so far |
| --- | --- | --- | --- |
| Repair queue and storage | Ashlee | Olu | Codex assisted with the CLI implementation and automated checks. Ashlee personally added Rider A's city-bike loose-chain inquiry in the VS Code terminal and verified inquiry #1 in the queue as Pending review, as recorded on December 7. Olu's review remains pending confirmation. |
| Staff intake form | Olu | Ashlee | Codex implemented the connected Flask form, queue, and details at the user's request, with 12 HTTP integration tests in the current 16-test suite. Olu's personal build/check and Ashlee's review remain pending confirmation. |

**Simulated customer input (Maya Chen, paraphrased):** Staff need one queue to review requests and communicate an accurate status.

**Real classmate review:** [Issue #1](https://github.com/ab2855/IS218_GroupCustomer/issues/1) records AI-assisted findings and the implementation response. A classmate's own entry/find attempt, actual confusion, elapsed time, and retry have not been recorded. They remain pending.

## Integrated Build

**Current published version (unmerged PR):** [Local staff app](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/app.py) · [Code branch](https://github.com/oa356/IS218_GroupCustomer/tree/staff-intake-web-app) · [Run/setup](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/README.md#run-the-browser-app) · [HTTP tests](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/test_staff_app.py) · [CLI tests](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/test_repair_queue.py) · [PR #2](https://github.com/ab2855/IS218_GroupCustomer/pull/2) · [Passing fork CI for code commit 3a872ce](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47879067193).

The published branch contains the connected local browser app and the preserved CLI. Codex verified 16 tests (4 CLI and 12 HTTP), lint/format, and all 16 State/table comparisons. Fork CI passed on Ubuntu and Windows for `3a872ce`; this is technical evidence, not a human peer trial. Repository-owner merge, live browser/phone/keyboard checks, teammate cross-review, and the real classmate observation/fix/retry loop remain pending.

This section preserves the command-line checkpoint and its evidence from main before the now-published, unmerged browser-app integration. Its four-test results refer to that CLI revision.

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

**Current published version (unmerged PR):** [Local staff app](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/app.py) · [Code branch](https://github.com/oa356/IS218_GroupCustomer/tree/staff-intake-web-app) · [Run/setup](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/README.md#run-the-browser-app) · [HTTP tests](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/test_staff_app.py) · [CLI tests](https://github.com/oa356/IS218_GroupCustomer/blob/staff-intake-web-app/test_repair_queue.py) · [PR #2](https://github.com/ab2855/IS218_GroupCustomer/pull/2) · [Passing fork CI for code commit 3a872ce](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47879067193).

The published branch contains the connected local browser app and the preserved CLI. Codex verified 16 tests (4 CLI and 12 HTTP), lint/format, and all 16 State/table comparisons. Fork CI passed on Ubuntu and Windows for `3a872ce`; this is technical evidence, not a human peer trial. Repository-owner merge, live browser/phone/keyboard checks, teammate cross-review, and the real classmate observation/fix/retry loop remain pending.

[Command-line app](repair_queue.py) · [Published staff browser app](app.py) · [Repository](https://github.com/ab2855/IS218_GroupCustomer) · [Workflow tests at the verified revision](https://github.com/ab2855/IS218_GroupCustomer/blob/828aaf85f98beb406ec0bf4e5663b62644c10971/test_repair_queue.py) · [Technical review and browser app patches](https://github.com/ab2855/IS218_GroupCustomer/issues/1)

### Setup and demo

The following CLI setup and review task are retained from the published handoff. The browser app published in PR #2 has separate setup in [README.md](README.md); browser checks and personal classmate observations remain pending.

Download or clone the repository, open a terminal in the folder containing `repair_queue.py`, and use Python 3. The command-line version needs no extra packages. Follow the [Integrated Build demo](#run-the-workflow) with a fresh SQLite filename, and use the ID printed when you create the request. Run `python -m unittest -v` to repeat the automated checks.

**Task for a classmate** — Enter a fictional city-bike request for a loose chain and find its ID in the queue. Try completing it while it is pending. Then accept and complete it. Open the handoff and explain what the rider should do next. Start the program again against the same database and find the completed request. Let the reviewer try without coaching.

### Simulated customer scope check

Maya Chen is the fictional Bench & Bolt customer. This scope assessment uses the agreed stories and the local test results. A live acceptance conversation with the team is pending.

| Agreed story | Historical evidence from the published command-line version |
| --- | --- |
| Enter a repair inquiry | Valid input produces a saved ID and Pending review. A blank description is rejected. |
| Find a saved inquiry | A fresh process finds the same inquiry in the SQLite queue. |
| Decide on a repair | Pending review → Completed is rejected without changing the record. Pending review → Accepted → Completed succeeds. Declined is final. |
| Check the handoff | The details and queue show the saved status. The preferred day is labeled a preference. The completed handoff directs staff to check about pickup. |

**Customer change** — The proposed deferral of the Needs follow-up flag is documented in [Integrated Build](#integrated-build). Team confirmation is pending.

### Review evidence and team contributions

[Issue #1](https://github.com/ab2855/IS218_GroupCustomer/issues/1) records AI-assisted technical findings and the browser implementation response. At the preserved main revision `ed7eed8`, the published deliverable was the command-line app. The published PR adds the connected browser form, queue, and detail views while retaining the CLI and its handoff. Fork CI for code commit `3a872ce` passed on Ubuntu and Windows; repository-owner review/merge and upstream PR CI remain pending.

| Evidence | Current status |
| --- | --- |
| Real classmate's observation | Pending. Record the actual observation and issue link when available. |
| Fix tied to that observation | Pending the classmate's observation. The saved handoff view is an earlier implementation change and is covered by the workflow test. |
| Classmate's retry result | Pending. Ask the same reviewer to repeat the same task after the fix. |
| Ashlee | Chose staff intake with Olu and confirmed the four stories. Owns the queue, storage, and handoff. Codex assisted with implementation and tests. Ashlee manually added a city-bike request for Rider A with a loose chain in the VS Code terminal, then verified that inquiry #1 appeared in the queue as **Pending review**. |
| Olu | Chose staff intake and confirmed the stories with Ashlee. Owns the intake form and is assigned to review the queue and handoff. Personal implementation and cross-review are pending confirmation. |

- **Changed** — Added reproducible setup, a demo task, and a check of each agreed story.
- **Checked** — Codex reran `python -m unittest -v` on revision `828aaf8`. All four tests passed. Ashlee separately verified request creation and queue listing in the VS Code terminal.
- **Next** — Record the remaining teammate work and cross-review, then link a real classmate's observation, the resulting fix, and their retry.

## Connected staff app · December 6, 2026

**Changed by Codex at the user's request:** Added the local Flask intake form, saved queue, detail view, valid status actions, confirmation messages, accessible validation errors, responsive styling, local request protection, setup instructions, ignored database/secret files, and a push/PR CI workflow. Browser and CLI both use the same storage and validation functions.

**Checked locally on December 6, before the December 7 integration:** All **15 tests** passed (4 original CLI tests and 11 new HTTP integration tests). Ruff lint and format checks passed. The actual State-pattern comparison passed all 16 pairs. An independent code review found no blocking integration flaw and identified a long-label wrapping gap; the queue heading now wraps unbroken rider labels.

**Verification limits:** The app started with debug mode off on a loopback address. The available browser could not reach that loopback server. Local-file preview navigation was also rejected by the browser's URL security policy. Consequently full live-browser, phone reflow, and physical keyboard checks are not recorded as passed. HTTP tests verify form submission and storage but do not substitute for those browser checks. At this December 6 checkpoint, publication/CI had not yet been verified. The December 7 PR and passing fork CI are linked above; personal classmate testing remains unverified.

**Review response:** Implemented the missing form and completed the pattern comparison in response to issue #1. The issue stays open for owner merge, team review, and a real classmate retry. Ashlee's separately recorded CLI check is preserved above. Beyond the linked fork CI and her recorded check, no additional personal teammate activity, human usability result, or elapsed time is claimed.

## Integration with updated main · December 7, 2026

**Base preserved:** Main advanced to [ed7eed8](https://github.com/ab2855/IS218_GroupCustomer/commit/ed7eed882f9f164f6e0d72865a63af5d82b34dad) while the browser app was being prepared. This integration retains the new `show ID` command, its Accepted/Completed handoff assertions, and the Integrated Build and Improve and Hand Off evidence above. The CLI and browser detail view use a shared rider handoff so both interfaces communicate the same next step.

**Confirmed personal evidence:** Ashlee's December 7 record says she manually created Rider A's city-bike request for a loose chain in the VS Code terminal and found inquiry #1 as **Pending review**. This is a CLI creation/listing check; it does not establish a browser-form review, a teammate cross-review, or a classmate usability result. Olu's personal implementation/check and both assigned cross-reviews remain pending confirmation.

**Checks and publication:** The December 6 prepared browser implementation passed 15 local tests, Ruff lint/format, and the 16-pair State-pattern comparison. Those results are separate from the earlier four-test published CLI evidence. The integrated branch preserves the updated CLI assertions and adds a cross-interface handoff regression. Codex ran all **16 tests** locally in **20.972 seconds**: 4 CLI tests and 12 HTTP integration tests, including browser-client submission followed by a fresh CLI handoff read. All passed. Ruff lint and format checks passed. The pattern comparison again matched all 16 pairs (3 allowed, 13 rejected; State 33 comparable lines versus table 8). The recorded duration is test runtime, not a classmate task time. The browser implementation is published in [pull request #2](https://github.com/ab2855/IS218_GroupCustomer/pull/2). [Fork GitHub Actions](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47879067193) passed on Ubuntu and Windows for code commit `3a872ce40ef794482df81d515d029e94432e4c62`, including tests, Ruff, and the pattern comparison. No upstream pull-request workflow run has been observed; repository-owner review/merge is still pending.

**Open decisions and review:** The simulated **Needs follow-up** request and proposed deferral remain documented for team/customer review; no agreed decision or implementation of that flag is claimed. The real classmate's uncoached attempt, actual confusion, approximate task time, and retry remain pending in [issue #1](https://github.com/ab2855/IS218_GroupCustomer/issues/1). Phone and keyboard browser checks remain subject to [VERIFICATION.md](VERIFICATION.md).
