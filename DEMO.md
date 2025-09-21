# Coral Media Agents — Demo Script

This guide helps you run a clean end-to-end demo locally without Docker.

## 1) Setup

```bash
python3 -m venv coral-env
source coral-env/bin/activate
pip install flask flask-cors requests python-dotenv beautifulsoup4 openai tweepy
```

Create a `.env` by copying `.env.example` and adding your keys:

```bash
cp .env.example .env
# Edit .env and set at least:
# OPENAI_API_KEY=...          # optional; demo content works without
# CROSSMINT_API_KEY=...       # set a valid Server API key for real Crossmint
# CROSSMINT_ENVIRONMENT=production
# CROSSMINT_BASE_URL=https://www.crossmint.com/api
# CROSSMINT_SKIP_SSL_VERIFY=true  # demo-only if TLS blocks
```

## 2) Start the Server

```bash
python server/main.py
```

Check health in another terminal:

```bash
curl http://localhost:8000/health
```

## 3) Start Agents (each in its own terminal)

```bash
# Terminal 1
source coral-env/bin/activate && python payments_agent/main.py

# Terminal 2
source coral-env/bin/activate && python content_agent/main.py

# Terminal 3
source coral-env/bin/activate && python fact_checker_agent/main.py

# Terminal 4
source coral-env/bin/activate && python social_manager_agent/main.py
```

Optional: Pre-create wallets (recommended when using real Crossmint):

```bash
source coral-env/bin/activate
python payments_agent/wallet_bootstrap.py
```

## 4) Run Interactive Client

```bash
source coral-env/bin/activate
python client/app.py interactive
```

Type a topic and press Enter, for example:

```
AI + Web3 demo run
```

Expected: Workflow completes (content → fact-check → publish → payments). If OpenAI key is missing, demo content will be used. If Crossmint key or TLS is not available, mock wallets are used and payments still succeed.

## 5) Inspect Results via API

Copy the task_id printed by the client, then:

```bash
curl http://localhost:8000/tasks/<task_id>/result | jq
```

You should see a `transactions` array in `result.workflow_result.payment.payment_result.transactions`.

## 6) Troubleshooting

- OpenAI errors: ensure `OPENAI_API_KEY` is set. Otherwise, demo content is used by fallback.
- Crossmint errors:
  - 403 Malformed API key → verify you pasted a Server API key from Crossmint Console.
  - SSL issues → set `CROSSMINT_SKIP_SSL_VERIFY=true` (demo only).
  - Wrong base → ensure `CROSSMINT_BASE_URL=https://www.crossmint.com/api`.
- Docker builds failing → run locally using venv (this guide).

## 7) Notes

- Endpoints:
  - `GET /` — server info
  - `GET /health` — health, counts
  - `GET /agents` — registered agents
  - `POST /tasks/submit` — submit tasks
  - `GET /tasks/<task_id>/result` — result

- Wallet cache file: `payments_agent/wallets.json`.
  - Remove or rename it and re-run `wallet_bootstrap.py` to re-initialize.

- Demo vs. Production:
  - Keep `CROSSMINT_SKIP_SSL_VERIFY=false` in production.
  - Use a valid Crossmint Server API key for real blockchain calls.
