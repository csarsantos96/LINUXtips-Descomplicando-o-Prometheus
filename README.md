# Astronauts Prometheus Exporter

A small Python exporter developed as a Day 1 exercise for the **LINUXtips Descomplicando o Prometheus** course. It retrieves the number and names of people currently in space, along with the current ISS position, from the Open Notify API and exposes them as Prometheus metrics.

## Learning goals

This exercise puts the following Prometheus concepts into practice:

- Building a custom exporter with the Python Prometheus client.
- Using a **Gauge** for a value that can increase or decrease.
- Using labels to expose a metric for each astronaut.
- Exposing metrics through an HTTP endpoint.
- Configuring Prometheus to scrape an exporter.
- Packaging and running the exporter with Docker.

## How it works

1. The exporter starts an HTTP server on port **8898**.
2. It requests astronaut data from `http://api.open-notify.org/astros.json`.
3. It sets the `numero_de_astronautas` Gauge to the API's `number` field.
4. It requests the ISS position from `http://api.open-notify.org/iss-now.json` and updates the longitude and latitude Gauges using the same response.
5. It requests astronaut data again to retrieve the names, clears the previous name series, and sets one labeled series per astronaut to `1`.
6. It prints the count, names, longitude, and latitude to the console, waits 10 seconds, and repeats.

Each successful cycle makes three API requests: two for astronaut data and one for the ISS position. The update interval is 10 seconds plus the time spent processing requests. Update errors are logged, and the loop tries again after the same delay.

## Common Prometheus metric types

Prometheus instrumentation uses four core metric types. These describe how measurements behave, rather than Python data types such as `int` or `str`.

| Type | Behavior | Typical examples |
| --- | --- | --- |
| **Counter** | Accumulates events; increases or resets on restart. | Total requests or errors, such as `api_requests_total`. |
| **Gauge** | Represents a current value that can rise or fall. | Memory usage, temperature, astronaut count, or ISS coordinates. |
| **Histogram** | Groups observations into buckets and tracks their count and sum. | Request durations or response sizes. |
| **Summary** | Tracks observation count and sum; can calculate quantiles in the client when supported. | Request durations with client-calculated percentiles. |

Use `rate(api_requests_total[5m])` for a Counter's per-second event rate. Use a Gauge directly to read its current value.

Classic Histograms expose `_bucket`, `_sum`, and `_count` series; native Histograms use composite samples. Histogram quantiles are calculated in Prometheus. Summary quantiles are calculated in the client and cannot be combined across instances by averaging them.

This exporter uses **Gauges** for all custom metrics. Astronaut names are string labels; each labeled series has the numeric value `1`.

References: [Prometheus metric types](https://prometheus.io/docs/concepts/metric_types/) and [Histograms and summaries](https://prometheus.io/docs/practices/histograms/).

## Available metrics

All custom metrics are Gauges:

| Metric | Labels | Description |
| --- | --- | --- |
| `numero_de_astronautas` | None | Number of people currently in space, across all spacecraft reported by the API. |
| `nomes_dos_astronautas` | `nome` | One series per astronaut, with their name in the `nome` label and a value of `1`. |
| `longitude_iss` | None | Current ISS longitude in degrees. |
| `latitude_iss` | None | Current ISS latitude in degrees. |

The endpoint also includes default metrics provided by the Python Prometheus client. Console output is separate from metric collection: `print()` displays values, while `Gauge.set()` updates the values exposed to Prometheus.

## Requirements

- Python 3 with `pip` and `venv` support.
- Internet access to the Open Notify API.
- Prometheus, if you want to collect and query the metric.

## Run locally

From this project's directory, create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the exporter:

```bash
python exporter.py
```

In another terminal, inspect the metrics:

```bash
curl http://localhost:8898/metrics
```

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

List the astronaut name series:

```promql
nomes_dos_astronautas
```

Query the ISS coordinates separately:

```promql
longitude_iss
```

```promql
latitude_iss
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

This is a learning exercise. The API URLs, listening port, and update interval are hardcoded in `exporter.py`. Astronaut requests use a 10-second timeout and validate HTTP status codes. The ISS position request has no explicit timeout or HTTP status validation, so it can block the update loop.

When an update fails, the loop logs the error and continues after 10 seconds. Metrics may retain values from previous cycles, and updates made before the failure remain applied. A successful Prometheus scrape therefore confirms endpoint availability, but does not guarantee that the API data is fresh. The astronaut count and names come from separate requests and may represent different moments.

If the exporter exits, check the console output and connectivity to the API. If port `8898` is already in use, stop the conflicting process or change the port in `inicia_exporter()` and update the Prometheus target accordingly.
