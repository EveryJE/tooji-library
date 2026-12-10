# Tooji library

Bibles and hymnals the Tooji Sanctuary app can download. Everything published here is public domain.

- `catalogue.json` lists every pack; the app reads it from
  `https://raw.githubusercontent.com/EveryJE/tooji-library/main/catalogue.json`.
- `bibles/*.json.gz`: one Bible per file (`tooji-bible/1`): `books` is `[name, [[verse, …] per chapter]]` for the
  66 books in order.
- `hymnals/*.json`: one hymnal per file (`tooji-hymnal/1`): numbered hymns with their verses and chorus.

Licensed texts (NIV, NKJV, ESV, the Bible Society of Ghana's Twi and Fante Bibles, copyrighted hymnals) are never
added here. Churches import their own copies in the app.

## Rebuilding

```
python3 tools/build_bibles.py <scrollmapper bible_databases>/formats/json <TehShrike world-english-bible>/json bibles bibles.json
python3 tools/build_hymnal.py <openhymnal>/Complete hymnals/pdh.json
python3 tools/build_catalogue.py .
```

Sources: scrollmapper/bible_databases (MIT; the texts are public domain), TehShrike/world-english-bible
(World English Bible, public domain), the Open Hymnal Project (scores marked public domain only).
