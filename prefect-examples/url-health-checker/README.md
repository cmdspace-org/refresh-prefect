# URL Health Checker - Prefect Example

A simple Prefect 3 flow that checks URL health and generates reports.

## Setup

1. **Install dependencies with Poetry:**
   ```bash
   poetry install
   ```

2. **Or install with pip:**
   ```bash
   pip install prefect httpx
   ```

## Running the Example

### Simple Version (35 lines)
```bash
python simple_health_checker.py
```

### Full Featured Version
```bash
python url_health_checker.py
```

## Deploying to Prefect Server

1. **Connect to your Prefect server:**
   ```bash
   poetry run prefect config set PREFECT_API_URL="http://20.185.215.249/api"
   ```

2. **Deploy the flow:**
   ```bash
   poetry run python deploy_flow.py
   ```

3. **Trigger a flow run:**
   ```bash
   poetry run prefect deployment run "url-health-checker/demo-url-health-checker"
   ```

4. **Run demo scenarios:**
   ```bash
   poetry run python demo_run.py
   ```

## Example Output

```
Health Check Report
====================
Total URLs: 3
Healthy: 2 (66.7%)
Failed: 1

✅ https://www.google.com - 200
❌ https://httpstat.us/404 - 404
✅ https://www.github.com - 200
```

## Features

- **URL Health Checking**: Tests HTTP status codes and response times
- **Error Handling**: Retries failed requests automatically
- **Concurrent Execution**: Checks multiple URLs in parallel
- **Simple Reporting**: Generates easy-to-read reports
- **Prefect Integration**: Full logging and monitoring via Prefect UI