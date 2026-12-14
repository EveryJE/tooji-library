"""Turns a Bible from the BibleNLP eBible corpus (one verse per line, lined up with vref.txt) into a
Tooji Bible pack. Used where the USFM download from eBible.org cannot be reached; the text is the same.

python3 build_corpus.py <vref.txt> <corpus.txt> <CODE> "<Name>" <language> "<licence>" <out.json.gz>
Source: https://github.com/BibleNLP/ebible (metadata/vref.txt and corpus/<id>.txt).
"""
import gzip, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from build_bibles import BOOKS
from build_usfm import USFM


def chapters(verses):
    out = []
    for c in range(1, max(c for c, _ in verses) + 1):
        ch = {v: t for (cc, v), t in verses.items() if cc == c}
        last = max([v for v, t in ch.items() if t] or [0])
        out.append([ch.get(v, "") for v in range(1, last + 1)])
    while out and not out[-1]:
        out.pop()
    return out


def read(vref, corpus):
    refs = open(vref, encoding="utf-8").read().split("\n")
    lines = open(corpus, encoding="utf-8").read().split("\n")
    books = [{} for _ in range(66)]
    for ref, text in zip(refs, lines):
        if not ref:
            continue
        book, cv = ref.split(" ")
        if book not in USFM:
            continue  # deuterocanon
        c, v = map(int, cv.split(":"))
        text = text.strip()
        books[USFM.index(book)][(c, v)] = "" if text == "<range>" else text
    return [chapters(b) for b in books]


if __name__ == "__main__":
    vref, corpus, code, name, lang, licence, out = sys.argv[1:8]
    books = read(vref, corpus)
    missing = [BOOKS[i] for i, b in enumerate(books) if not any(any(ch) for ch in b)]
    if missing:
        sys.exit(f"missing books: {missing}")
    pack = {"format": "tooji-bible/1", "code": code, "name": name, "language": lang, "licence": licence,
            "books": [[BOOKS[i], books[i]] for i in range(66)]}
    with open(out, "wb") as f:
        f.write(gzip.compress(json.dumps(pack, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0))
    print(code, sum(1 for b in books for c in b for v in c if v), "verses", os.path.getsize(out), "bytes")
