"""Download the ten Branch-2 benchmark sets (ADR-0009) to data/raw, record sha256 in DATA_MANIFEST.yaml."""
from __future__ import annotations

import hashlib
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
SETS = {"MagicTelescope": 1120, "spambase": 44, "wdbc": 1510, "diabetes": 37, "page-blocks": 30,
        "waveform-5000": 60, "satimage": 182, "segment": 36, "wall-robot-navigation": 1497, "pendigits": 32}


def main() -> None:
    import openml
    man_p = ROOT / "data" / "DATA_MANIFEST.yaml"
    man = yaml.safe_load(man_p.read_text())
    have = {d["id"] for d in man["datasets"]}
    (ROOT / "data" / "raw").mkdir(parents=True, exist_ok=True)
    for name, did in SETS.items():
        key = f"b2_{name.replace('-', '_').lower()}"
        path = ROOT / "data" / "raw" / f"{key}.csv"
        d = openml.datasets.get_dataset(did, download_data=True)
        X, y, _, _ = d.get_data(target=d.default_target_attribute, dataset_format="dataframe")
        Xn = X.select_dtypes("number")
        assert Xn.shape[1] == X.shape[1] and not Xn.isna().any().any(), name
        df = Xn.copy()
        df["target"] = np.unique(y.astype(str), return_inverse=True)[1]
        df.to_csv(path, index=False)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        print(name, did, df.shape, sha[:12], flush=True)
        if key not in have:
            man["datasets"].append({
                "id": key, "description": f"OpenML {name} (ID {did}), Nhánh 2", "source_url": f"https://www.openml.org/d/{did}",
                "license": f"OpenML: {getattr(d, 'licence', '') or 'Public'}; giấy phép gốc cần xác minh trước khi công bố",
                "version": "v1", "retrieved": date.today().isoformat(), "path": f"data/raw/{key}.csv", "sha256": sha,
                "n_samples": int(len(df)), "splits": {"5fold_x3seed": "tạo lúc chạy: StratifiedKFold(5, shuffle, random_state=seed), seed 0-2"},
                "notes": "Mỗi mẫu là một đối tượng độc lập; cột target là nhãn lớp mã hoá theo thứ tự chữ cái."})
    man_p.write_text(yaml.safe_dump(man, sort_keys=False, allow_unicode=True))


if __name__ == "__main__":
    sys.exit(main())
