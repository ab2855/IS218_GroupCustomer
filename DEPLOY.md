# Server hosting — pending connection
This Flask/SQLite app needs a Python host and a persistent disk. It cannot run on GitHub Pages. No public backend deployment has been performed.

Build: `pip install -r requirements-hosting.txt`  
Start: `gunicorn --bind 0.0.0.0:$PORT --workers 1 "app:create_app()"`

Configure privately in the hosting dashboard:
- BENCH_BOLT_SECRET_KEY: long random secret, stable across deploys.
- BENCH_BOLT_OWNER_HASH: Werkzeug password hash, never a plaintext password.
- BENCH_BOLT_HTTPS=1
- BENCH_BOLT_HOSTS: exact public hostname (no scheme), plus localhost if needed.
- BENCH_BOLT_DATABASE: SQLite filename on an attached persistent volume, e.g. /var/data/bench.sqlite3. The mounted directory must exist and be writable.

Do not deploy private repair data on an ephemeral filesystem. Choose a hosting/storage plan only after checking its price. Hosting connection, production owner credential setup, restart persistence and HTTPS smoke checks remain pending.

Public customer entry is /customer. Owner screen is /owner and requires sign-in. Customer receipt links are random access keys: keep them private. Use fictional classroom records only.
