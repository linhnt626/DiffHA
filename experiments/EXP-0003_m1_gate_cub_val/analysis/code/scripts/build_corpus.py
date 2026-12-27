#!/usr/bin/env python3
"""Sinh literature/corpus/candidates.jsonl và literature/refs.bib từ seed.psv.
Metadata lấy từ Crossref (DOI) và arXiv API; mục không tải được hoặc tiêu đề không khớp bị loại (unresolved.txt)."""
import csv, html, json, re, time, urllib.parse, urllib.request, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "literature" / "corpus"
A = "{http://www.w3.org/2005/Atom}"

def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "corpus-builder"}), timeout=40) as r:
                return r.read()
        except Exception as e:
            err = e
            time.sleep(4 * (i + 1))
    raise err

def clean(s):
    return " ".join(re.sub(r"<[^>]+>", "", html.unescape(s or "")).split())

def crossref(doi):
    m = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")))["message"]
    title = clean(" ".join(m.get("title", [])[:1] + m.get("subtitle", [])[:1]))
    return dict(title=title, authors=[f"{a.get('family', a.get('name', ''))}, {a.get('given', '')}".strip(", ") for a in m.get("author", [])],
                year=(m.get("issued", {}).get("date-parts") or [[None]])[0][0], venue=clean((m.get("container-title") or [""])[0]),
                doi=m["DOI"], arxiv=None, volume=m.get("volume"), pages=m.get("page"), type=m.get("type"), source="crossref")

def arxiv(ids):
    root = ET.fromstring(get("https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(ids)))
    out = {}
    for e in root.findall(A + "entry"):
        k = re.sub(r"v\d+$", "", e.findtext(A + "id").split("/abs/")[-1])
        out[k] = dict(title=clean(e.findtext(A + "title")), authors=[a.findtext(A + "name") for a in e.findall(A + "author")],
                      year=int(e.findtext(A + "published")[:4]), venue="arXiv preprint", doi=None, arxiv=k, volume=None,
                      pages=None, type="preprint", source="arxiv")
    return out

def ascii_(s):
    return re.sub(r"[^A-Za-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode())

def bibtex(key, r):
    kind = {"journal-article": "article", "proceedings-article": "inproceedings", "book-chapter": "incollection"}.get(r["type"], "misc")
    f = {"title": "{" + r["title"].replace("&", r"\&") + "}", "author": " and ".join(r["authors"]), "year": r["year"]}
    venue = r["venue"].replace("&", r"\&")
    if kind == "article": f["journal"] = venue
    elif kind in ("inproceedings", "incollection"): f["booktitle"] = venue
    if r["arxiv"]: f.update(eprint=r["arxiv"], archivePrefix="arXiv")
    f.update(volume=r["volume"], pages=(r["pages"] or "").replace("-", "--") or None, doi=r["doi"])
    return f"@{kind}{{{key},\n" + "".join(f"  {k} = {{{v}}},\n" for k, v in f.items() if v) + "}\n"

def main():
    seed = list(csv.DictReader((C / "seed.psv").open(), delimiter="|", quoting=csv.QUOTE_NONE))
    ax = arxiv([s["id"] for s in seed if not s["id"].startswith("10.")])
    recs, bad, bib, keys = [], [], [], set()
    for s in seed:
        try:
            r = crossref(s["id"]) if s["id"].startswith("10.") else ax[s["id"]]
        except Exception as e:
            bad.append(f"{s['id']}\tkhông tải được: {type(e).__name__} {e}"); continue
        kw = (s["title_keyword"] or "").lower()
        if kw and kw not in r["title"].lower():
            bad.append(f"{s['id']}\ttiêu đề không khớp '{kw}': {r['title']}"); continue
        if not r["authors"] or not r["year"]:
            bad.append(f"{s['id']}\tthiếu tác giả/năm: {r['title']}"); continue
        first = r["authors"][0].split(",")[0] if r["source"] == "crossref" else r["authors"][0].split()[-1]
        base = key = f"{ascii_(first)}{r['year']}"
        n = 0
        while key in keys:
            n += 1; key = base + "abcdefgh"[n - 1]
        keys.add(key)
        recs.append(dict(key=key, branches=[int(b) for b in s["branch"]], role=s["role"], **r))
        bib.append(bibtex(key, r))
    (C / "candidates.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    (ROOT / "literature" / "refs.bib").write_text("\n".join(bib))
    (C / "unresolved.txt").write_text("\n".join(bad) + ("\n" if bad else ""))
    print(f"seed={len(seed)} ok={len(recs)} unresolved={len(bad)}")
    print("\n".join(bad))
    for r in recs:
        print(r["key"], r["year"], r["role"][0], "".join(map(str, r["branches"])), r["title"][:90])

if __name__ == "__main__":
    main()
