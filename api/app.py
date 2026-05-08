import json
import os
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


DATA_PATH = os.environ.get(
    "RECOMMENDATIONS_JSON",
    "outputs/recommender/k_8/recommendations_by_user.json",
)

app = FastAPI(
    title="MovieLens Recommender API",
    version="1.0.0",
)

# Permite consumir el API desde un frontend (evita errores CORS).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _load_recommendations(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Archivo JSON no encontrado: {path}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    index: Dict[int, Dict[str, Any]] = {}
    for item in data:
        user_id = int(item.get("user_id"))
        index[user_id] = item

    return {"all": data, "index": index}


@app.on_event("startup")
def _startup() -> None:
    try:
        payload = _load_recommendations(DATA_PATH)
        app.state.recommendations_all = payload["all"]
        app.state.recommendations_index = payload["index"]
        app.state.load_error = None
    except Exception as exc:  # noqa: BLE001
        app.state.recommendations_all = []
        app.state.recommendations_index = {}
        app.state.load_error = str(exc)


def _error_response(message: str) -> JSONResponse:
    return JSONResponse(status_code=500, content={"error": message})


def _ensure_loaded() -> Optional[JSONResponse]:
    if getattr(app.state, "load_error", None):
        return _error_response(app.state.load_error)
    return None


@app.get("/recommendations")
def get_all_recommendations() -> Any:
    error = _ensure_loaded()
    if error is not None:
        return error

    return app.state.recommendations_all


@app.get("/recommendations/{user_id}")
def get_recommendations_by_user(user_id: int) -> Any:
    error = _ensure_loaded()
    if error is not None:
        return error

    item = app.state.recommendations_index.get(int(user_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return item
