#!/usr/bin/env python3
"""Tải toàn văn bản mở của các mục role=must vào data/external/papers/ (PDF + txt). Ghi literature/corpus/fulltext.tsv."""
import json, subprocess, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "external" / "papers"

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "corpus-builder"}), timeout=40) as r:
        return r.read()

def candidates(x):
    if x["arxiv"]:
        yield f"https://arxiv.org/pdf/{x['arxiv']}"
        return
    try:
        w = json.loads(get("https://api.openalex.org/works/doi:" + urllib.parse.quote(x["doi"], safe="/")))
        for loc in [w.get("best_oa_location")] + w.get("locations", []):
            if loc and loc.get("is_oa") and loc.get("pdf_url"):
                yield loc["pdf_url"]
    except Exception:
        return

OUT.mkdir(parents=True, exist_ok=True)
rows = []
for x in map(json.loads, (ROOT / "literature/corpus/candidates.jsonl").open()):
    if x["role"] != "must":
        continue
    pdf, txt = OUT / f"{x['key']}.pdf", OUT / f"{x['key']}.txt"
    status, url = "no_open_pdf", ""
    for url in [""] if txt.exists() else candidates(x):
        try:
            if not txt.exists():
                b = get(url)
                if not b.startswith(b"%PDF"):
                    continue
                pdf.write_bytes(b)
                subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=True, timeout=60)
                time.sleep(1)
            if txt.stat().st_size > 3000:
                status = "ok"
                break
        except Exception as e:
            status = f"error:{type(e).__name__}"
    rows.append((x["key"], status, str(txt.stat().st_size if txt.exists() else 0), x["doi"] or x["arxiv"], url))
(ROOT / "literature/corpus/fulltext.tsv").write_text("key\tstatus\tchars\tid\turl\n" + "".join("\t".join(r) + "\n" for r in rows))
print("must:", len(rows), "ok:", sum(r[1] == "ok" for r in rows), "kchars:", sum(int(r[2]) for r in rows if r[1] == "ok") // 1000)
print("\n".join(f"{r[0]} {r[1]} {r[2]} {r[3]}" for r in rows))
