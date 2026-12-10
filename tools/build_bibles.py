"""Builds the public-domain Bible packs in library/bibles from open sources.

Sources (read-only checkouts passed as arguments):
  scrollmapper/bible_databases formats/json (MIT; the texts themselves are public domain)
  TehShrike/world-english-bible json (the World English Bible is public domain)

Pack: gzip JSON {format, code, name, language, licence, books: [[name, [[verse text, ...] per chapter]]]}
Only the 66 books of the Protestant canon are kept, in canonical order.
"""
import gzip, json, os, re, sys

BOOKS = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
         "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
         "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
         "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi", "Matthew", "Mark",
         "Luke", "John", "Acts", "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians", "Philippians",
         "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus", "Philemon", "Hebrews", "James",
         "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation"]

# code in Tooji, source file, display name, language, note
SCROLLMAPPER = [
    ("KJV", "KJV", "King James Version", "en", "1769 text"),
    ("ASV", "ASV", "American Standard Version", "en", "1901"),
    ("YLT", "YLT", "Young's Literal Translation", "en", "1898"),
    ("DARBY", "Darby", "Darby Bible", "en", "1889"),
    ("WBT", "Webster", "Webster Bible", "en", "1833"),
    ("BBE", "BBE", "Bible in Basic English", "en", "1949/1964"),
    ("BSB", "BSB", "Berean Standard Bible", "en", "dedicated to the public domain in 2023"),
    ("NHEB", "NHEB", "New Heart English Bible", "en", "dedicated to the public domain"),
    ("GNV", "Geneva1599", "Geneva Bible", "en", "1599"),
    ("DRC", "DRC", "Douay-Rheims (Challoner)", "en", "1752; 66 books, Vulgate numbering of the Psalms"),
    ("BBB", "FreBBB", "Bible Bovet Bonnet", "fr", "1900"),
    ("CRAMPON", "FreCrampon", "Bible Augustin Crampon", "fr", "1923; 66 books only"),
    ("RV1909", "SpaRV", "Reina-Valera 1909", "es", "1909"),
    ("ELB1905", "GerElb1905", "Elberfelder 1905", "de", "1905"),
    ("SYNODAL", "RusSynodal", "Russian Synodal", "ru", "1876; 66 books, Septuagint numbering of the Psalms"),
    ("CUV", "ChiUn", "Chinese Union Version (Traditional)", "zh", "1919"),
    ("SVV", "DutSVV", "Statenvertaling", "nl", "1637 text; 66 books only"),
    ("VULGATE", "VulgClementine", "Clementine Vulgate", "la", "1592; 66 books, Vulgate numbering of the Psalms"),
]

def key(name: str) -> str:
    n = name.lower().replace("revelation of john", "revelation")
    n = re.sub(r"^iii ", "3 ", re.sub(r"^ii ", "2 ", re.sub(r"^i ", "1 ", n)))
    return re.sub(r"[^a-z0-9]", "", n)

INDEX = {key(b): i for i, b in enumerate(BOOKS)}

CJK = r"[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]"

def clean(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    # Darby's source runs "God" into the word before it ("AndGod").
    t = re.sub(r"\b([A-Za-z]*[a-z])(God(?:head)?)\b", r"\1 \2", t)
    # The Chinese source spaces out words; Chinese is written without spaces.
    return re.sub(rf"(?<={CJK}) +|  +(?={CJK})| +(?={CJK})", "", t)

def chapters_from(verses):  # {(chapter, verse): text} -> [[text]]
    if not verses:
        return []
    out = []
    for c in range(1, max(c for c, _ in verses) + 1):
        vs = {v: t for (cc, v), t in verses.items() if cc == c}
        out.append([vs.get(v, "") for v in range(1, (max(vs) if vs else 0) + 1)])
    return out

def write(outdir, code, name, language, licence, books):
    assert len(books) == 66 and all(books), f"{code}: missing books"
    pack = {"format": "tooji-bible/1", "code": code, "name": name, "language": language, "licence": licence,
            "books": [[BOOKS[i], books[i]] for i in range(66)]}
    raw = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).encode()
    path = os.path.join(outdir, f"{code.lower()}.json.gz")
    with open(path, "wb") as f:
        f.write(gzip.compress(raw, 9, mtime=0))
    verses = sum(len(ch) for b in books for ch in b)
    return {"code": code, "name": name, "language": language, "licence": licence, "file": f"bibles/{code.lower()}.json.gz",
            "bytes": os.path.getsize(path), "verses": verses}

def main(scroll_dir, web_dir, outdir):
    os.makedirs(outdir, exist_ok=True)
    entries = []
    for code, src, name, lang, note in SCROLLMAPPER:
        d = json.load(open(os.path.join(scroll_dir, f"{src}.json"), encoding="utf-8"))
        books = [None] * 66
        for b in d["books"]:
            i = INDEX.get(key(b["name"]))
            if i is None:
                continue
            books[i] = chapters_from({(c["chapter"], v["verse"]): clean(v["text"]) for c in b["chapters"] for v in c["verses"]})
        entries.append(write(outdir, code, name, lang, f"Public domain ({note})", books))
    # World English Bible: flat paragraph/line pieces per verse.
    books = [None] * 66
    for i, b in enumerate(BOOKS):
        f = os.path.join(web_dir, key(b) + ".json")
        verses = {}
        for x in json.load(open(f, encoding="utf-8")):
            if x["type"] in ("paragraph text", "line text") and "verseNumber" in x:
                k = (x["chapterNumber"], x["verseNumber"])
                verses[k] = clean(verses.get(k, "") + " " + x["value"])
        books[i] = chapters_from(verses)
    entries.append(write(outdir, "WEB", "World English Bible", "en", "Public domain", books))
    return entries

if __name__ == "__main__":
    entries = main(sys.argv[1], sys.argv[2], sys.argv[3])
    json.dump(entries, open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
    for e in entries:
        print(e["code"], e["verses"], e["bytes"])
