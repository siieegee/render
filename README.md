# Render Deployment Guide

This directory bundles everything required to deploy the USAD Tool FastAPI
service on [Render](https://render.com/).

## Directory contents

- `app/main.py` – production-ready FastAPI application that wraps the trained
  anomaly detection pipeline under `backend/`.
- `requirements.txt` – Python dependencies for the API runtime.
- `start.sh` – launch script that wires up environment variables, downloads the
  required NLTK corpora, and starts Uvicorn.
- `render.yaml` – Render infrastructure as code file for reproducible deploys.

## Prerequisites

- A Render account with permissions to create web services.
- The pretrained artefacts shipped under the repository's `backend/` directory.
- Python 3.11 runtime (configured in `render.yaml`).

## Deployment steps

1. Push the project (including this `render/` directory) to a remote Git
   repository accessible by Render.
2. In the Render dashboard, choose **New > Web Service**, then connect the
   repository.
3. Render automatically detects `render.yaml` and suggests creating the service.
   Accept the defaults or customise as needed (e.g. service name, region).
4. Adjust environment variables in the Render UI:
   - `ALLOWED_ORIGINS` – comma-separated list of frontend origins that should be
     allowed to call the API.
   - `APP_VERSION` – optional string exposed via the OpenAPI schema.
   - `NLTK_DATA` – optional custom path if you prefer a different NLTK cache
     location; defaults to `/opt/render/project/src/nltk_data`.
5. Kick off the first deploy. Render will install dependencies, download NLTK
   corpora, and start the FastAPI server via `uvicorn`.

## Validation

- After deployment, use Render's dashboard to copy the public URL.
- Hit `GET /health` to ensure the service is alive.
- Exercise `POST /api/predict` with sample payloads to confirm the pipeline is
  operational.

## Local smoke test

To run the same setup locally, execute:

```bash
pip install -r render/requirements.txt
bash render/start.sh
```

The API listens on `http://0.0.0.0:10000` by default.

