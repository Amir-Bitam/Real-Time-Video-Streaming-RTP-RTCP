"""MEMBRE A — analyse facultative de qualité sur images réellement appariées."""
import argparse


def compare_images(original_path, decoded_path):
    """TODO A5 : charger les deux images avec cv2.imread.
    Vérifier dimensions et appariement temporel AVANT comparaison.
    Convertir en float avant soustraction (éviter overflow uint8).
    Calculer MSE puis PSNR (inf si MSE=0). Renvoyer (mse, psnr_db).
    Ne pas utiliser deux frames webcam prises à des instants différents.
    """
    raise NotImplementedError("A5 : MSE et PSNR")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original")
    p.add_argument("decoded")
    a = p.parse_args()
    try:
        mse, psnr = compare_images(a.original, a.decoded)
        print("MSE :", mse, "| PSNR (dB) :", psnr)
    except NotImplementedError as exc:
        raise SystemExit(f"Squelette non terminé : {exc}")


if __name__ == "__main__":
    main()
