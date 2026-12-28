"""Reproduce the selected TGDM fit from the original segment-level tables."""

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from tgdm import MODEL, FEATURES, classify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    folder = Path(__file__).resolve().parent
    source = folder / "dados" if (folder / "dados").is_dir() else folder.parents[1] / "dados"
    parser.add_argument("--dados", type=Path, default=source)
    args = parser.parse_args()
    for name in ["referencias.csv", "parametros.csv"]:
        if not (args.dados / name).is_file():
            parser.error(f"Missing {name}. Use --dados to specify the study data directory.")
    refs = pd.read_csv(args.dados / "referencias.csv", float_precision="round_trip")
    table = pd.read_csv(args.dados / "parametros.csv")
    params = json.loads(table.query("k == 'ET' and ndvi == 1").params.item())
    params["random_state"] = 42
    if params != MODEL["parameters"]:
        raise ValueError("The Extra Trees configuration differs from the fixed model")

    # The percentile was selected on validation. Only its numerical cutoff is refitted.
    base = refs.query("uso == 'T' and origem == 'pesquisador'")
    cut = base.ndvi.quantile(0.015, interpolation="linear")
    if len(base) != 316 or cut != MODEL["ndvi_min"]:
        raise ValueError("Check the original training sample and NDVI cutoff")
    keep = (refs.ndvi >= cut) & (refs.nir_g >= 0.80) & (refs.exg >= 0.50)
    np.testing.assert_array_equal(keep, refs.passa)
    data = refs[keep]
    train = data[data.uso == "T"]
    external = data.uso == "X"
    if (len(train), len(data), external.sum()) != (365, 1082, 443):
        raise ValueError("Check the original train/test split")
    if set(train.tile) & set(data.loc[external, "tile"]):
        raise ValueError("A training tile also occurs in the external test")
    cols = list(FEATURES)
    model = ExtraTreesClassifier(**params).fit(train[cols].to_numpy(), train.y)
    np.testing.assert_array_equal(model.classes_, [0, 1])
    x = data[cols].to_numpy()
    refitted = model.predict_proba(x)[:, 1]
    frozen = [classify(row)[0] for row in data.to_dict(orient="records")]
    np.testing.assert_allclose(refitted, frozen, rtol=0, atol=1e-14)
    np.testing.assert_array_equal(model.predict(x), np.array(frozen) > 0.50)
    correct = ((refitted[external] > 0.50) == data.loc[external, "y"]).sum()
    if correct != 412:
        raise ValueError("Check the external reference labels")
    print(f"365 training segments. All 1,082 eligible scores reproduced. External accuracy {correct}/443.")


if __name__ == "__main__":
    print("Modelo fixo de conferência. As médias de 100 execuções são calculadas em codigos/medias/reproduzir.py.")
    main()
