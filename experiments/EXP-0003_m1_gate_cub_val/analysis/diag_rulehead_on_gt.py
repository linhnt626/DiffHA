import sys, torch, torch.nn.functional as F
from pathlib import Path
R = Path('.').resolve(); sys.path.insert(0, str(R / 'src'))
from diffha.data import load_cub
from diffha.rules import SparsemaxRuleHead
sp, _ = load_cub(R, 'bin'); tr, va = sp['train'], sp['val']
d = 'cuda'
enc = lambda s: F.one_hot((s.graded * 6).long(), 7).float().to(d)
X, Xv, y, yv = enc(tr), enc(va), tr.y.to(d), va.y.to(d)
def run(n_rules, tau, lr, epochs=300):
    torch.manual_seed(0)
    h = SparsemaxRuleHead(X.shape[1], 7, 200, n_rules, tau).to(d)
    opt = torch.optim.Adam(h.parameters(), lr)
    for _ in range(epochs):
        for b in torch.randperm(len(y), device=d).split(256):
            opt.zero_grad(); F.cross_entropy(h(X[b])[0], y[b]).backward(); opt.step()
    with torch.no_grad():
        lv, ex = h(Xv)
        print(f'rules={n_rules} tau={tau} lr={lr}: val {(lv.argmax(1)==yv).float().mean().item():.3f} active_per_img {(ex["w"]>0).sum(1).float().mean().item():.1f} distinct_top_rules {len(ex["w"].argmax(1).unique())}', flush=True)
for n, tau, lr in [(400,1.0,4e-4),(400,0.5,1e-3),(400,1.0,1e-2),(400,0.1,1e-2),(400,0.02,1e-2),(1000,0.05,1e-2)]:
    run(n, tau, lr)
