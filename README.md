# Bench & Bolt
Customer requests and a protected owner repair queue, built on the existing Python/SQLite workflow.

## Try the browser demo
Open https://ab2855.github.io/IS218-Portfolio/bench-and-bolt/ . This uses browser-local storage and a simulated owner role, not private server accounts. Use fictional records. The Python app below provides the protected server workflow.

## Run the Python browser app
1. Install Python 3.12 or newer and open a terminal in this folder.
2. Run `python -m pip install -r requirements.txt`.
3. Run `python setup_owner.py` and choose your owner password.
4. Run `python app.py`.
5. Open http://127.0.0.1:5000/customer. Use **Owner screen** to sign in.

Customers submit fictional repair requests and keep a private receipt link. Owners review the saved queue, accept/decline requests and complete accepted jobs. Invalid status changes are rejected. SQLite records remain after restarting.

## Online hosting
The website is implemented; its public server URL is pending a hosting connection. [Deployment settings](DEPLOY.md). Never treat a local URL as a public demo link.

## Checks
`python -m unittest -v`  
`python -m pip install -r requirements-dev.txt`  
`python -m ruff check .`  
`python -m ruff format --check .`

[Shared project record](PROJECT-RECORD.md). Existing teammate source from PR #2 is retained; customer access and owner protection were added with AI assistance. Human peer review/retry is still pending.
