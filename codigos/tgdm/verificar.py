"""Check all external scores and exercise the decision and vegetation thresholds."""

import csv
import math
from pathlib import Path
from tgdm import MODEL, classify, decision

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf8", newline="") as fp:
        return list(csv.DictReader(fp))


def verify():
    samples = read("entrada_443.csv")
    results = read("resultado_443.csv")
    expected = {r["id"]: r for r in results}
    if not (len(expected) == len(samples) == len(results) == 443):
        raise ValueError("Expected 443 distinct results")
    if set(expected) != {r["id"] for r in samples}:
        raise ValueError("Check segment identifiers")
    matrix = [[0, 0], [0, 0]]
    labels = ["graminea", "arvore"]
    for row in samples:
        score, label = classify(row)
        saved = expected[row["id"]]
        if saved["classe"] != label or not math.isclose(
            score, float(saved["tgdm"]), rel_tol=0, abs_tol=1e-14
        ):
            raise ValueError(row["id"])
        matrix[labels.index(saved["classe_ref"])][labels.index(label)] += 1
    if matrix != [[72, 15], [16, 340]]:
        raise ValueError(matrix)

    cuts = {"ndvi": MODEL["ndvi_min"], "nir_g": 0.80, "exg": 0.50}
    edge = {**samples[0], **cuts}
    if classify(edge)[0] is None:
        raise ValueError("Values on the filter boundary must be included")
    for field, cut in cuts.items():
        if classify({**edge, field: math.nextafter(cut, 0)}) != (None, "excluido"):
            raise ValueError(field)
    for score in [0, math.nextafter(0.5, 0), 0.5, math.nextafter(0.5, 1), 1]:
        if decision(score) != labels[int(score > 0.5)]:
            raise ValueError(f"Decision at {score}")
    tn, fp = matrix[0]
    fn, tp = matrix[1]
    macro = tn / (2 * tn + fp + fn) + tp / (2 * tp + fp + fn)
    print(f"443 scores verified. Accuracy {tn+tp}/443 = {(tn+tp)/443:.2%}. Macro F1 {macro:.4f}.")
    print("Vegetation thresholds and decision at 0.50 verified.")


if __name__ == "__main__":
    print("Modelo fixo de conferência. As médias de 100 execuções são calculadas em codigos/medias/reproduzir.py.")
    verify()
