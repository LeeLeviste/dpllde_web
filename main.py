from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from typing import Optional
import numpy as np
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from dpllde import DPLLDE
from lblde import LBLDE

app = FastAPI(title="DE Optimizer API")


# ── Request schema ────────────────────────────────────────────────────────────

class RunRequest(BaseModel):
    algorithm:   str   = "dpllde"      # "dpllde" | "lblde"
    func_id:     int   = 1             # CEC2017 F1–F29
    dimension:   int   = 10            # 10 | 30
    population:  int   = 100
    max_fes_mul: int   = 10000         # max_fes = max_fes_mul * D
    seed:        Optional[int] = 42


# ── CEC 2017 helper (local cec2017 folder) ────────────────────────────────────

def get_cec2017(func_id: int, ndim: int):
    from cec2017.functions import all_functions
    if not (1 <= func_id <= len(all_functions)):
        raise ValueError(f"func_id must be 1–{len(all_functions)}")
    cec_func = all_functions[func_id - 1]
    bounds = np.array([[-100.0, 100.0]] * ndim)

    # The local CEC2017 functions expect shape (M, N) — wrap single vector
    def f(x: np.ndarray) -> float:
        return float(cec_func(np.expand_dims(x, 0))[0])

    return f, bounds


# ── Run endpoint ──────────────────────────────────────────────────────────────

@app.post("/api/run")
def run_optimizer(req: RunRequest):
    if req.dimension not in (10, 30):
        raise HTTPException(400, "dimension must be 10 or 30")
    if not (1 <= req.func_id <= 29):
        raise HTTPException(400, "func_id must be 1–29")

    try:
        func, bounds = get_cec2017(req.func_id, req.dimension)
    except Exception as e:
        raise HTTPException(500, f"CEC2017 load error: {e}")

    max_fes = req.max_fes_mul * req.dimension
    NP      = (req.population // 4) * 4   # divisible by NL=4

    try:
        if req.algorithm.lower() == "dpllde":
            opt = DPLLDE(
                objective_func=func, bounds=bounds,
                NP=NP, NL=4, NLB=1, mu_CR_ini=0.35,
                max_fes=max_fes, seed=req.seed
            )
            _, best_fit, fit_hist, div_hist = opt.optimize(verbose=False)

        else:  # lblde
            opt = LBLDE(
                objective_func=func, bounds=bounds,
                NP=NP, NL=4, NLB=1, mu_CR_ini=0.35,
                max_fes=max_fes, seed=req.seed
            )
            _, best_fit, fit_hist, div_hist = opt.optimize(verbose=False)

    except Exception as e:
        raise HTTPException(500, f"Optimizer error: {e}")

    return {
        "best_fitness":      best_fit,
        "generations":       len(fit_hist),
        "fitness_history":   fit_hist,
        "diversity_history": div_hist,
    }


@app.get("/api/run")
def run_info():
    """Helpful GET handler: explains how to use the POST endpoint.
    This prevents 405 responses from simple GET probes and provides
    a quick usage example for debugging."""
    return {
        "detail": "POST to this endpoint with a JSON payload to run the optimizer.",
        "example_payload": {
            "algorithm": "dpllde",
            "func_id": 1,
            "dimension": 10,
            "population": 100,
            "max_fes_mul": 10000,
            "seed": 42
        }
    }


# ── Serve frontend ────────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.api_route("/", methods=["GET", "HEAD"])
def root(request: Request):
    # Serve the frontend for GET; respond 200 to HEAD probes
    if request.method == "HEAD":
        return Response(status_code=200)
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.head("/health")
def health_head():
    return Response(status_code=200)