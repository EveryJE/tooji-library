# Tooji library

Bibles and hymnals the Tooji Sanctuary app can download. Everything published here is public domain, under an
open licence, or shared by its writers with written permission (see the last two sections).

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
python3 tools/build_catalogue.py .
```

Sources: scrollmapper/bible_databases (MIT; the texts are public domain), TehShrike/world-english-bible
(World English Bible, public domain).

Public Domain Hymns (PDH, from the Open Hymnal Project) was offered until December 2026. It mostly repeated
hymns already in COC and the Methodist book, so it was taken out; churches that installed it keep it.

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
- `ewe` (Ewe Contemporary Scriptures): Biblica's Open Ewe Contemporary Scriptures, © 1988, 2006, 2020
  Biblica, Inc., under Creative Commons Attribution-ShareAlike 4.0
  (https://creativecommons.org/licenses/by-sa/4.0/), from eBible.org through the BibleNLP eBible corpus
  (https://github.com/BibleNLP/ebible, one verse per line), converted with `tools/build_corpus.py`; only the
  verse text is kept, the deuterocanon is left out, and "Biblica" is not used in the pack's name. Shared
  under the same licence.

## Languages of Ghana not here yet

Fante, Ga, Dangme, Dagbani and Nzema Bibles are published by the Bible Society of Ghana and are not under
an open licence, so they are not shared here; churches import their own copies in the app. They can be
added only with the Bible Society's written permission. Checked in December 2026: eBible.org and the
BibleNLP corpus hold open texts for Asante Twi, Akuapem Twi and Ewe only; Biblica's open Nzema text is
the Gospels and Psalms alone. Wycliffe's New Testaments in northern languages (Konkomba, Chumburung and
others) are shared for non-commercial use without changes, or not at all, and are not added.

## Songs shared with the writers' permission

Gospel songs and choruses written in our time belong to their writers, even when everyone sings them and
the words are online. A song goes into a pack here only when its writer (or whoever holds its rights) has
said yes in writing to Tooji sharing its words with churches.

- Keep the signed permission privately with Ciblin, never in this repository (it has names and contacts).
  The pack records only that permission is on file.
- Each hymn in such a pack carries `author` (the writer's name as they want it shown) and `permission`
  (for example `"Shared with permission of the writer, 2026"`). The app shows the author with the song.
- The pack's `licence` says `"Shared with the writers' permission"`. A writer who withdraws permission is
  taken out in the next update.
- Songs called "traditional" still need a source that shows they are free to share: many are published
  with a named arranger or under a church licence.

