"""MEMBRE A — comparer la même image avant et après compression."""
import argparse
from pathlib import Path

import cv2
import numpy as np


def compare_images(original_path, decoded_path):
    """MSE et PSNR sur les trois canaux BGR 8 bits, sans redimensionnement.

    Vérifier soi-même que les deux images correspondent au même instant.
    Les noms de fichiers ne garantissent pas cet appariement.
    """
    images = []
    for path in (original_path, decoded_path):
        if not Path(path).is_file():
            raise FileNotFoundError(f"Image introuvable : {path}")
        image = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Image illisible : {path}")
        images.append(image)

    original, decoded = images
    if original.shape != decoded.shape:
        raise ValueError("Les deux images doivent avoir les mêmes dimensions.")

    # En uint8, une différence négative provoquerait un débordement.
    difference = original.astype(np.float64) - decoded.astype(np.float64)
    mse = float(np.mean(difference ** 2))
    psnr = float("inf") if mse == 0 else float(10 * np.log10(255 ** 2 / mse))
    return mse, psnr


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original")
    p.add_argument("decoded")
    a = p.parse_args()
    try:
        mse, psnr = compare_images(a.original, a.decoded)
        print("MSE :", mse, "| PSNR (dB) :", psnr)
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
