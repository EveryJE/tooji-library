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

`hymnals/mhb.json` (MHB, Methodist Hymn-Book, Toronto 1884, 936 hymns; public domain) was read from a scan
of the printed book: two OCR passes and the scan's own text layer vote word by word, every hymn number is
checked against the book's index of first lines, and the decorated first letters were read by eye. Some
reading mistakes remain; corrections go into this file so every church gets them.

## Licences other than public domain

- `twiasa` (Asante Twi Contemporary Bible) and `twiaku` (Akuapem Twi Contemporary Bible): Biblica's Open
  Contemporary Bible texts, © 1996, 2020 Biblica, Inc., under Creative Commons Attribution-ShareAlike 4.0
  (https://creativecommons.org/licenses/by-sa/4.0/), from eBible.org. Converted to Tooji packs with
  `tools/build_usfm.py`; only the verse text is kept. "Biblica" is Biblica's trademark and is not used in
  these packs' names. These packs are shared under the same licence.
