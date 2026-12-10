"""Turns a USFM Bible (e.g. from eBible.org) into a Tooji Bible pack.

python3 build_usfm.py <usfm folder> <CODE> "<Name>" <language> "<licence>" <out.json.gz>
Footnotes, cross references and word-level markup are dropped; only verse text is kept.
"""
import gzip, json, os, re, sys

USFM = "GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split()
sys.path.insert(0, os.path.dirname(__file__))
from build_bibles import BOOKS, chapters_from

def clean(t):
    t = re.sub(r"\\f\s.*?\\f\*", "", t, flags=re.S)
    t = re.sub(r"\\x\s.*?\\x\*", "", t, flags=re.S)
    t = re.sub(r"\\w\s+([^|\\]*)(\|[^\\]*)?\\w\*", r"\1", t)
    t = re.sub(r"\\\+?[a-z]+[0-9]*\*?", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def read(folder):
    books = [None] * 66
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".usfm"):
            continue
        raw = open(os.path.join(folder, f), encoding="utf-8-sig").read()
        m = re.match(r"\\id\s+(\w+)", raw)
        if not m or m.group(1) not in USFM:
            continue
        b = USFM.index(m.group(1))
        verses, chapter, current, text = {}, 0, None, []
        def flush():
            if current:
                t = clean(" ".join(text))
                if t:
                    verses[current] = t
        for line in raw.splitlines():
            for part in re.split(r"(?=\\c\s)|(?=\\v\s)", line):
                mc = re.match(r"\\c\s+(\d+)", part)
                mv = re.match(r"\\v\s+(\d+)[-\d]*\s*(.*)", part)
                if mc:
                    flush(); current, text = None, []
                    chapter = int(mc.group(1))
                elif mv:
                    flush()
                    current, text = (chapter, int(mv.group(1))), [mv.group(2)]
                elif current and not re.match(r"\\(s\d?|ms|mr|r|d|sp|h|toc|mt|id|ide|rem|cl)\b", part.strip()):
                    text.append(part)
        flush()
        books[b] = chapters_from(verses)
    return books

if __name__ == "__main__":
    folder, code, name, lang, licence, out = sys.argv[1:7]
    books = read(folder)
    missing = [BOOKS[i] for i, b in enumerate(books) if not b]
    if missing:
        sys.exit(f"missing books: {missing}")
    pack = {"format": "tooji-bible/1", "code": code, "name": name, "language": lang, "licence": licence, "books": [[BOOKS[i], books[i]] for i in range(66)]}
    with open(out, "wb") as f:
        f.write(gzip.compress(json.dumps(pack, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0))
    print(code, sum(len(c) for b in books for c in b), "verses", os.path.getsize(out), "bytes")
