"""EXP-0002: CUB concept labels and split -> data/processed/cub_concepts.npz.

Concept filtering follows the rule of Koh et al. 2020 (stage 9 design, section 2): per class majority
vote of the binary image labels over the train subset (absent & 'not visible' ignored, ties -> present),
keep attributes present in at least 10 classes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
TRAIN, VAL, TEST = 0, 1, 2
# (present, certainty_id) -> level. certainty: 1 not visible, 2 guessing, 3 probably, 4 definitely.
LEVEL = {(0, 4): 0.0, (0, 3): 0.25, (0, 2): 0.5, (1, 2): 0.5, (1, 3): 0.75, (1, 4): 1.0}


def read_table(path: Path, n_cols: int) -> list[list[str]]:
    return [line.split()[:n_cols] for line in path.read_text().splitlines() if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cub", type=Path, default=ROOT / "data/interim/CUB_200_2011")
    args = ap.parse_args()
    cub: Path = args.cub

    paths = [p for _, p in read_table(cub / "images.txt", 2)]
    n = len(paths)
    y = np.array([int(c) - 1 for _, c in read_table(cub / "image_class_labels.txt", 2)])
    official_train = np.array([int(t) for _, t in read_table(cub / "train_test_split.txt", 2)]) == 1
    names = [a for _, a in read_table(cub.parent / "attributes.txt", 2)]
    n_attr = len(names)

    present = np.zeros((n, n_attr), dtype=np.uint8)
    certainty = np.zeros((n, n_attr), dtype=np.uint8)
    for img, attr, p, c in read_table(cub / "attributes/image_attribute_labels.txt", 4):
        present[int(img) - 1, int(attr) - 1] = int(p)
        certainty[int(img) - 1, int(attr) - 1] = int(c)
    assert (certainty > 0).all(), "missing attribute rows"

    split = np.full(n, TEST, dtype=np.int8)
    train_ids = np.flatnonzero(official_train)
    tr, va = train_test_split(train_ids, test_size=0.2, stratify=y[train_ids], random_state=SEED)
    split[tr], split[va] = TRAIN, VAL

    pos = np.zeros((200, n_attr))
    neg = np.zeros((200, n_attr))
    for i in tr:
        pos[y[i]] += present[i] == 1
        neg[y[i]] += (present[i] == 0) & (certainty[i] != 1)
    class_attr = (pos >= neg) & (pos + neg > 0)
    keep = np.flatnonzero(class_attr.sum(0) >= 10)

    present, certainty = present[:, keep], certainty[:, keep]
    visible = certainty != 1
    levels = np.full(present.shape, 0.5, dtype=np.float32)
    for (p, c), value in LEVEL.items():
        levels[(present == p) & (certainty == c)] = value
    group_names = [names[a].split("::")[0] for a in keep]
    uniq = list(dict.fromkeys(group_names))
    groups = np.array([uniq.index(g) for g in group_names])

    (ROOT / "data/processed").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        ROOT / "data/processed/cub_concepts.npz",
        y=y, split=split, c_bin=class_attr[y][:, keep].astype(np.float32), c_levels=levels,
        visible=visible, present=present, groups=groups, attribute_ids=keep + 1, paths=np.array(paths),
    )
    (ROOT / "data/splits/cub_split.json").write_text(
        json.dumps({"seed": SEED, "train": sorted(tr.tolist()), "val": sorted(va.tolist()),
                    "test": np.flatnonzero(split == TEST).tolist()})
    )
    stats = {
        "n_images": n, "n_train": len(tr), "n_val": len(va), "n_test": int((split == TEST).sum()),
        "n_concepts": len(keep), "n_groups": len(uniq),
        "level_share_train": {str(v): float((levels[tr][visible[tr]] == v).mean()) for v in (0, .25, .5, .75, 1)},
        "not_visible_share_train": float((~visible[tr]).mean()),
    }
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
