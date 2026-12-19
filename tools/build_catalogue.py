"""Writes catalogue.json: what the Tooji apps can download from this library.

Packs whose licence is not public domain are listed only when --all is passed.
"""
import gzip, json, os, sys, datetime

def main(root, include_all):
    entries = {"bibles": [], "hymnals": []}
    for f in sorted(os.listdir(os.path.join(root, "bibles"))):
        d = json.loads(gzip.decompress(open(os.path.join(root, "bibles", f), "rb").read()))
        entries["bibles"].append({"code": d["code"], "name": d["name"], "language": d["language"], "licence": d["licence"],
                                  "file": f"bibles/{f}", "bytes": os.path.getsize(os.path.join(root, "bibles", f))})
    for f in sorted(os.listdir(os.path.join(root, "hymnals"))):
        d = json.load(open(os.path.join(root, "hymnals", f), encoding="utf-8"))
        shareable = d["licence"].lower().startswith("public domain") or d.get("share")
        if not shareable and not include_all:
            continue
        entries["hymnals"].append({"code": d["code"], "name": d["name"], "language": d["language"], "licence": d["licence"],
                                   "file": f"hymnals/{f}", "bytes": os.path.getsize(os.path.join(root, "hymnals", f)),
                                   "hymns": len(d["hymns"])})
    entries["bibles"].sort(key=lambda e: (e["language"] != "en", e["language"], e["name"]))
    cat = {"format": "tooji-library/1", "updated": datetime.date.today().isoformat(), **entries}
    json.dump(cat, open(os.path.join(root, "catalogue.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(entries["bibles"]), "bibles,", len(entries["hymnals"]), "hymnals")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".", "--all" in sys.argv)
