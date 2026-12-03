#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# Run on a connected staging host matching the target OS, CPU and Python.
: "${TORCH_VERSION:?set tested torch version}"
: "${TORCHAUDIO_VERSION:?set matching torchaudio version}"
python3.10 -m venv build-env
build-env/bin/pip install "torch==$TORCH_VERSION" "torchaudio==$TORCHAUDIO_VERSION"
python3.10 -m zipfile -e app.zip build-src
build-env/bin/pip install -r build-src/backend/requirements.txt
build-env/bin/pip check
build-env/bin/pip freeze > requirements.lock
build-env/bin/pip wheel -r requirements.lock -w wheels
sha256sum wheels/*.whl > wheels.sha256
