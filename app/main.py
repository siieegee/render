import json
import os
from typing import Dict, List
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.review_prediction import predict_review


def _parse_origins(raw_origins: str | None) -> List[str]:
    """
    Split a comma-separated list of origins into a cleaned list.

    When no origins are provided, fall back to a permissive wildcard to simplify
    demos. Supply ALLOWED_ORIGINS in production to tighten security.
    """
    if raw_origins is None:
        return ["*"]
    origins = [origin.strip() for origin in raw_origins.split(",")]
    return [origin for origin in origins if origin]


BACKEND_DIR = Path(__file__).resolve().parents[2] / "backend"
FEATURE_BASIS_PATH = BACKEND_DIR / "feature_basis.json"

app = FastAPI(
    title="USAD Tool API",
    version=os.getenv("APP_VERSION", "1.0.0"),
    description=(
        "Inference API for the USAD Tool anomaly detection model. "
        "Deployable on Render with pretrained artefacts bundled under `backend/`."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_parse_origins(os.getenv("ALLOWED_ORIGINS")),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ReviewRequest(BaseModel):
    review: str = Field(
        ...,
        min_length=1,
        description="Raw text of the product review to analyse for anomalies.",
    )


class ReviewResponse(BaseModel):
    prediction: str
    cluster: int
    distance: float
    threshold: float
    confidence: float
    processed_text: str
    features: Dict[str, float]


@app.get("/health", tags=["health"])
def health_check() -> Dict[str, str]:
    """Simple liveness probe for Render health checks."""
    return {"status": "ok"}


@app.post("/api/predict", response_model=ReviewResponse, tags=["prediction"])
def predict(review_request: ReviewRequest) -> ReviewResponse:
    """
    Run the full USAD inference pipeline on an arbitrary product review.

    The heavy lifting lives in `backend.review_prediction`; here we simply adapt
    its output to the deployed FastAPI interface.
    """
    return ReviewResponse(**predict_review(review_request.review))


@app.get("/api/feature-basis", tags=["metadata"])
def get_feature_basis() -> Dict[str, Dict[str, float]]:
    """
    Return the feature basis metadata when present on disk.

    The frontend can use this to render explanations for anomaly scores. When
    the artefact is missing, signal an empty structure instead of raising.
    """
    if FEATURE_BASIS_PATH.exists():
        return json.loads(FEATURE_BASIS_PATH.read_text())
    return {"normal": {}}

