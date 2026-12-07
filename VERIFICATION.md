# Staff app verification — updated December 7, 2026

**Story:** Staff enter a fictional repair inquiry in the Flask form, find its saved details and status in the SQLite queue, and perform only permitted status changes. The saved record survives an app restart.

## Automated checks

| Check | Observed result |
| --- | --- |
| `python -m unittest -v` | December 6 prepared implementation: 15 tests passed in 16.042 seconds: 4 existing CLI tests and 11 new HTTP integration tests. This duration is a test-suite runtime, not a classmate task time. |
| `python -m ruff check .` | All checks passed. |
| `python -m ruff format --check .` | Passed; all checked files already formatted. |
| `python compare_status_patterns.py` | All 16 status pairs agree with the specified rules: 3 allowed and 13 rejected. State code 33 comparable lines; table code 8. |

Tested with Python 3.12, Flask 3.1.3, and Ruff 0.17.6 on this Windows environment. Dependencies were installed into the task workspace; no system Python installation was changed.

## Flow status

| Boundary | Status and evidence |
| --- | --- |
| Form response | HTTP client received labeled intake controls and a session form token. A real browser rendering is unverified. |
| Form → route | Valid POST returned 303 to the saved detail URL; invalid fields returned 400 with inputs preserved. |
| Route → storage | Tests checked exact saved field values, initial status, valid changes, and unchanged records after invalid changes. |
| Storage → queue/details | Both routes displayed matching details/status, including after recreating the app against the same database. |
| Request protection | Missing, invalid, and cross-session tokens were rejected. User HTML was escaped. Missing inquiry IDs returned 404. |
| Live browser → server | Blocked in this environment: browser navigation and a separate HTTP client timed out at the loopback server. Startup output reported `Running on http://127.0.0.1:5080` with debug off. |
| Phone and keyboard | Not passed. Browser launch failed in the execution sandbox; Chrome and the in-app browser could not reach the loopback server. A local-file rendered preview was subsequently rejected by browser URL policy, which permits only HTTP/HTTPS. No policy bypass was attempted. |
| GitHub CI | [Fork run 47877154763](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47877154763) passed on Ubuntu and Windows for implementation commit `3b06d75`; every install/test/Ruff/pattern step succeeded. No upstream PR workflow run observed. |

An independent code review found no blocking integration defect. It identified a queue-heading reflow risk for long unbroken rider labels; `overflow-wrap: anywhere` was added. Browser reflow still needs confirmation.

## Remaining human and repository steps

1. The repository owner reviews and merges [PR #2](https://github.com/ab2855/IS218_GroupCustomer/pull/2). The implementation is published and fork CI passed; upstream PR CI has not been observed.
2. Ashlee and Olu personally cross-review the assigned work. Ashlee's separately reported December 7 CLI add/list check is confirmed in PROJECT-RECORD.md; it does not establish a browser review or Olu's personal contribution.
3. Start the app in a normal local terminal and complete intake and retrieval at a phone width and with Tab, Shift+Tab, and Enter.
4. The classmate makes an actual uncoached entry/find attempt, reports the observed result and approximate seconds, and retries any changed interaction in [issue #1](https://github.com/ab2855/IS218_GroupCustomer/issues/1).

All results above are AI-executed technical checks. The linked fork CI success is verified; no human usability result, new customer agreement, or teammate cross-review is claimed.

## December 7 integration with current main

The browser work is being integrated with main revision [ed7eed8](https://github.com/ab2855/IS218_GroupCustomer/commit/ed7eed882f9f164f6e0d72865a63af5d82b34dad). Its CLI `show ID` handoff, extended workflow assertions, and project-record evidence are preserved. The CLI and browser detail view share the rider-facing next step. Codex verified the integrated files locally: all **16 tests passed in 20.972 seconds** (4 CLI and 12 HTTP integration tests), including browser-client submission followed by a fresh CLI handoff read. Ruff lint and format checks passed. The pattern comparison matched all 16 pairs: 3 allowed, 13 rejected; State 33 comparable lines and table 8. This duration is automated test runtime, not a classmate task time. The earlier table preserves the separate December 6 run. The integrated source is published in [PR #2](https://github.com/ab2855/IS218_GroupCustomer/pull/2), with [passing fork CI](https://github.com/oa356/IS218_GroupCustomer/actions/runs/47877154763) on Ubuntu and Windows. Repository-owner review/merge and live browser checks remain pending.

Ashlee's manual VS Code creation/listing check, the simulated Needs follow-up request, and its proposed deferral are retained in the shared project record. Olu's personal work and teammate cross-reviews remain pending. No classmate attempt, confusion, elapsed time, or retry has been supplied.
