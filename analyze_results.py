"""MEMBRE B — analyse des CSV des deux postes après expérimentation."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from metrics import CSV_FIELDS, PARAM_FIELDS


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != list(CSV_FIELDS):
            raise ValueError(f"CSV incompatible : {path}")
        return list(reader)


def summarize(rows):
    """Analyser chaque rôle sur sa propre période active, sans aligner les horloges."""
    if len({r["run_id"].startswith("SYNTHETIC") for r in rows}) > 1:
        raise ValueError("Séparer les données fictives des mesures réelles.")
    groups = defaultdict(list)
    fields = [k for k in PARAM_FIELDS if k not in ("elapsed_s", "interval_s")]
    for row in rows:
        groups[tuple(row[k] for k in fields)].append(row)

    summary = []
    for key, samples in groups.items():
        result = dict(zip(fields, key))
        if any(float(r["interval_s"]) <= 0 for r in samples):
            raise ValueError("Intervalle de mesure invalide.")
        if any(float(b["elapsed_s"]) <= float(a["elapsed_s"]) for a, b in zip(samples, samples[1:])):
            raise ValueError(f"Chronologie ambiguë pour {key[0]} / {key[1]}. Utiliser un run_id unique.")

        # Garder les interruptions internes, même si aucun paquet ne passe.
        active = []
        for i, row in enumerate(samples):
            before = samples[i - 1] if i else {}
            packets = row["rtp_packets_total"]
            prior = before.get("rtp_packets_total", "0")
            received = packets != "" and prior != "" and int(packets) > int(prior)
            if received or any(float(row[k] or 0) > 0 for k in ("fps_actual", "rtp_kbps", "encoded_kbps")):
                active.append(i)
        if not active:
            print(f"{key[0]} / {key[1]} — aucun flux identifiable")
            continue
        first, last = active[0], active[-1]
        window = samples[first:last + 1]

        def average(field):
            values = [(float(r[field]), float(r["interval_s"])) for r in window if r[field] != ""]
            duration = sum(dt for _, dt in values)
            return sum(v * dt for v, dt in values) / duration if duration else None

        def delta(field):
            end = window[-1][field]
            if end == "":
                return None
            start = samples[first - 1][field] if first else ""
            if start != "":
                return int(end) - int(start)
            # Au lancement les compteurs partent de zéro. Un extrait peut commencer plus tard.
            from_start = float(samples[0]["elapsed_s"]) <= float(samples[0]["interval_s"]) + 0.001
            if from_start and (first == 0 or field == "lost_packets_total"):
                return int(end)
            return None

        for field in ("fps_actual", "rtp_kbps", "encoded_kbps", "jitter_ms", "rtt_ms"):
            result[field] = average(field)
        for field in ("rtp_packets_total", "lost_packets_total", "rtcp_sent_total", "rtcp_received_total"):
            result[field] = delta(field)
        packets, lost = result["rtp_packets_total"], result["lost_packets_total"]
        result["loss_percent"] = None
        if lost is not None and packets is not None and packets + lost:
            result["loss_percent"] = 100 * lost / (packets + lost)
        raw = int(result["width"]) * int(result["height"]) * float(result["fps_target"]) * 12 / 1000
        encoded = result["encoded_kbps"]
        result["gain_percent"] = 100 * (1 - encoded / raw) if encoded is not None and raw else None
        result["duration_s"] = sum(float(r["interval_s"]) for r in window)
        summary.append(result)
    return summary


def plot_summary(summary, output_dir):
    """Comparer les configurations observées sans attribuer les écarts à un seul facteur."""
    import matplotlib.pyplot as plt

    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True, parents=True)
    synthetic = any(r["run_id"].startswith("SYNTHETIC") for r in summary)
    prefix = "DONNÉES FICTIVES — " if synthetic else ""
    charts = [
        ("fps", "Cadence vidéo", "Images/s", [("fps_actual", "Cadence")]),
        ("debits", "Débits vidéo et RTP", "kbit/s", [("bitrate_target_kbps", "Cible H.264"),
         ("encoded_kbps", "H.264 mesuré"), ("rtp_kbps", "RTP mesuré")]),
        ("compression", "Gain par rapport au débit I420 théorique", "%", [("gain_percent", "Gain")]),
        ("pertes", "Pertes RTP à la réception", "%", [("drop_target_percent", "Simulation"),
         ("loss_percent", "Observation")]),
        ("jitter", "Jitter moyen à la réception", "ms", [("jitter_ms", "Jitter")]),
    ]
    for name, title, unit, series in charts:
        data = [r for r in summary if r[series[-1][0]] is not None
                or (name == "debits" and r["encoded_kbps"] is not None)]
        if not data:
            continue
        labels = [
            f"{r['run_id']} · {r['role']}\n{r['mode']} · {r['source']} · "
            f"{r['width']}×{r['height']} à {r['fps_target']} im/s\n"
            f"{r['bitrate_target_kbps']} kbit/s · GOP {r['gop_max']} · "
            f"tampon {r['buffer_ms']} ms · perte {r['drop_target_percent']} %"
            for r in data
        ]
        fig, ax = plt.subplots(figsize=(11, 2 + 0.85 * len(data)), layout="constrained")
        height = 0.75 / len(series)
        for j, (field, label) in enumerate(series):
            points = [(i, float(r[field])) for i, r in enumerate(data) if r[field] is not None]
            if points:
                positions = [i + (j - (len(series) - 1) / 2) * height for i, _ in points]
                bars = ax.barh(positions, [v for _, v in points], height, label=label)
                ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=8)
        ax.set_yticks(range(len(data)), labels, fontsize=9)
        ax.invert_yaxis()
        ax.set(title=prefix + title, xlabel=unit)
        if all(bar.get_width() == 0 for bar in ax.patches):
            ax.set_xlim(0, 1)
        ax.grid(axis="x", alpha=0.2)
        ax.margins(x=0.15)
        if len(series) > 1:
            fig.legend(loc="outside lower center", ncol=3)
        fig.savefig(output_dir / f"{name}.png", dpi=200)
        plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+", type=Path, help="CSV d'une ou plusieurs expériences")
    p.add_argument("--output-dir", type=Path, default=Path("results"))
    a = p.parse_args()
    try:
        rows = [row for path in a.files for row in read_csv(path)]
        if not rows:
            p.error("Aucune mesure disponible.")
        synthetic = rows[0]["run_id"].startswith("SYNTHETIC")
        if synthetic:
            print("DONNÉES FICTIVES — ne pas citer comme résultats expérimentaux.")
        summary = summarize(rows)
        if not summary:
            return
        print("Essai | rôle | cible kbit/s | GOP | tampon ms | perte cible % | "
              "s | FPS | RTP kbit/s | H.264 kbit/s | paquets | perdus | perte % | "
              "jitter ms | RTT ms | RTCP émis | reçus | gain %")
        for r in summary:
            fields = ("duration_s", "fps_actual", "rtp_kbps", "encoded_kbps", "rtp_packets_total",
                      "lost_packets_total", "loss_percent", "jitter_ms", "rtt_ms",
                      "rtcp_sent_total", "rtcp_received_total", "gain_percent")
            values = ["—" if r[k] is None else str(round(r[k], 3)) for k in fields]
            print(r["run_id"], r["role"], r["bitrate_target_kbps"], r["gop_max"],
                  r["buffer_ms"], r["drop_target_percent"], *values, sep=" | ")
        folder = "fictif" if synthetic else "analyse"
        output = a.output_dir / f"{folder}_{datetime.now():%Y%m%d_%H%M%S_%f}"
        plot_summary(summary, output)
        print("Graphiques :", output)
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
