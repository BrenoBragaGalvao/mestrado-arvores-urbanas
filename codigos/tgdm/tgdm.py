"""TGDM (Tree–Grass Discrimination Method). Apply a fixed model to segment features."""

import argparse
import csv
import json
import math
import struct
from pathlib import Path

MODEL = json.loads(Path(__file__).with_name("extra_trees.json").read_text(encoding="utf8"))
FEATURES = ("brilho", "bordas", "ndvi")
COLUMNS = (*FEATURES, "nir_g", "exg")
if tuple(MODEL["features"]) != FEATURES or MODEL["classes"] != ["graminea", "arvore"]:
    raise ValueError("Unexpected feature or class ordering in extra_trees.json")


def _float32(x):
    # The reference Extra Trees implementation converts feature values to float32.
    return struct.unpack("f", struct.pack("f", x))[0]


def _bounded(x, lo=0, hi=1):
    x = float(x)
    if not math.isfinite(x) or not lo <= x <= hi:
        raise ValueError(f"{x} outside [{lo}, {hi}]")
    return x


def tgdm(brilho, bordas, ndvi, nir_g, exg):
    """Return the native Extra Trees score for tree, or None if filtered out."""
    b = _bounded(brilho)
    c = _bounded(bordas)
    n = _bounded(ndvi, -1, 1)
    g = _bounded(nir_g)
    e = _bounded(exg)
    if n < MODEL["ndvi_min"] or g < 0.8 or e < 0.5:
        return None
    x = tuple(map(_float32, (b, c, n)))
    total = 0.0
    for tree in MODEL["trees"]:
        node = tree[0]
        # A split stores [feature, threshold, left, right]. A leaf stores [score].
        while len(node) == 4:
            variable, cut, left, right = node
            node = tree[left if x[variable] <= cut else right]
        total += node[0]
    return total / len(MODEL["trees"])


def decision(score):
    """The two-class model breaks a tie in favor of class 0 (grass)."""
    if score is None:
        return "excluido"
    return "arvore" if _bounded(score) > 0.5 else "graminea"


def classify(record):
    score = tgdm(*(record[key] for key in COLUMNS))
    return score, decision(score)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    needed = {"id", *COLUMNS}
    output = {}
    with args.entrada.open(encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp)
        missing = needed - set(reader.fieldnames or [])
        if missing:
            parser.error("Missing columns: " + ", ".join(sorted(missing)))
        for row in reader:
            key = (row["id"] or "").strip()
            if not key or key in output:
                parser.error(f"CSV line {reader.line_num}: empty or duplicate id {key!r}")
            try:
                output[key] = classify(row)
            except (ValueError, TypeError) as error:
                parser.error(f"CSV line {reader.line_num}: {error}")
    if args.saida.exists():
        parser.error(f"Output already exists: {args.saida}")
    with args.saida.open("x", encoding="utf8", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(["id", "tgdm", "classe"])
        writer.writerows((key, *result) for key, result in output.items())


if __name__ == "__main__":
    main()
