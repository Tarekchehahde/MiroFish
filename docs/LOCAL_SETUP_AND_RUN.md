# MiroFish — Run locally on a new machine

This guide is for a **fresh copy** of the project (for example after unzipping the handoff archive). It covers environment setup, connecting an **LLM API key** (OpenAI-compatible), starting and restarting services, and a few operational notes from the latest maintenance work.

---

## 1. What you need installed

| Tool | Version | Check |
|------|---------|--------|
| **Node.js** | 18 or newer | `node -v` |
| **Python** | 3.11–3.12 (inclusive) | `python3 --version` |
| **uv** | current | `uv --version` |

Install **uv** (Python package manager): see [https://docs.astral.sh/uv/getting-started/installation/](https://docs.astral.sh/uv/getting-started/installation/)

On **Windows**, use PowerShell or Git Bash; the backend forces UTF-8 for console output.

---

## 2. Unpack the project

1. Unzip the archive into a folder of your choice (e.g. `C:\work\MiroFish` or `~/Projects/MiroFish`).
2. Open a terminal **in the project root** — the directory that contains `package.json`, `backend/`, `frontend/`, and `.env.example`.

**Security:** The zip intentionally **does not** include `.env`. Never commit real API keys to git.

---

## 3. Configure API keys (`.env`)

1. Copy the example file:

   ```bash
   cp .env.example .env
   ```

2. Edit **`.env`** in the project root (same level as `package.json`).

### Minimum for local graph mode (default)

```env
GRAPH_BACKEND=local

LLM_API_KEY=sk-your-key-here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL_NAME=gpt-4o-mini
```

- **OpenAI:** use `https://api.openai.com/v1` and your secret key from the OpenAI dashboard.
- **Other OpenAI-compatible providers:** set `LLM_BASE_URL` and `LLM_MODEL_NAME` to what the provider documents (for example Azure OpenAI, DashScope compatible endpoint, etc.).

### Optional: Zep graph backend

If you use Zep instead of the local graph:

```env
GRAPH_BACKEND=zep
ZEP_API_KEY=your_zep_key
```

### Optional: rate limits (429 / TPM)

If report generation hits token-per-minute limits, you can tune (see `backend/app/config.py` for defaults):

```env
LLM_TARGET_TPM=80000
LLM_MIN_REQUEST_INTERVAL_SEC=3
LLM_MAX_RETRIES=12
```

Lower **`LLM_TARGET_TPM`** = slower but gentler on shared org quotas.

### Optional: Flask listen address

```env
FLASK_HOST=0.0.0.0
FLASK_PORT=5001
```

### Frontend → backend URL

The dev server loads the API base from **`frontend/.env`** if present, otherwise it defaults to `http://localhost:5001`.

If the browser runs on another machine than the API, create `frontend/.env`:

```env
VITE_API_BASE_URL=http://YOUR_SERVER_IP:5001
```

Then restart the frontend dev server.

---

## 4. Install dependencies (once per machine)

From the **project root**:

```bash
npm run setup:all
```

This runs:

- `npm install` at root and in `frontend/`
- `uv sync` in `backend/` (creates/updates the backend virtual environment and installs Python deps)

If anything fails:

```bash
npm run setup          # Node only
npm run setup:backend  # Python only
```

---

## 5. Run the app (development)

From the **project root**:

```bash
npm run dev
```

This starts:

- **Backend (Flask):** `http://localhost:5001` (by default)
- **Frontend (Vite):** `http://localhost:3000`

Open **`http://localhost:3000`** in your browser.

### Run services separately

```bash
npm run backend   # API only
npm run frontend  # UI only
```

---

## 6. Stop and restart

- **Stop:** in the terminal where `npm run dev` is running, press **Ctrl+C** (once or twice until both processes exit).
- **Restart:** run `npm run dev` again from the project root.

If you change **`.env`**, restart the **backend** (and frontend if you changed `frontend/.env`).

### Production-style frontend build (optional)

```bash
npm run build
```

Outputs static files under `frontend/dist/`. Serving that behind nginx or `vite preview` is a separate deployment step; day-to-day local use is normally `npm run dev`.

---

## 7. Verify the API is up

- Browser: open `http://localhost:3000`
- Or: `curl -s http://localhost:5001/` (exact path varies; if you get a connection refused, the backend is not listening)

If the UI loads but actions fail with network errors, check **`VITE_API_BASE_URL`** and firewalls.

---

## 8. Behaviour notes (recent fixes)

- **Report generation (Step 4):** If a run fails, the UI can offer **Retry report** (new report id, same simulation).
- **HTTP errors:** API error messages from the server are shown in the UI when the backend returns JSON with `error` or `message`.
- **Step 5 — chat with a simulated persona:** Requires the **simulation runner** to still be active. If it has exited, use **“Chat with Report Agent”** instead, or run the simulation again so the environment is connected.

Non-technical overview of the report flow: `docs/HOW_REPORT_GENERATION_WORKS.html` (open in a browser).

---

## 9. Zip archive contents

The handoff zip is built **without**:

- `node_modules/`
- `frontend/dist/`
- Python `__pycache__` / `.pyc`
- **`.env`** (you must create it locally)

After unzipping, always run **`npm run setup:all`** before **`npm run dev`**.

---

## 10. Getting updates from git (optional)

If you cloned from GitHub or kept `.git` in the zip:

```bash
git pull origin main
npm run setup:all   # when dependencies change
```

---

## Quick reference

| Goal | Command |
|------|---------|
| First-time setup | `cp .env.example .env` → edit `.env` → `npm run setup:all` |
| Start | `npm run dev` |
| Stop | Ctrl+C |
| UI | `http://localhost:3000` |
| API | `http://localhost:5001` |

If something still fails, check the **backend terminal** for tracebacks and confirm `LLM_API_KEY` and `LLM_BASE_URL` match your provider.

---

## 11. Publishing to GitHub (maintainers)

If `git push` fails with **403 Permission denied**, the signed-in GitHub account does not have write access to the repository. Fix by: using an account with access, adding a collaborator, or switching the `origin` remote to a fork you own, then push there.
