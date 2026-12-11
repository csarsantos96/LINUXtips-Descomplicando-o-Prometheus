FROM python:3.15-alpine

LABEL org.opencontainers.image.authors="Cesar Santos"
LABEL org.opencontainers.image.description="Prometheus Exporter"
LABEL org.opencontainers.image.version="1.0.0"

WORKDIR /app

COPY requirements.txt .

RUN pip3 install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python3", "exporter.py"]