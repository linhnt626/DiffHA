"""Prepare the two public subject-grouped sets for Branch 3 (ADR-0011): UCI HAR (CC BY 4.0) and Mice Protein (CC BY 4.0)."""
from __future__ import annotations

import hashlib
import io
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]


def har() -> pd.DataFrame:
    outer = zipfile.ZipFile(ROOT / "data/external/uci_har_240.zip")
    z = zipfile.ZipFile(io.BytesIO(outer.read("UCI HAR Dataset.zip")))
    parts = []
    for s in ("train", "test"):
        rd = lambda n: np.loadtxt(io.BytesIO(z.read(f"UCI HAR Dataset/{s}/{n}_{s}.txt")))
        df = pd.DataFrame(rd("X"), columns=[f"f{i}" for i in range(561)])
        df["target"] = rd("y").astype(int) - 1
        df["subject"] = rd("subject").astype(int)
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def mice() -> pd.DataFrame:
    import openml
    d = openml.datasets.get_dataset(46617, download_data=True)
    full = d.get_data(dataset_format="dataframe")[0]
    df = full[[c for c in full.columns if c.endswith("_N")]].copy()
    df["target"] = np.unique(full["class"].astype(str), return_inverse=True)[1]
    df["subject"] = np.unique(full["MouseID"].str.split("_").str[0], return_inverse=True)[1]
    return df


def main() -> None:
    man_p = ROOT / "data/DATA_MANIFEST.yaml"
    man = yaml.safe_load(man_p.read_text())
    have = {d["id"] for d in man["datasets"]}
    for key, fn, src, desc in (
        ("b3_uci_har", har, "https://archive.ics.uci.edu/dataset/240", "UCI HAR, 30 chủ thể, 6 hoạt động"),
        ("b3_mice_protein", mice, "https://www.openml.org/d/46617", "Mice Protein Expression, 73 chuột, 8 lớp")):
        df = fn()
        path = ROOT / f"data/raw/{key}.csv"
        df.to_csv(path, index=False)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        print(key, df.shape, df.subject.nunique(), "subjects", int(df.isna().sum().sum()), "NaN", sha[:12])
        if key not in have:
            man["datasets"].append({"id": key, "description": desc + " (Nhánh 3)", "source_url": src, "license": "CC BY 4.0",
                "version": "v1", "retrieved": date.today().isoformat(), "path": f"data/raw/{key}.csv", "sha256": sha,
                "n_samples": int(len(df)), "splits": {"subject_disjoint": "tạo lúc chạy: train/cal/test theo chủ thể, ≥ 20 lần chia"},
                "notes": "Cột subject = đơn vị hoán vị của HCP; target mã hoá theo thứ tự chữ cái/số."})
    man_p.write_text(yaml.safe_dump(man, sort_keys=False, allow_unicode=True))


if __name__ == "__main__":
    main()
