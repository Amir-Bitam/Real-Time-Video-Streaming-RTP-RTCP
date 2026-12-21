"""Format CSV partagé. Une mesure inconnue reste vide, jamais zéro inventé."""
import csv
from datetime import datetime, timezone
from pathlib import Path

from config import Settings

PARAM_FIELDS = (
    "run_id", "role", "elapsed_s", "interval_s", "mode", "source",
    "width", "height", "fps_target", "bitrate_target_kbps", "gop_max",
    "buffer_ms", "drop_target_percent",
)
METRIC_FIELDS = (
    "fps_actual", "rtp_packets_total", "rtp_bytes_total", "rtp_kbps",
    "encoded_bytes_total", "encoded_kbps", "rtcp_sent_total",
    "rtcp_received_total", "lost_packets_total", "loss_interval_percent",
    "jitter_ms", "rtt_ms",
)
CSV_FIELDS = PARAM_FIELDS + METRIC_FIELDS


class MetricsLog:
    """Un fichier distinct par exécution et rôle, même run_id pour les associer."""
    def __init__(self, settings: Settings, role: str):
        if role not in ("sender", "receiver"):
            raise ValueError("Rôle inconnu")
        settings.output_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        self.path = Path(settings.output_dir) / f"{settings.run_id}_{role}_{stamp}.csv"
        self.stream = self.path.open("x", newline="", encoding="utf-8")
        self.writer = csv.DictWriter(self.stream, fieldnames=CSV_FIELDS)
        self.writer.writeheader()
        self.stream.flush()
        self.params = {
            "run_id": settings.run_id, "role": role, "mode": settings.mode,
            "source": settings.source, "width": settings.width, "height": settings.height,
            "fps_target": settings.fps, "bitrate_target_kbps": settings.bitrate_kbps,
            "gop_max": settings.gop, "buffer_ms": settings.buffer_ms,
            "drop_target_percent": settings.drop_percent,
        }

    def write(self, elapsed_s: float, interval_s: float, values: dict):
        if set(values) - set(METRIC_FIELDS):
            raise ValueError("Métrique hors contrat CSV")
        self.writer.writerow({
            **self.params, "elapsed_s": round(elapsed_s, 3),
            "interval_s": round(interval_s, 3), **values,
        })
        self.stream.flush()

    def close(self):
        self.stream.close()
