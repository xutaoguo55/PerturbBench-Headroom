FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml README.md requirements.lock ./
COPY src ./src
RUN pip install --no-cache-dir .[anndata,dev]
COPY configs ./configs
COPY docs ./docs
COPY MODEL_CARD.md LIMITATIONS.md REPRODUCIBILITY_CHECKLIST.md PLAN.md ./
ENTRYPOINT ["python", "-m", "perturbshift_uq.cli"]
