"""MEMBRE B — analyse des CSV des deux postes après expérimentation."""
import argparse
import csv
from pathlib import Path

from metrics import CSV_FIELDS


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != list(CSV_FIELDS):
            raise ValueError(f"CSV incompatible : {path}")
        return list(reader)


def summarize(rows):
    """TODO B5 : ignorer les valeurs vides et le démarrage.
    Débit moyen pondéré par interval_s, FPS moyen, perte/jitter, etc.
    Ne pas moyenner les compteurs cumulés; calculer leurs deltas.
    Regrouper par run_id, rôle et configuration; ne pas aligner les horloges.
    """
    raise NotImplementedError("B5 : statistiques expérimentales")


def plot_summary(summary, output_dir):
    """TODO B6 : graphique(s) Matplotlib à partir des VRAIS résultats.
    Indiquer unités et paramètres, séparer séries A/B et cas de mesure.
    """
    raise NotImplementedError("B6 : graphiques")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+", type=Path, help="CSV réels")
    p.add_argument("--output-dir", type=Path, default=Path("results"))
    a = p.parse_args()
    try:
        rows = [row for path in a.files for row in read_csv(path)]
        if not rows:
            p.error("Aucune mesure disponible.")
        summary = summarize(rows)
        a.output_dir.mkdir(exist_ok=True, parents=True)
        plot_summary(summary, a.output_dir)
    except NotImplementedError as exc:
        raise SystemExit(f"Squelette non terminé : {exc}")


if __name__ == "__main__":
    main()
