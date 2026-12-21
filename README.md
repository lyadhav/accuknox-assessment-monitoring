# Problem Statement 2

This standalone project implements two Python objectives:

1. System Health Monitoring Script
2. Application Health Checker

It is independent of the Wisecow repository.

## Structure

```text
Problem-Statement-2/
|-- README.md
|-- requirements.txt
|-- scripts/
|   |-- system_health_monitor.py
|   `-- application_health_checker.py
`-- tests/
    `-- test_monitoring_scripts.py
```

## Prerequisites

- Python 3.9 or newer
- `pip`
- Linux or Windows

Install the dependency:

```powershell
cd C:\Users\NSDas\Documents\Tasks\lyadhav\Problem-Statement-2
python -m pip install -r requirements.txt
```

Linux equivalent:

```bash
cd /path/to/Problem-Statement-2
python3 -m pip install -r requirements.txt
```

## System Health Monitoring

Run:

```powershell
python scripts/system_health_monitor.py
```

The script reports CPU usage, memory usage, disk usage, and running process count.

Customize thresholds:

```powershell
python scripts/system_health_monitor.py `
  --cpu 80 `
  --memory 80 `
  --disk 80 `
  --processes 500
```

Check disk usage for a specific path:

```powershell
python scripts/system_health_monitor.py --path C:\
```

Write output to a log:

```powershell
python scripts/system_health_monitor.py --log system-health.log
```

Output JSON:

```powershell
python scripts/system_health_monitor.py --json
```

The exit code is:

- `0`: healthy
- `1`: one or more thresholds exceeded

## Application Health Checker

Check an application:

```powershell
python scripts/application_health_checker.py https://example.com
```

Check a local HTTP application:

```powershell
python scripts/application_health_checker.py http://localhost:8080
```

Check a local HTTPS application with a self-signed certificate:

```powershell
python scripts/application_health_checker.py https://wisecow.local --insecure
```

Configure a timeout:

```powershell
python scripts/application_health_checker.py https://example.com --timeout 10
```

Configure successful HTTP status values:

```powershell
python scripts/application_health_checker.py https://example.com --min-status 200 --max-status 204
```

Output JSON:

```powershell
python scripts/application_health_checker.py https://example.com --json
```

The exit code is:

- `0`: application is UP
- `1`: application is DOWN or returned an unsuccessful HTTP status

## Tests

Run unit tests:

```powershell
python -m unittest discover -s tests -v
```
