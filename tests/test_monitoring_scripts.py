import importlib.util
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


system_health = load_module(
    "system_health_monitor",
    "scripts/system_health_monitor.py",
)
application_health = load_module(
    "application_health_checker",
    "scripts/application_health_checker.py",
)


class SystemHealthTests(unittest.TestCase):
    @patch.object(system_health.psutil, "pids", return_value=range(300))
    @patch.object(system_health.psutil, "disk_usage")
    @patch.object(system_health.psutil, "virtual_memory")
    @patch.object(system_health.psutil, "cpu_percent", return_value=50.0)
    def test_healthy_report(self, _cpu, virtual_memory, disk_usage, _pids):
        virtual_memory.return_value.percent = 40.0
        disk_usage.return_value.percent = 30.0
        args = Namespace(
            cpu=80.0,
            memory=80.0,
            disk=80.0,
            processes=500,
            path="/",
        )

        report = system_health.collect_report(args)

        self.assertEqual(report["status"], "HEALTHY")
        self.assertEqual(report["alerts"], [])

    @patch.object(system_health.psutil, "pids", return_value=range(501))
    @patch.object(system_health.psutil, "disk_usage")
    @patch.object(system_health.psutil, "virtual_memory")
    @patch.object(system_health.psutil, "cpu_percent", return_value=95.0)
    def test_alert_report(self, _cpu, virtual_memory, disk_usage, _pids):
        virtual_memory.return_value.percent = 90.0
        disk_usage.return_value.percent = 85.0
        args = Namespace(
            cpu=80.0,
            memory=80.0,
            disk=80.0,
            processes=500,
            path="/",
        )

        report = system_health.collect_report(args)

        self.assertEqual(report["status"], "ALERT")
        self.assertGreaterEqual(len(report["alerts"]), 4)


class ApplicationHealthTests(unittest.TestCase):
    def test_format_json_report(self):
        report = {
            "url": "https://example.com",
            "status": "UP",
            "http_status": 200,
            "detail": "OK",
        }

        output = application_health.format_report(report, json_output=True)

        self.assertIn('"status": "UP"', output)
        self.assertIn('"http_status": 200', output)


if __name__ == "__main__":
    unittest.main()
