"""Builds the public-domain English hymnal pack from the Open Hymnal Project's ABC scores.

Only scores marked "copyright: public domain" are used; anything with reserved rights is skipped.
Words come from the w: lines under the melody (one line per stanza) and the W: stanzas after the tune.

Pack: JSON {format, code, name, language, licence, hymns: [{number, title, author, sections: [{label, lyrics}]}]}
"""
import json, os, re, sys

# Words that are capitalised mid-line, so they never start a new display line.
KEEP = set("""I O God Lord Jesus Christ Spirit Ghost Holy Father Son Savior Saviour Thee Thou Thy Thine He His Him Lamb King
Word Zion Israel Bethlehem Jordan Calvary Emmanuel Immanuel Jehovah Heaven Heav'n Redeemer Shepherd Prince Mary Lord's God's
Christ's Jesus' Trinity Name Cross Gospel Church Alleluia Hallelujah Amen Hosanna Israel's Jerusalem Galilee Judah David
Gabriel Sabbath Easter Christmas Satan Egypt Adam""".split())

def tokens_to_text(lines):
    text = ""
    for line in lines:
        line = re.sub(r"^\s*\d+\.\s*~?", "", line)
        for tok in line.replace("|", " ").split():
            if tok in ("*", "_", "-"):
                continue
            tok = tok.replace("~", " ").replace("_", "").replace("\\-", "-")
            if text.endswith("-"):
                text = text[:-1] + tok
            else:
                text += (" " if text else "") + tok
    return re.sub(r"\s+", " ", text.replace("- ", "")).strip().rstrip("-")

def poetic_lines(text):
    words = text.split()
    out, cur = [], []
    for w in words:
        bare = re.sub(r"^[\"'(“‘]+", "", w)
        after_stop = bool(cur) and cur[-1][-1:] in "!?;"
        starts = bare[:1].isupper() and (after_stop or re.sub(r"[^\w']", "", bare) not in KEEP)
        if cur and starts and len(cur) >= 3:
            out.append(" ".join(cur))
            cur = []
        cur.append(w)
    if cur:
        out.append(" ".join(cur))
    return "\n".join(out)

def parse(path):
    data = open(path, "rb").read()
    try:
        raw = data.decode("utf-8")
    except UnicodeDecodeError:
        raw = data.decode("cp1252", errors="replace")
    if "copyright: public domain" not in raw.lower() or "rights reserved" in raw.lower():
        return None
    title = re.search(r"^T:\s*(.+)$", raw, re.M)
    words = re.search(r"^C:\s*Words:\s*(.+)$", raw, re.M)
    blocks, block = [], []
    for line in raw.splitlines():
        if line.startswith("w:"):
            block.append(line[2:])
        elif block:
            blocks.append(block)
            block = []
    if block:
        blocks.append(block)
    most = max((len(b) for b in blocks), default=0)
    stanzas, refrain = {}, []
    for b in blocks:
        # Music lines with one line of words under several-stanza music are the refrain.
        if len(b) == 1 and most > 1:
            refrain.append(b[0])
        else:
            for i, l in enumerate(b):
                stanzas.setdefault(i, []).append(l)
    sections = []
    for i in sorted(stanzas):
        text = tokens_to_text(stanzas[i])
        if text:
            sections.append(text)
    chorus = poetic_lines(tokens_to_text(refrain)) if refrain else None
    # W: stanzas after the tune, separated by blank W: lines.
    extra = re.findall(r"^W:(.*)$", raw, re.M)
    para = []
    for l in extra + [""]:
        l = l.strip()
        if l:
            para.append(re.sub(r"^\d+\.\s*", "", l))
        elif para:
            sections.append("\n".join(para))
            para = []
    if not sections:
        return None
    if chorus:
        sections.insert(1, "Chorus: " + chorus)
    out = []
    n = 0
    for s in sections:
        lyrics = s if "\n" in s else poetic_lines(s)
        if re.match(r"^(refrain|chorus)\b", lyrics, re.I):
            out.append({"label": "Chorus", "lyrics": re.sub(r"^(refrain|chorus)[:.]?\s*", "", s, flags=re.I)})
        else:
            n += 1
            out.append({"label": f"Verse {n}", "lyrics": lyrics})
    author = re.split(r"\.\s+(?:Music|Setting|Translat)", words.group(1))[0].strip().rstrip(".") if words else None
    return {"title": title.group(1).strip() if title else os.path.basename(path), "author": author, "sections": out}

def main(src, out):
    hymns = []
    for folder in sorted(os.listdir(src)):
        files = sorted(f for f in os.listdir(os.path.join(src, folder)) if f.endswith(".abc"))
        for f in files:
            h = parse(os.path.join(src, folder, f))
            if h:
                hymns.append(h)
                break
    hymns.sort(key=lambda h: h["title"].lower())
    for i, h in enumerate(hymns, 1):
        h["number"] = i
    pack = {"format": "tooji-hymnal/1", "code": "PDH", "name": "Public Domain Hymns", "language": "en",
            "licence": "Public domain (texts from the Open Hymnal Project)",
            "hymns": [{"number": h["number"], "title": h["title"], "author": h["author"], "sections": h["sections"]} for h in hymns]}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(pack, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(hymns), "hymns")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
