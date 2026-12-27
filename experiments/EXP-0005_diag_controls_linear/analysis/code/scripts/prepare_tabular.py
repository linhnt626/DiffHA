"""Tải 3 tập bảng cho EXP-0001 vào data/raw (bất biến) và sinh 5-fold stratified splits."""
import json
from pathlib import Path

from sklearn.datasets import fetch_openml, load_breast_cancer
from sklearn.model_selection import StratifiedKFold

ROOT = Path(__file__).resolve().parents[1]
SEED = 42


def main() -> None:
    bcw = load_breast_cancer(as_frame=True)
    sets = {
        "heart_statlog": fetch_openml(data_id=53, as_frame=True).frame,
        "diabetes_pima": fetch_openml(data_id=37, as_frame=True).frame,
        "breast_cancer_wdbc": bcw.frame,
    }
    (ROOT / "data/splits").mkdir(parents=True, exist_ok=True)
    for name, df in sets.items():
        path = ROOT / "data/raw" / f"{name}.csv"
        if not path.exists():
            df.to_csv(path, index=False)
            path.chmod(0o444)
        y = df.iloc[:, -1]
        skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
        folds = [{"train": tr.tolist(), "test": te.tolist()} for tr, te in skf.split(df, y)]
        (ROOT / f"data/splits/{name}_5fold.json").write_text(json.dumps({"seed": SEED, "folds": folds}))
        print(name, df.shape, dict(y.value_counts()))


if __name__ == "__main__":
    main()
