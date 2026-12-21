# Problem Statement 2

This standalone project implements two selected objectives from Problem Statement 2:

1. System Health Monitoring Script
2. Application Health Checker

It is independent of the Wisecow repository and uses Python standard libraries plus `psutil`.

## Selected objectives

### 1. System Health Monitoring Script

The script checks:

- CPU utilization
- Memory utilization
- Disk utilization
- Running process count

If a metric exceeds its configured threshold, the script prints an `ALERT`, writes it to an optional log file, and exits with status `1`.

### 2. Application Health Checker

The script sends an HTTP/HTTPS request and reports whether an application is `UP` or `DOWN`.

HTTP status codes are classified using a configurable accepted range:

- Default minimum: `200`
- Default maximum: `399`
- Default timeout: `5` seconds

It exits with status `0` when the application is `UP` and status `1` when it is unavailable or returns an unsuccessful status.

## Implemented files

| File | Purpose |
|---|---|
| `scripts/system_health_monitor.py` | Collects system health metrics and emits alerts |
| `scripts/application_health_checker.py` | Checks application availability through HTTP/HTTPS |
| `tests/test_monitoring_scripts.py` | Unit tests for healthy, alert, and JSON behavior |
| `requirements.txt` | Python dependency declarations |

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

Verify Python:

```powershell
python --version
python -m pip --version
```

If using the installed Python 3.15 executable on Windows:

```powershell
$python = "$env:LOCALAPPDATA\Programs\Python\Python315\python.exe"
& $python --version
& $python -m pip --version
```

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

## System Health Monitoring

Run with defaults:

```powershell
python scripts/system_health_monitor.py
```

Default thresholds:

| Metric | Default threshold |
|---|---:|
| CPU | 80% |
| Memory | 80% |
| Disk | 80% |
| Processes | 500 |

Customize thresholds:

```powershell
python scripts/system_health_monitor.py `
  --cpu 80 `
  --memory 80 `
  --disk 80 `
  --processes 500
```

The disk default is OS-aware:

- Linux: `/`
- Windows: the system drive, normally `C:\`

Check disk usage for another path:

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

The JSON report includes:

- Overall status
- CPU percentage
- Memory percentage
- Disk percentage
- Process count
- Triggered alerts
- Configured thresholds

The exit code is:

- `0`: healthy
- `1`: one or more thresholds exceeded

## Email alerts

The system-health script can send an email only when an alert occurs.

Example with environment variables in PowerShell:

```powershell
$env:SMTP_HOST = "smtp.gmail.com"
$env:SMTP_PORT = "587"
$env:SMTP_USER = "your-email@gmail.com"
$env:SMTP_PASSWORD = "your-app-password"
$env:SMTP_FROM = "your-email@gmail.com"
$env:SMTP_TO = "recipient@example.com"

python scripts\system_health_monitor.py --cpu 80 --memory 80 --disk 80
```

For multiple recipients, separate addresses with commas:

```text
SMTP_TO=recipient1@example.com,recipient2@example.com
```

Pass email settings directly:

```powershell
python scripts\system_health_monitor.py `
  --smtp-host smtp.gmail.com `
  --smtp-port 587 `
  --smtp-user "your-email@gmail.com" `
  --smtp-password "your-app-password" `
  --smtp-from "your-email@gmail.com" `
  --smtp-to "recipient@example.com"
```

For an SMTP server that does not use STARTTLS:

```powershell
python scripts\system_health_monitor.py --smtp-no-tls --smtp-to "recipient@example.com"
```

Email sending requires:

- SMTP host
- SMTP sender
- One or more recipients
- A valid SMTP username/password when authentication is required

Gmail requires an App Password instead of the normal account password. Do not commit SMTP passwords to GitHub.

Clear the PowerShell environment after testing:

```powershell
Remove-Item Env:SMTP_HOST,Env:SMTP_PORT,Env:SMTP_USER,Env:SMTP_PASSWORD,Env:SMTP_FROM,Env:SMTP_TO
```

Example healthy console output:

```text
Status: HEALTHY
CPU usage: 12.3%
Memory usage: 45.2%
Disk usage (/): 61.0%
Running processes: 233
```

Example alert console output:

```text
Status: ALERT
ALERT: Memory usage 86.3% exceeds 80.0%
```

## Application Health Checker

Check a public application:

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

Example:

```text
Application: https://wisecow.local
Status: UP
HTTP status: 200
Detail: ; content-type=unknown
```

Test a down application:

```powershell
python scripts/application_health_checker.py http://localhost:1 --timeout 2
echo $LASTEXITCODE
```

Expected status: `DOWN`; expected exit code: `1`.

## Tests

Run unit tests:

```powershell
python -m unittest discover -s tests -v
```

The tests verify:

- A healthy system report
- Alerts for CPU, memory, disk, and process thresholds
- Successful HTTP `200`
- Unsuccessful HTTP `404`
- Unreachable application behavior
- JSON report formatting

Expected test output:

```text
Ran 3 tests
OK
```

## Complete verification sequence

```powershell
cd C:\Users\NSDas\Documents\Tasks\lyadhav\Problem-Statement-2

$python = "$env:LOCALAPPDATA\Programs\Python\Python315\python.exe"

& $python -m pip install -r requirements.txt
& $python -m unittest discover -s tests -v

& $python scripts\system_health_monitor.py
& $python scripts\application_health_checker.py https://wisecow.local --insecure
& $python scripts\application_health_checker.py http://localhost:1 --timeout 2
```

## Linux usage

Use `python3` instead of `python`:

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 scripts/system_health_monitor.py
python3 scripts/application_health_checker.py https://example.com
```
