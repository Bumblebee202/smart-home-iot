
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg

WORKDIR /workspace

RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY edge ./edge
COPY experiment ./experiment
COPY firmware ./firmware
COPY tests ./tests

CMD ["python", "-m", "edge.main", "generate", "--count", "60"]
