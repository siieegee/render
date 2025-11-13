#!/usr/bin/env bash

set -o errexit
set -o pipefail
set -o nounset

APP_ROOT="${RENDER_WORKDIR:-$(pwd)}"
export PYTHONPATH="${PYTHONPATH:-}:${APP_ROOT}"
export NLTK_DATA="${NLTK_DATA:-${APP_ROOT}/nltk_data}"

mkdir -p "${NLTK_DATA}"

python -m nltk.downloader \
  -d "${NLTK_DATA}" \
  stopwords wordnet omw-1.4 averaged_perceptron_tagger_eng punkt punkt_tab

exec uvicorn render.app.main:app --host 0.0.0.0 --port "${PORT:-10000}"

