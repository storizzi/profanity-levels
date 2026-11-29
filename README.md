# profanity-levels

**Warning: this repository is a list of offensive words, slurs included.** It exists so that
software can find them, for filtering, parental controls and content review.

One combined list of profanity in 28 languages, where every English word has a **level** —
*mild*, *strong* or *severe* — and **categories** (sexual, slur, insult …), built from three
open lists and kept in one place so it can be maintained again:

| Source | What it gives | Licence |
|---|---|---|
| [Surge AI's profanity list](https://github.com/mod-tc/profanity) | 1,598 English terms, each rated by five people, with categories | MIT |
| [dsojevic/profanity-list](https://github.com/dsojevic/profanity-list) | 434 English entries with spelling variants, tags and substring exceptions | MIT |
| [LDNOOBW](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words) | words in 28 languages, unrated | CC BY 4.0 |

Surge AI's original repository (`surge-ai/profanity`) is no longer public; the copy above keeps
its full history. None of the three has changed since 2021–2024. Each is kept here unchanged,
at the commit named in [`sources/SOURCES.json`](sources/SOURCES.json).

## The list

[`dist/profanity_levels.csv`](dist/profanity_levels.csv), one row per word per language:

| Column | Meaning |
|---|---|
| `lang` | The language (`en`, `fr`, `fr-CA`, `zh` …) |
| `term` | The word or phrase, case-folded, spaces collapsed |
| `canonical` | The word it is a form of (`fucking` → `fuck`, `sh1t` → `shit`) |
| `level` | `mild`, `strong`, `severe`, or empty when no source rates it |
| `rating` | `rated` (a person rated it), `default` (only dsojevic's starting value), `none` |
| `categories` | `;`-separated: `sexual`, `orientation`, `slur`, `insult`, `bodily`, `disability`, `animal`, `religious`, `appearance`, `political`, `shock`, `general` |
| `sources` | What each source said: `surge-ai:strong;dsojevic:strong*;ldnoobw` (`*` = a default, not a rating) |

Also in `dist/`:

- `exceptions.csv` — words the sources list that are far more often a name or an ordinary word
  (*peter*, *crow*, *buttermilk*), left out of the list, with the reason. Add them back if you want them.
- `substring_exceptions.csv` — dsojevic's patterns for substring matchers (`*n` and `co*` for *arse*,
  so *arsen* and *coarse* aren't flagged). A whole-word matcher doesn't need them.
- `stats.json` — counts by language and level, each source's commit and the files' SHA-256, so
  a project can record exactly which list it used.

## How levels are merged

1. An entry in [`data/overrides.csv`](data/overrides.csv) wins.
2. Otherwise the **strongest rated** level: Surge AI's, and dsojevic's when it isn't 3.
3. Otherwise the strongest **default**: dsojevic gave most entries 3 (*Strong*) as a starting
   point before rating them, so a 3 is used only when nothing better is known.
4. Otherwise no level, and `rating` is `none` — the program using the list decides (FunHoard
   counts these as mild).

dsojevic's 1–4 map to mild, mild, strong, severe. Categories are the union of every source's.

## Using it

Match **whole words**, not substrings, or *Scunthorpe* and *classic* will match. Read the
text's own language's rows: an English word can be an ordinary word in French (*dix*).

It is used by [FunHoard](https://funhoard.com)'s language scanner.

## Changing it

- A word's level or categories: a row in `data/overrides.csv` (`lang,term,level,categories,note`).
- A word to leave out: a line in `data/exceptions/<lang>.txt`, with the reason after `#`.
- A new source, or a newer commit of one: put its files under `sources/<name>/`, name the commit in
  `sources/SOURCES.json`, and read it in `build.py`.

New words: [docs/SOURCES-TO-WATCH.md](docs/SOURCES-TO-WATCH.md) lists the vetted sources to
watch in each language, and [docs/CHECKING.md](docs/CHECKING.md) is the monthly check (it proposes, a
person decides; crowd-written and joke sites never count).

Then run:

```sh
python3 build.py                          # rewrite dist/
python3 -m unittest discover -s tests     # the build's rules, and dist/ up to date
```

No dependencies beyond Python 3.10+. Pull requests are welcome — especially ratings for the
unrated words and for languages other than English.

## Licence

- The lists (`dist/`, `data/` and the LDNOOBW files) are under
  [CC BY 4.0](LICENSE-DATA), as LDNOOBW requires of what is made from it. Credit
  *profanity-levels, built from Surge AI's profanity list (MIT), dsojevic/profanity-list (MIT) and
  LDNOOBW (CC BY 4.0)*.
- The code (`build.py`, `tests/`) is [MIT](LICENSE).
- Surge AI's and dsojevic's files keep their MIT licences ([`sources/surge-ai/LICENSE`](sources/surge-ai/LICENSE),
  [`sources/dsojevic/LICENSE`](sources/dsojevic/LICENSE)).
