# Astronauts Prometheus Exporter

A small Python exporter developed as a Day 1 exercise for the **LINUXtips Descomplicando o Prometheus** course. It retrieves the number of people currently in space from the Open Notify API and exposes it as a Prometheus metric.

## Learning goals

This exercise puts the following Prometheus concepts into practice:

- Building a custom exporter with the Python Prometheus client.
- Using a **Gauge** for a value that can increase or decrease.
- Exposing metrics through an HTTP endpoint.
- Configuring Prometheus to scrape an exporter.

## How it works

1. The exporter starts an HTTP server on port **8898**.
2. It requests astronaut data from `http://api.open-notify.org/astros.json`.
3. It sets the `numero_de_astronautas` Gauge to the API's `number` field.
4. It waits 10 seconds, fetches the count again for console output, and repeats.

The metric is updated approximately every 10 seconds, plus the time spent making requests. The current implementation makes a separate API request for the console message.

## Requirements

- Python 3 with `pip` and `venv` support.
- Internet access to the Open Notify API.
- Prometheus, if you want to collect and query the metric.

## Run locally

From this project's directory, create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install requests prometheus-client
```

Start the exporter:

```bash
python exporter.py
```

In another terminal, inspect the metrics:

```bash
curl http://localhost:8898/metrics
```

The custom metric is named `numero_de_astronautas` (Portuguese for “number of astronauts”). Its value comes from the API response. The endpoint also includes default metrics provided by the Python Prometheus client.

Stop the exporter with `Ctrl+C`.

## Run with Docker

The project includes a `Dockerfile` based on `python:3.15-alpine`. It sets `/app` as the working directory, installs the dependencies from `requirements.txt` with `pip3 install --no-cache-dir`, copies the project files, and starts the exporter with `python3 exporter.py`. The image also includes OCI labels for the author, description, and version (`1.0.0`).

With Docker installed and running, build the image from this project's directory:

```bash
docker build -t astronauts-exporter:1.0.0 .
```

Start the container and publish the metrics port:

```bash
docker run -d --name astronauts-exporter -p 8898:8898 astronauts-exporter:1.0.0
```

The container needs internet access to query the Open Notify API. Check the metrics from the host:

```bash
curl http://localhost:8898/metrics
```

Inspect container logs:

```bash
docker logs astronauts-exporter
```

Python output may be buffered when running in the background, so console messages may take time to appear in the logs.

Stop and remove the container when finished:

```bash
docker stop astronauts-exporter
docker rm astronauts-exporter
```

## Configure Prometheus

Add this job under `scrape_configs` in your `prometheus.yml`:

```yaml
scrape_configs:
  - job_name: astronauts_exporter
    scrape_interval: 10s
    static_configs:
      - targets: ["localhost:8898"]
```

If your configuration already contains `scrape_configs`, append the job to that list. Restart or reload Prometheus after saving the configuration.

The target above assumes Prometheus and the exporter run on the same host without separate network namespaces. If Prometheus runs in a container or on another machine, replace `localhost` with an address it can use to reach the exporter.

Query the astronaut count in Prometheus with:

```promql
numero_de_astronautas
```

To check whether Prometheus can scrape the exporter, use:

```promql
up{job="astronauts_exporter"}
```

A value of `1` means the scrape succeeded; `0` means it failed.

## Project structure

```text
.
├── Dockerfile        # Container image definition
├── exporter.py       # API requests, Gauge updates, and HTTP metrics server
├── README.md
└── requirements.txt  # Python dependencies installed in the image
```

## Current limitations

This is a learning exercise. The API URL, listening port, and update interval are hardcoded in `exporter.py`. Requests have no explicit timeout or retry policy, and a request or parsing failure stops the exporter. The code does not explicitly validate HTTP status codes before parsing the response.

If the exporter exits, check the console output and connectivity to the API. If port `8898` is already in use, stop the conflicting process or change the port in `inicia_exporter()` and update the Prometheus target accordingly.
