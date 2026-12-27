"""Ghi siêu dữ liệu một run: gọi write_run_meta(run_dir, config_path, seed) ở đầu mỗi lần chạy."""
from __future__ import annotations
import hashlib, json, os, platform, socket, subprocess, sys, time
from pathlib import Path


def _git(args, cwd):
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def collect(config_path=None, seed=None, repo_dir=".") -> dict:
    meta = {
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "seed": seed,
        "host": socket.gethostname(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "git_commit": _git(["rev-parse", "HEAD"], repo_dir) or None,
        "git_dirty": bool(_git(["status", "--porcelain"], repo_dir)),
        "config_sha256": sha256_file(config_path) if config_path and os.path.exists(config_path) else None,
        "pbs_jobid": os.environ.get("PBS_JOBID"),
        "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
    }
    try:
        import torch
        meta.update(torch=torch.__version__, cuda=torch.version.cuda,
                    gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
    except Exception:
        pass
    return meta


def write_run_meta(run_dir, config_path=None, seed=None, repo_dir="."):
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    meta = collect(config_path, seed, repo_dir)
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=2))
    return meta
