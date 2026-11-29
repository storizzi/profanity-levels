# Sources to watch for new words

Researched 2026-11-29. The three source lists stopped changing in 2021–2024, so newer slang,
slurs and coded spellings (*unalive*, *seggs*, dog whistles) are missing. These are the sources
a periodic check reads. [CHECKING.md](CHECKING.md) says how.

**Only vetted sources are used.** A source counts when its entries are checked against
real use. That means professional editors, citations of real use, Wiktionary's attestation
rules, an academic dataset with annotators, or an expert NGO. Sites where anyone can post
a definition, joke ones included, are **hints only** (see the end of this file) and can
never be the reason a word is added.

Vetting key: **E** professional editors · **C** entries cite real use · **W** Wiktionary
attestation rules (CFI, Requests for Verification / Deletion) · **A** academic, annotated ·
**N** NGO / expert staff. *Unconfirmed* marks what wasn't checked.

## Licences: read first

The combined list (`dist/`, `data/`) is **CC BY 4.0**. Most of the good machine-readable
sources are **CC BY-SA**: Wiktionary / Kaikki, CC-CEDICT, JMdict, Urimalsaem, Toxicity-200 and
OpenThesaurus (whose alternative licence, LGPL, is copyleft too). Until the list's licence
is decided (below), a CC BY-SA source is a **hint**. A person adds the word on their own
evidence and records that evidence in the note, not the source's label text.

- **Compatible with CC BY now:** Ordbøkene.no (CC BY 4.0), SAOL 15 headwords (CC BY 4.0) and
  the existing MIT lists. Kotus is probably compatible (unconfirmed).
- **Never copy:** HurtLex (NC), Korean UnSmile (NC-ND), BAN-PL (research only) and Namu Wiki
  (NC). The same goes for every proprietary dictionary and NGO site (ADL, RAE, Priberam, DWDS,
  Usito, TDK, Green's, Cambridge, Merriam-Webster, Dictionary.com): read them by hand at most.
- **Ofcom's reuse terms are unconfirmed.** Cite its rating in a note; don't copy its tables.

## Across languages

| Source | Languages | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|---|
| [Kaikki.org](https://kaikki.org/dictionary/rawdata.html) (wiktextract) | Everything in English Wiktionary. Also extracts of the cs, de, el, es, fr, id, it, ja, ko, ku, ms, nl, pl, pt, ru, th, tr, vi and zh Wiktionaries | Sense `tags`: `vulgar`, `offensive`, `derogatory`, `pejorative`, `slur`, `taboo`, `euphemistic`, `slang`, `Internet` | CC BY-SA, GFDL | Raw JSONL, 2.9 GB gzipped, usually rebuilt weekly. The per-language downloads are deprecated. | W. The best single source. |
| English Wiktionary categories, through the MediaWiki API | All | e.g. vulgarities 3,978, derogatory terms 8,333, offensive terms 1,879, ethnic slurs 786. "algospeak" is a sense label, not a category. | CC BY-SA 4.0 | `list=categorymembers`, `recentchanges`. Rate-limited: a descriptive User-Agent, one request at a time, `maxlag`. Prefer the dumps or Kaikki. | W |
| Other-language Wiktionaries | Their own | e.g. fr *Catégorie:Termes vulgaires en français* (1,242 entries) | CC BY-SA | Use Kaikki's extracts; category names vary by edition | W, weaker in small editions |
| Wikipedia *List of ethnic slurs* and related lists | Many | Slurs, each cited | CC BY-SA | Page history | Verifiability rule |
| [Toxicity-200](https://github.com/facebookresearch/flores) (Meta NLLB) | ~200 | Profanity, insults / hate, pornographic terms, sexual body parts | CC BY-SA 4.0 | Static, archived 2023: a one-off import | A, human-translated |

## By language

LDNOOBW languages not listed here (cs, eo, fa, fil, hu, kab, th, tlh) have nothing confirmed
beyond Wiktionary / Kaikki and Toxicity-200.

### English

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| [Ofcom / Ipsos, public attitudes to offensive language](https://www.ofcom.org.uk/tv-radio-and-on-demand/broadcast-standards/offensive-language) (2021, and a 2026 edition of 15 Oct 2026) | **Severity from a survey of the public**: 2021 rated 186 terms mild / medium / strong / strongest; 2026 rates 183, with a changed classification (see its Quick Reference Guide) | © Ofcom; reuse unconfirmed | A PDF every few years | The best English severity evidence |
| [From Dogwhistles to Bullhorns](https://dogwhistles.allen.ai/glossary) (ACL 2023) | ~340 dog whistles, 1,000+ forms, each with real examples | Glossary unconfirmed; *Silent Signals* (HF `SALT-NLP/silent_signals`) is CC BY-SA 4.0 | Submission form; update rate unknown | A, C |
| [Cambridge Dictionary blog, new words](https://dictionaryblog.cambridge.org/about-new-words) | Weekly new words, each with a sourced example | © : hint | Weekly; RSS likely | E, C |
| Merriam-Webster *Words We're Watching*; Dictionary.com slang | Editorial write-ups of slang and algospeak | Proprietary: hint | Irregular | E |
| Green's Dictionary of Slang | Historical slang with dated citations | © : hint | Updated quarterly-ish (unconfirmed) | E, C |
| [ISD glossary](https://www.isdglobal.org/isd-glossary/), Counter Extremism Project glossary | Extremist terms explained | © : hint | Irregular | N |
| ADL Hate Symbols / extremism terms | Hate symbols and terms | "All rights reserved": **never copy** | Irregular | N |
| ~~Hatebase~~ | Retired in 2022 | | | |

### French (and Québec)

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Wiktionnaire *Termes vulgaires en français*, *Termes argotiques en français* (incl. *Argot Internet*), and Kaikki's fr extract | Labels: vulgaire / argot / péjoratif | CC BY-SA | Kaikki weekly | W |
| Usito (Université de Sherbrooke) | Québec: sacres and vulgar labels; a *mots nouveaux* page | Subscription: hint | Yearly | E |
| Le Robert / Larousse new words | News | Hint | Yearly (spring) | E |

### Spanish

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Wikcionario / Kaikki es | Labels | CC BY-SA | Weekly | W |
| RAE *DLE*, yearly *novedades* | Marked *malson.*, *vulg.*, *despect.* | **Never copy**: hint | Yearly (autumn) | E |

### German

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| **[OpenThesaurus](https://www.openthesaurus.de/about/download)** | **Graded labels.** Coarseness: `ugs.` (15,382) → mild, `derb` (728) → strong, `vulg.` (74) → severe. Derogation: `abwertend` / `stark abwertend`. | CC BY-SA 4.0 or LGPL | Text dump, 1.6 MB, rebuilt about daily; API | Community, moderated. The best German source. |
| Wiktionary de / Kaikki de | *vulgär*, *abwertend* | CC BY-SA | Weekly | W |
| DWDS | *vulgär*, *derb*, *abwertend* | Proprietary: hint | | E |
| Langenscheidt *Jugendwort des Jahres* | News | Hint | Yearly | E |

### Italian

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Wikizionario / Kaikki it | Labels | CC BY-SA | Weekly | W |
| Treccani *Neologismi*, Accademia della Crusca | Neologisms with dated press citations | © : hint | Ongoing | E, C |

### Portuguese (Brazil and Portugal)

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Wikcionário / Kaikki pt | Labels | CC BY-SA | Weekly | W |
| Priberam (Portugal) | *calão*, *vulgarismo*, *depreciativo* | Proprietary: hint | | E |

### Dutch

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| WikiWoordenboek / Kaikki nl | Labels | CC BY-SA | Weekly | W |
| ANW (Instituut voor de Nederlandse Taal) | Corpus-based, 1970 to now, with neologisms | Reuse unconfirmed | | E, C |

### Russian

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Викисловарь / Kaikki ru | Labels (обсц., вульг., бран., пренебр.); the category pages are sparse, so use the labels | CC BY-SA | Weekly | W |

### Polish

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Wikisłownik / Kaikki pl | *wulg.*, *pogard.*, *obraźl.* | CC BY-SA | Weekly | W |
| BAN-PL (NASK, 2024) | 24k posts banned by moderators: useful for coded spellings | Research only: hint | Static | A |
| WSJP (Polish Academy of Sciences) | Corpus-based dictionary | Unconfirmed | Ongoing | E, C |
| PWN *Młodzieżowe Słowo Roku* | News | Hint | Yearly | E |

### Turkish

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Vikisözlük / Kaikki tr | Labels | CC BY-SA | Weekly | W |
| TDK *Güncel Türkçe Sözlük* | *kaba*, *argo* | No terms found: hint | | E |

### Arabic

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Arabic entries in English Wiktionary (Kaikki) | Labels; note the dialect, since offence differs by dialect | CC BY-SA | Weekly | W (thin) |
| [Survey of Arabic toxic-language datasets](https://arxiv.org/pdf/2312.07228) (Bensalem et al. 2023) | An index of datasets | Per dataset | | A |

### Hindi

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| Hindi entries in English Wiktionary (Kaikki) | Labels | CC BY-SA | Weekly | W |
| Toxicity-200 (hin_Deva) | List with categories | CC BY-SA | Static | A |
| MACD, HEOT | Abuse datasets: hints for romanised Hinglish | Unconfirmed | Static | A |

### Japanese

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| **JMdict** (EDRDG) | Tags: `vulg` 238, `derog` 480, `sens` 195, `sl` 1,424, `net-sl` 412 | CC BY-SA 4.0; the licence asks for monthly updates | XML regenerated daily | E |
| Kaikki ja | Labels | CC BY-SA | Weekly | W |

### Korean

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| **우리말샘 Urimalsaem** (National Institute of Korean Language) | Definitions say 속되게 이르는 말 (vulgar), 낮잡아 이르는 말 (derogatory) | CC BY-SA 2.0 KR (cited examples excluded) | Open API (key); a download is unconfirmed | Users, with expert review |
| Kaikki ko | Labels | CC BY-SA | Weekly | W |

### Chinese

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| **[CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict)** | Glosses marked "(vulgar)" 35, "(derog…)" 106, "(slang)" 551, "Internet slang" 155 | CC BY-SA 4.0 | Rebuilt about daily | E |
| Kaikki zh | Labels | CC BY-SA | Weekly | W |
| [ToxiCN lexicon](https://github.com/dut-lujunyu/toxicn) (ACL 2023) | Insults, including implicit and coded ones | Unconfirmed | Static | A |
| China Digital Times *Grass-Mud Horse Lexicon* | Coded / censorship terms | © : hint | | E |

### Nordic

| Source | What it gives | Licence | How to check it | Vetting |
|---|---|---|---|---|
| **[Ordbøkene.no](https://ordbokene.no/eng/about/open-data)** (Bokmål, Nynorsk) | Labels *nedsettende*, *vulgært* (whether they are in the download is unconfirmed) | **CC BY 4.0**: compatible now | Download and API | E |
| SAOL 15 headwords (Swedish, Språkbanken) | Headwords only: checks that a word exists | CC BY 4.0 | Karp | E |
| Swedish Wiktionary; Språkrådet / ISOF *nyordslista* | Labels / news | CC BY-SA / hint | Weekly / yearly (Dec) | W / E |
| Den Danske Ordbog; Dansk Sprognævn new words | *vulgært*, *nedsættende* | Unconfirmed (DanNet is CC BY-SA 4.0) | | E |
| Kielitoimiston sanakirja (Kotus, Finnish) | Style labels | CC BY 4.0 (unconfirmed) | | E |

## Datasets looked at and not used

| Dataset | Why not |
|---|---|
| HurtLex 1.2 (53 languages) | CC BY-NC-SA, machine-translated from Italian, no severity |
| TextDetox multilingual toxic lexicon (2024–25) | Mostly repackages LDNOOBW, Toxicity-200 and Wiktionary |
| "profanityGPT" (Hugging Face, severity 1–5) | The severities look model-generated; no sign of human checking |
| SweEval (2025) | 25 words |
| OUP *Sensitive data* | Commercial |

## Hints only: never the reason a word is added

These are crowd-written, have no attestation rule, or allow joke entries. They can point a
person at a word, which then needs a vetted source:

- Urban Dictionary: anyone can post, and joke definitions are common.
- Dicionário Informal (pt-BR), Miejski Słownik Slangu (pl), Ekşi Sözlük (tr, a forum),
  Slangopedia (sv), Urbaanisanakirja (fi): slang sites with no citation requirement.
- Namu Wiki (ko; also NC), Nicopedia / Pixiv encyclopedia (ja), Baidu Baike (zh): community sites.
- Know Your Meme: its "confirmed" entries help with algospeak, but it is proprietary.
- Dictionnaire de la zone (fr urban slang): a single author.
- **Excluded outright:** swear-word generators and novelty lists.
