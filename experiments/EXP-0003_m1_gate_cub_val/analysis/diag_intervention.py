import sys, numpy as np
from pathlib import Path
R = Path('.').resolve(); sys.path.insert(0, str(R / 'src'))
from diffha.data import load_cub
for d in ['diffha_bin','soft_bin','random_bin','hard_grad']:
    z = np.load(R/f'experiments/EXP-0003_m1_gate_cub_val/runs/{d}/seed0_val.npz')
    for k in ['curve_rand_binary','curve_ucp_binary']:
        c = z[k].mean(0); print(d, k, 'start', c[0].round(3), 'quarter/half/3q', c[[7,14,21]].round(3), 'end', c[-1].round(3))
from sklearn.linear_model import LogisticRegression as L
for reg in ['bin','grad']:
    sp, g = load_cub(R, reg); tr, va = sp['train'], sp['val']
    print(reg, 'all-zero concept acc on val', round(1 - va.binary[va.visible].mean().item(), 3))
    for name in ['binary','graded']:
        clf = L(max_iter=200).fit(getattr(tr, name).numpy(), tr.y.numpy())
        print('  class from GT', name, 'train', round(clf.score(getattr(tr, name).numpy(), tr.y.numpy()), 3),
              'val', round(clf.score(getattr(va, name).numpy(), va.y.numpy()), 3))
