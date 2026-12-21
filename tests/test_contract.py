"""Tests du socle, indépendants de GStreamer et des TODO des étudiants."""
import csv
import tempfile
import unittest
from pathlib import Path

import config
from metrics import CSV_FIELDS, MetricsLog
from reference_peer import reference_receiver, reference_sender


class ContractTests(unittest.TestCase):
    def test_safe_default(self):
        s = config.parse_args("test", [])
        self.assertEqual((s.sender_ip, s.receiver_ip), ("127.0.0.1", "127.0.0.1"))
        self.assertEqual(s.source, "test")

    def test_ethernet_defaults(self):
        s = config.parse_args("test", ["--mode", "ethernet"])
        self.assertEqual((s.sender_ip, s.receiver_ip), ("192.168.10.1", "192.168.10.2"))

    def test_port_uniqueness(self):
        self.assertEqual(len({config.RTP_PORT, config.RTCP_SR_PORT, config.RTCP_RR_PORT}), 3)

    def test_reference_contract(self):
        s = config.parse_args("test", ["--mode", "ethernet", "--headless", "--drop-percent", "5"])
        a, b = reference_sender(s), reference_receiver(s)
        self.assertIn("host=192.168.10.2 port=5000", a)
        self.assertIn("address=192.168.10.2 port=5000", b)
        self.assertIn("host=192.168.10.2 port=5001", a)
        self.assertIn("address=192.168.10.2 port=5001", b)
        self.assertIn("host=192.168.10.1 port=5005", b)
        self.assertIn("address=192.168.10.1 port=5005", a)
        self.assertIn("pt=96", a)
        self.assertIn("clock-rate=(int)90000,payload=(int)96", b)
        self.assertIn("drop-probability=0.050000", b)

    def test_csv_unknown_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = config.parse_args("test", ["--output-dir", tmp, "--run-id", "demo"])
            log = MetricsLog(s, "sender")
            try:
                log.write(1, 1, {"fps_actual": 30, "rtp_packets_total": 100})
            finally:
                log.close()
            with Path(log.path).open(newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                row = next(reader)
                self.assertEqual(reader.fieldnames, list(CSV_FIELDS))
                self.assertEqual(row["fps_actual"], "30")
                self.assertEqual(row["jitter_ms"], "")
                self.assertEqual(row["run_id"], "demo")

    def test_csv_rejects_unknown_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = config.parse_args("test", ["--output-dir", tmp])
            log = MetricsLog(s, "receiver")
            try:
                with self.assertRaises(ValueError):
                    log.write(1, 1, {"wrong": 10})
            finally:
                log.close()


if __name__ == "__main__":
    unittest.main()
