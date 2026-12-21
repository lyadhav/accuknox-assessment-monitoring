#!/usr/bin/env python3

import argparse
import json
import ssl
import sys
import socket
import urllib.error
import urllib.request


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check whether an application is available over HTTP."
    )
    parser.add_argument("url")
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--insecure", action="store_true")
    parser.add_argument("--min-status", type=int, default=200)
    parser.add_argument("--max-status", type=int, default=399)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    if not 100 <= args.min_status <= 599:
        parser.error("--min-status must be between 100 and 599")
    if not 100 <= args.max_status <= 599:
        parser.error("--max-status must be between 100 and 599")
    if args.min_status > args.max_status:
        parser.error("--min-status cannot exceed --max-status")

    return args


def check_application(args: argparse.Namespace) -> dict:
    context = ssl.create_default_context()
    if args.insecure:
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
    else:
        context = None
    request = urllib.request.Request(
        args.url,
        headers={"User-Agent": "application-health-checker/1.0"},
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=args.timeout,
            context=context,
        ) as response:
            status = response.status
            detail = f"{response.reason}; content-type={response.headers.get('Content-Type', 'unknown')}"
    except urllib.error.HTTPError as error:
        status = error.code
        detail = str(error.reason)
    except urllib.error.URLError as error:
        return {
            "url": args.url,
            "status": "DOWN",
            "http_status": None,
            "detail": str(error.reason),
        }
    except (TimeoutError, socket.timeout):
        return {
            "url": args.url,
            "status": "DOWN",
            "http_status": None,
            "detail": f"Request timed out after {args.timeout:.1f} seconds",
        }

    is_up = args.min_status <= status <= args.max_status
    return {
        "url": args.url,
        "status": "UP" if is_up else "DOWN",
        "http_status": status,
        "detail": detail,
    }


def format_report(report: dict, json_output: bool) -> str:
    if json_output:
        return json.dumps(report, indent=2)

    return "\n".join(
        [
            f"Application: {report['url']}",
            f"Status: {report['status']}",
            f"HTTP status: {report['http_status'] or 'unreachable'}",
            f"Detail: {report['detail']}",
        ]
    )


def main() -> int:
    args = parse_args()
    report = check_application(args)
    print(format_report(report, args.json))
    return 0 if report["status"] == "UP" else 1


if __name__ == "__main__":
    sys.exit(main())
