#!/usr/bin/env python3

import argparse
import json
import logging
import os
import smtplib
import sys
from pathlib import Path
from typing import Optional
from email.message import EmailMessage

import psutil


def default_disk_path() -> str:
    if os.name == "nt":
        return os.environ.get("SystemDrive", "C:") + "\\"
    return "/"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Monitor CPU, memory, disk, and process health."
    )
    parser.add_argument("--cpu", type=float, default=80.0)
    parser.add_argument("--memory", type=float, default=80.0)
    parser.add_argument("--disk", type=float, default=80.0)
    parser.add_argument("--processes", type=int, default=500)
    parser.add_argument(
        "--path",
        default=default_disk_path(),
        help="Filesystem path or Windows drive to check",
    )
    parser.add_argument("--log")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--smtp-host", default=os.environ.get("SMTP_HOST"))
    parser.add_argument("--smtp-port", type=int, default=int(os.environ.get("SMTP_PORT", "587")))
    parser.add_argument("--smtp-user", default=os.environ.get("SMTP_USER"))
    parser.add_argument("--smtp-password", default=os.environ.get("SMTP_PASSWORD"))
    parser.add_argument("--smtp-from", default=os.environ.get("SMTP_FROM"))
    parser.add_argument("--smtp-to", action="append", default=None)
    parser.add_argument("--smtp-no-tls", action="store_true")
    args = parser.parse_args()

    for name in ("cpu", "memory", "disk"):
        threshold = getattr(args, name)
        if not 0.0 <= threshold <= 100.0:
            parser.error(f"--{name} must be between 0 and 100")
    if args.processes < 0:
        parser.error("--processes must be zero or greater")

    return args


def collect_report(args: argparse.Namespace) -> dict:
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    process_count = len(psutil.pids())

    alerts = []
    disk_error = None
    try:
        disk = psutil.disk_usage(args.path)
        disk_percent = round(disk.percent, 1)
    except (OSError, ValueError) as error:
        disk_error = str(error)
        disk_percent = None
        alerts.append(f"Disk check failed for {args.path}: {disk_error}")

    if cpu_percent > args.cpu:
        alerts.append(f"CPU usage {cpu_percent:.1f}% exceeds {args.cpu:.1f}%")
    if memory.percent > args.memory:
        alerts.append(f"Memory usage {memory.percent:.1f}% exceeds {args.memory:.1f}%")
    if disk_percent is not None and disk_percent > args.disk:
        alerts.append(f"Disk usage {disk_percent:.1f}% exceeds {args.disk:.1f}%")
    if process_count > args.processes:
        alerts.append(f"Process count {process_count} exceeds {args.processes}")

    return {
        "status": "ALERT" if alerts else "HEALTHY",
        "cpu_percent": round(cpu_percent, 1),
        "memory_percent": round(memory.percent, 1),
        "disk_percent": disk_percent,
        "process_count": process_count,
        "alerts": alerts,
        "disk_error": disk_error,
        "thresholds": {
            "cpu_percent": args.cpu,
            "memory_percent": args.memory,
            "disk_percent": args.disk,
            "process_count": args.processes,
        },
    }


def configure_logging(log_file: Optional[str]) -> logging.Logger:
    logger = logging.getLogger("system-health")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    if log_file:
        destination = Path(log_file)
        destination.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(destination)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def send_email_alert(args: argparse.Namespace, report: dict) -> None:
    recipients = args.smtp_to
    if not recipients:
        recipients = [
            recipient.strip()
            for recipient in os.environ.get("SMTP_TO", "").split(",")
            if recipient.strip()
        ]

    if not recipients:
        return
    if not args.smtp_host or not args.smtp_from:
        raise ValueError(
            "SMTP_HOST and SMTP_FROM are required when SMTP_TO is configured"
        )

    message = EmailMessage()
    message["Subject"] = f"System Health ALERT: {args.path}"
    message["From"] = args.smtp_from
    message["To"] = ", ".join(recipients)
    message.set_content(
        "\n".join(
            [
                f"Status: {report['status']}",
                f"Host: {os.environ.get('COMPUTERNAME') or os.uname().nodename}",
                f"Path: {args.path}",
                f"CPU: {report['cpu_percent']:.1f}%",
                f"Memory: {report['memory_percent']:.1f}%",
                f"Disk: {report['disk_percent']}",
                f"Processes: {report['process_count']}",
                "",
                "Alerts:",
                *report["alerts"],
            ]
        )
    )

    with smtplib.SMTP(args.smtp_host, args.smtp_port, timeout=10) as server:
        if not args.smtp_no_tls:
            server.starttls()
        if args.smtp_user:
            server.login(args.smtp_user, args.smtp_password or "")
        server.send_message(message)


def main() -> int:
    args = parse_args()
    report = collect_report(args)
    output = json.dumps(report, indent=2) if args.json else "\n".join(
        [
            f"Status: {report['status']}",
            f"CPU usage: {report['cpu_percent']:.1f}%",
            f"Memory usage: {report['memory_percent']:.1f}%",
            (
                f"Disk usage ({args.path}): unavailable"
                if report["disk_percent"] is None
                else f"Disk usage ({args.path}): {report['disk_percent']:.1f}%"
            ),
            f"Running processes: {report['process_count']}",
            *(f"ALERT: {alert}" for alert in report["alerts"]),
        ]
    )

    logger = configure_logging(args.log)
    if report["status"] == "ALERT":
        logger.warning(output)
        if args.smtp_to or os.environ.get("SMTP_TO"):
            try:
                send_email_alert(args, report)
                logger.info("Alert email sent to configured recipients")
            except (smtplib.SMTPException, OSError, ValueError) as error:
                logger.error("Failed to send alert email: %s", error)
        return 1

    logger.info(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
