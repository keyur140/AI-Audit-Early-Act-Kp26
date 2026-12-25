# AI AUDIT ACT KP26: a clean computer in a box. Author: KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X).
# SPDX-License-Identifier: AGPL-3.0-only
#   docker build -t ai-audit-act-kp26 .
#   docker run --rm ai-audit-act-kp26                  # check the project and run every test
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements-lock.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir -r requirements-lock.txt
COPY . .
RUN useradd --create-home auditor && chown -R auditor /app
USER auditor
ENV PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
CMD ["sh", "-c", "python verify.py && python -m unittest discover -s checks && python -m pytest -q -p no:cacheprovider"]
