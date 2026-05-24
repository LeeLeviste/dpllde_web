# DE Optimizer Web App

A web interface for **DP-LLDE** and **LBLDE** on the CEC 2017 benchmark suite.

## Project Structure

```
optimizer_app/
├── main.py           # FastAPI backend
├── dpllde.py         # Your DP-LLDE algorithm
├── lblde.py          # Your LBLDE algorithm
├── requirements.txt
└── static/
    └── index.html    # Frontend (charts, controls)
```

## Run Locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
# Open http://localhost:8000
```

## Deploy to Railway (recommended — free tier)

1. Push to GitHub:
   ```bash
   git init && git add . && git commit -m "init"
   gh repo create optimizer-app --public --push
   ```

2. Go to https://railway.app → New Project → Deploy from GitHub Repo  
3. Select your repo — Railway auto-detects Python  
4. Add a **Start Command** in Settings:
   ```
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```
5. Done — Railway gives you a public URL.

## Deploy to Render (also free)

1. Push to GitHub (same as above)  
2. Go to https://render.com → New Web Service  
3. Connect repo, set:
   - **Build command**: `pip install -r requirements.txt`
   - **Start command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Click Deploy.

## Deploy to Fly.io

```bash
pip install flyctl
fly launch          # auto-detects Python, creates fly.toml
fly deploy
```

## API

`POST /api/run`

```json
{
  "algorithm":   "dpllde",   // or "lblde"
  "func_id":     1,           // CEC2017 F1–F29
  "dimension":   10,          // 10 or 30
  "population":  100,
  "max_fes_mul": 10000,       // max_fes = this × dimension
  "seed":        42
}
```

Returns:
```json
{
  "best_fitness":      1.23e+05,
  "generations":       120,
  "fitness_history":   [...],
  "diversity_history": [...]
}
```
