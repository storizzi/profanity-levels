# Checking for new words

A run that an agent (or a person) can repeat, monthly is plenty. It **proposes** words and
never merges them: a person reviews every proposal. The sources are in
[SOURCES-TO-WATCH.md](SOURCES-TO-WATCH.md).

## 1. Pull, don't crawl

- Read dumps, not pages: Kaikki's English-Wiktionary raw JSONL and the native-edition extracts,
  CC-CEDICT, JMdict, the OpenThesaurus text dump, and Ordbøkene.
- Use the Wikimedia API only for a targeted check of one word. Send a descriptive User-Agent,
  one request at a time, with `maxlag=5`.
- Note each snapshot's date and SHA-256 in the run's report.

## 2. Pick candidates

- **Wiktionary / Kaikki:** senses tagged `vulgar`, `offensive`, `derogatory`, `pejorative`,
  `slur` or `taboo`. Coded terms are senses tagged `euphemistic` with `Internet` or `slang`, or
  labelled *algospeak*.
- **JMdict:** senses tagged `vulg` or `derog`.
- **CC-CEDICT:** glosses containing "(vulgar)", "(derog", "offensive" or "(slang)".
- **OpenThesaurus:** entries labelled `vulg.`, `derb`, `abwertend` or `stark abwertend`.

## 3. Compare with the list

Normalise a candidate as `build.py` does: case-fold it and collapse its spaces. Map it to its
canonical form where the source gives one (Kaikki's `forms` / `alt_of`). Drop it if it is
already in `dist/profanity_levels.csv` for that language, or in `data/exceptions/<lang>.txt`.

## 4. Real use only

Propose a word only when **one vetted source with an attestation or citation rule**, or **two
independent vetted sources**, show it in real use:

- Wiktionary counts only for an entry with quotations or one that survived RFV. An entry tagged
  `rfv`, `rfd` or *protologism* doesn't count.
- A crowd site (Urban Dictionary and the others under "Hints only") **never** counts, however
  many of them agree. Joke and made-up words are exactly what this step keeps out.
- A word whose ordinary senses outnumber its offensive one goes into the exceptions proposal,
  not the list.

## 5. Suggest a level, never set one

Map the source's label to a suggested level:

| Kind of label | Examples | Suggested level |
|---|---|---|
| Coarse register | slang, ugs. | mild |
| Coarse register | vulgar, derb | strong |
| Coarse register | vulg. with a sexual sense, or any slur | severe |
| Derogation | pejorative, derog, abwertend | mild or strong |
| Derogation | offensive, stark abwertend, ethnic slur | severe |

For English, quote Ofcom's category when the word is in its guide. The person reviewing
decides the level.

## 6. Output: one pull request per run, never a merge

The branch `check/<yyyy-mm-dd>` holds:

- **Proposed rows** for `data/overrides.csv` (`lang,term,level,categories,note`). The note gives:
  - the source(s), with snapshot date;
  - the sense or gloss, in a few words;
  - one citation or URL showing real use;
  - the label as found;
  - `suggested-level:` and why.
- **Proposed exceptions** (`data/exceptions/<lang>.txt`), each with its reason.
- `docs/checks/<yyyy-mm-dd>.md`, which lists:
  - the snapshots read;
  - the counts;
  - the candidates that failed step 4, for a person to research;
  - anything the yearly news sources raised (Ofcom, Cambridge, RAE, Le Robert / Larousse,
    Jugendwort, Młodzieżowe Słowo Roku, nyordslistan, Kotus). These only ever go in this
    "to research" list.

Run `python3 build.py` and the tests before opening the pull request. The licence rules in
SOURCES-TO-WATCH.md apply: until the list's licence allows CC BY-SA sources, a proposal from one
records the person's own evidence, not the source's wording.
