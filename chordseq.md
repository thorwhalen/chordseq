> built 2026-12-24 01:05 UTC from 2789011 (main) · chordseq 0.0.5. Details: build_info.json

# index.html.md

# chordseq

Search chord progressions in any key, count n-grams, and name chords by key. Pure Python, one dependency ([chordsym](https://pypi.org/project/chordsym/)).

```python
>>> from chordseq import find, ngrams
>>> sequence = ["Dm", "Bb", "F", "C", "Dm", "Bb", "F", "C"]
>>> [(m.start, m.stop) for m in find("vi IV I V", sequence)]   # Roman numerals: any key
[(0, 4), (4, 8)]
>>> [m.transposition for m in find("Am F C G", sequence)]       # chord symbols: any key too
[5, 5]
```

`pip install chordseq`

## One-command test on real data

```bash
pytest tests/test_smoke.py
```

It reads the first Chordonomicon progressions over the public datasets-server API (standard library only; skipped offline), searches them and counts their 4-grams. The same by hand:

```python
from chordseq import find, ngrams

progressions = [row.split() for row in chordonomicon_rows]  # "<verse_1> C G Amin F ..."
hits = [m for p in progressions for m in find("Amin F C G", p, dialect="chordonomicon")]
ngrams(progressions, n=4, dialect="chordonomicon").most_common(5)
```

## The query

Whitespace-separated items, like a regular expression over chords:

| Item                              | Means                                                                                                                  |
|-----------------------------------|------------------------------------------------------------------------------------------------------------------------|
| `Am`, `E7`, `F#m7b5`              | a chord symbol                                                                                                         |
| `vi`, `V7`, `bVII`, `ii`, `viiø7` | a Roman numeral (upper major, lower minor, `°` `ø` `+` `sus`; `9` `11` `13` read as a seventh, `6` `add9` are ignored) |
| `.`                               | any one chord                                                                                                          |
| `E|E7`                            | either (no spaces)                                                                                                     |
| `E7?`                             | optional                                                                                                               |
| `*` (alone, or after an item)     | any run of chords, as few as will do                                                                                   |

`E(7)` is refused with a hint: parentheses already mean alterations in chord symbols. Chord symbols and Roman numerals do not mix in a query.

## Defaults

`level="triads"` (`E` matches `E7`; `"root"` and `"tetrads"` are the other mir_eval levels), transposition-invariant, inversions ignored, repeated chords collapsed. `transposition_invariant=False` matches the query’s own key: chord symbols as written, Roman numerals against `key=`.

## Sequences, payloads, matches

A sequence is an iterable of chord symbols, each optionally `(symbol, payload)` with any payload you like (a time, a bar, a page). `find(query, sequence)` returns `Match` objects: `start`/`stop` are indices into the sequence as you gave it (so collapsed repeats are covered), `items`, `symbols`, `payloads`, `transposition`. `search(query, sequences)` does many sequences lazily, with `sequence_index`. The engine knows nothing about audio, pages or songs; you map spans to times or pages through the payloads. Anything that is not a chord (`N`, `<verse_1>`) matches nothing, so no match runs across it: cut a song into sections and the matches stay inside them.

## N-grams and Roman numerals

```python
ngrams(sequences, n=(2, 3, 4))  # pooled Counter of tuples, in the key of each sequence
ngrams(
    sequences, relative_to="first"
)  # keyless: numerals from each n-gram's first chord
ngrams(sequences, relative_to=None, per_sequence=True)
to_roman_sequence(["G", "D", "Em", "C"])  # ['I', 'V', 'vi', 'IV']
```

`to_roman` and `to_roman_sequence` show a minor key the classical way, on its own scale: `Am F C G` in A minor is `i VI III VII`. Queries, `parse_roman` and the n-gram keys use one chromatic scheme from the tonic, major or minor key alike, so the same chords are `i bVI bIII bVII` there. `minor_reference="parallel"` makes `to_roman` write what a query reads, `minor_reference="relative"` gives n-gram keys the classical names (with `relative_to="key"`). In a major key the two are the same.

Changed in 0.0.6: before it, `to_roman` and `to_roman_sequence` showed `i bVI bIII bVII` by default; pass `minor_reference="parallel"` to keep that.

## Seams

| Seam                        | Keyword            | Default                                               | Replacement that exists                                                     |
|-----------------------------|--------------------|-------------------------------------------------------|-----------------------------------------------------------------------------|
| Chord spelling of the input | `dialect=`         | `"default"` (chart spellings)                         | `chordsym.DIALECTS` (`chordonomicon`, `harte`), `chordsym.register_dialect` |
| Detail of comparison        | `level=`           | `"triads"`                                            | `"root"`, `"tetrads"` (mir_eval names)                                      |
| Key for Roman numerals      | `key=`             | estimated by `chordsym.estimate_key`                  | any `chordsym.Key`                                                          |
| Numerals of a minor key     | `minor_reference=` | `"relative"` to show, `"parallel"` to parse and count | the other of the two                                                        |

**NOT seams (v1):** the scan engine (one regex pass per transposition over a string of one-character tokens; the packed-byte numpy scan of the phase-1 prototypes, in `misc/docs/research/prototypes/`, is the replacement when a corpus-sized consumer needs it, and then it lands behind the same `search` signature); an index; ranking and popularity; a browser or Web Worker build; a CLI; audio, pages and songs (callers map spans through payloads); chord symbols beyond what `chordsym` parses.

## Design and research

The phase-1 design, five research reports and prototypes are in `misc/docs/research/`.


# api.html.md

# API reference

| [`chordseq`](_autosummary/chordseq.html.md#module-chordseq)   | chordseq: search chord progressions in any key, count n-grams, name chords by key.   |
|-----------------------------------------------------------------------------|--------------------------------------------------------------------------------------|


# _autosummary/chordseq.html.md

# chordseq

chordseq: search chord progressions in any key, count n-grams, name chords by key.

```pycon
>>> from chordseq import find, ngrams, to_roman_sequence
>>> [(m.start, m.stop) for m in find("Am F C", ["Dm", "Bb", "F", "G", "Em", "Bb", "G"])]
[(0, 3)]
>>> to_roman_sequence(["G", "D", "Em", "C", "G"])
['I', 'V', 'vi', 'IV', 'I']
>>> ngrams([["C", "G", "Am", "F"]], n=2).most_common(2)
[(('I', 'V'), 1), (('V', 'vi'), 1)]
```

### Functions

| [`find`](_autosummary/chordseq.html.md#chordseq.find)(query, sequence, \*\*kwargs)                 | [`search()`](_autosummary/chordseq.html.md#chordseq.search) in one sequence; a list of its matches.   |
|----------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| [`ngrams`](_autosummary/chordseq.html.md#chordseq.ngrams)(sequences[, n, level, collapse, ...])      | Counts of n-grams (tuples of chord names) pooled over `sequences`.                                  |
| [`parse_query`](_autosummary/chordseq.html.md#chordseq.parse_query)(text)                                 | Read a query (see the module docstring for the notation); `QueryError` if it is not one.            |
| [`parse_roman`](_autosummary/chordseq.html.md#chordseq.parse_roman)(token, \*[, minor, minor_reference])  | `(degree, triad index, seventh index)` of a Roman numeral; None if it is not one.                   |
| [`search`](_autosummary/chordseq.html.md#chordseq.search)(query, sequences, \*[, level, ...])        | Matches of `query` in each sequence, lazily, in sequence then start order.                          |
| [`to_roman`](_autosummary/chordseq.html.md#chordseq.to_roman)(symbol, key, \*[, level, dialect, ...])  | The Roman numeral of `symbol` in `key`; None if `symbol` is not a chord.                            |
| [`to_roman_sequence`](_autosummary/chordseq.html.md#chordseq.to_roman_sequence)(symbols, \*[, key, level, ...]) | Roman numerals of a chord sequence in `key` (estimated from the sequence when None).                |

### Classes

| [`Match`](_autosummary/chordseq.html.md#chordseq.Match)(sequence_index, start, stop, items[, ...])   | A match: the span `[start, stop)` of sequence `sequence_index` (original indices).   |
|-----------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
| [`Query`](_autosummary/chordseq.html.md#chordseq.Query)(items, roman)                                | A parsed query.                                                                      |

### Exceptions

| [`QueryError`](_autosummary/chordseq.html.md#chordseq.QueryError)   | A query that cannot be read; the message says which item and why.   |
|---------------------------------------------------------------|---------------------------------------------------------------------|

### *class* chordseq.Match(sequence_index, start, stop, items, transposition=0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A match: the span `[start, stop)` of sequence `sequence_index` (original indices).

`transposition` is the number of semitones the query was moved up to match (0 when it
matched as written).

### *class* chordseq.Query(items, roman)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A parsed query. `roman` is True when its atoms are degrees, not roots.

### *exception* chordseq.QueryError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

A query that cannot be read; the message says which item and why.

### chordseq.find(query, sequence, \*\*kwargs)

[`search()`](_autosummary/chordseq.html.md#chordseq.search) in one sequence; a list of its matches.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Match`](_autosummary/chordseq.html.md#chordseq.Match)]

### chordseq.ngrams(sequences, n=(2, 3, 4), `*`, level='triads', collapse=True, relative_to='key', key=None, per_sequence=False, dialect='default', minor_reference='parallel')

Counts of n-grams (tuples of chord names) pooled over `sequences`.

`n` is one size or several (default 2, 3 and 4). With `per_sequence=True` the result is
one [`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter) per sequence, in order, instead of one pooled counter.

* **Return type:**
  [`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter) | [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter)]

### chordseq.parse_query(text)

Read a query (see the module docstring for the notation); `QueryError` if it is not one.

* **Return type:**
  [`Query`](_autosummary/chordseq.query.html.md#chordseq.query.Query)

### chordseq.parse_roman(token, `*`, minor=False, minor_reference='parallel')

`(degree, triad index, seventh index)` of a Roman numeral; None if it is not one.

The degree is semitones above the tonic. Case gives major or minor; `°7` is a
diminished seventh chord, `ø` and `ø7` a half-diminished one. With `minor=True` and
`minor_reference="relative"` the numeral is read on the natural-minor scale (`VI` is
8 semitones up); otherwise on the major scale.

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)] | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### chordseq.search(query, sequences, `*`, level='triads', collapse=True, transposition_invariant=True, key=None, dialect='default')

Matches of `query` in each sequence, lazily, in sequence then start order.

`level` is `"root"`, `"triads"` or `"tetrads"` (see [`chordseq.tokens`](_autosummary/chordseq.tokens.html.md#module-chordseq.tokens)).
`transposition_invariant=False` matches the query’s own key: chord symbols as written,
Roman numerals against `key`. `dialect` names how the *sequences* spell chords
(`"chordonomicon"`, `"harte"`, see `chordsym.DIALECTS`); the query is in the
default spelling.

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`Match`](_autosummary/chordseq.html.md#chordseq.Match)]

### chordseq.to_roman(symbol, key, `*`, level='triads', dialect='default', minor_reference='relative')

The Roman numeral of `symbol` in `key`; None if `symbol` is not a chord.

`minor_reference` (see the module docstring) only changes what a *minor* `key` reads.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### chordseq.to_roman_sequence(symbols, `*`, key=None, level='triads', dialect='default', minor_reference='relative')

Roman numerals of a chord sequence in `key` (estimated from the sequence when None).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)]

### Modules

| [`query`](_autosummary/chordseq.query.html.md#module-chordseq.query)   | The query notation: regex-shaped, over plain chord symbols or Roman numerals.   |
|--------------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| [`roman`](_autosummary/chordseq.roman.html.md#module-chordseq.roman)   | Roman numerals: chords relative to a key, both ways.                            |
| [`tokens`](_autosummary/chordseq.tokens.html.md#module-chordseq.tokens) | Chord symbols to comparable tokens, at one of three levels of detail.           |


# _autosummary/chordseq.query.html.md

# chordseq.query

The query notation: regex-shaped, over plain chord symbols or Roman numerals.

A query is whitespace-separated items:

- a chord symbol (`Am`, `E7`, `F#m7b5`) or a Roman numeral (`vi`, `V7`, `bVII`);
- `.` any one chord;
- `|` between alternatives in one item, no spaces (`E|E7`, `V|bVII`);
- `?` after an item makes it optional (`E7?`); `*` after an item, or alone, any run of
  chords (`.*` and `*` are the same: zero or more chords, as few as will do).

`E(7)` is refused: parentheses already mean alterations in chord symbols. At the default
level (`triads`) `E` already matches `E7`; write `E|E7` to be explicit, or search
at `level="tetrads"` to tell them apart. Chord symbols and Roman numerals do not mix in
one query. Chord symbols in a query use the default spelling.

```pycon
>>> [item.text for item in parse_query("Am E7? F").items]
['Am', 'E7?', 'F']
>>> parse_query("vi IV I V").roman
True
```

### Functions

| [`parse_query`](_autosummary/chordseq.query.html.md#chordseq.query.parse_query)(text)   | Read a query (see the module docstring for the notation); `QueryError` if it is not one.   |
|----------------------------------------------------------------------|--------------------------------------------------------------------------------------------|

### Classes

| [`Item`](_autosummary/chordseq.query.html.md#chordseq.query.Item)(text, alternatives[, quantifier])   | One query item: alternatives (None = any chord) and a quantifier ('', '?' or '\*').   |
|-------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------|
| [`Query`](_autosummary/chordseq.query.html.md#chordseq.query.Query)(items, roman)                      | A parsed query.                                                                       |

### Exceptions

| [`QueryError`](_autosummary/chordseq.query.html.md#chordseq.query.QueryError)   | A query that cannot be read; the message says which item and why.   |
|---------------------------------------------------------------|---------------------------------------------------------------------|

### *class* chordseq.query.Item(text, alternatives, quantifier='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One query item: alternatives (None = any chord) and a quantifier (‘’, ‘?’ or ‘\*’).

### *class* chordseq.query.Query(items, roman)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A parsed query. `roman` is True when its atoms are degrees, not roots.

### *exception* chordseq.query.QueryError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

A query that cannot be read; the message says which item and why.

### chordseq.query.parse_query(text)

Read a query (see the module docstring for the notation); `QueryError` if it is not one.

* **Return type:**
  [`Query`](_autosummary/chordseq.query.html.md#chordseq.query.Query)


# _autosummary/chordseq.roman.html.md

# chordseq.roman

Roman numerals: chords relative to a key, both ways.

Degrees are semitones above the key’s tonic. Two ways to name them in a minor key, chosen by
`minor_reference`:

- `"relative"` (what `to_roman` and `to_roman_sequence` show by default, the classical
  convention): a minor key is read on its own natural-minor scale, so it reads
  `i III iv VI VII`: `I bII II III #III IV #IV V VI #VI VII #VII`. A major key is unaffected.
  A chord on the raised leading tone is written with its sign (`#vii°`).
- `"parallel"` (how `parse_roman`, queries and n-gram keys read by default, the pop/jazz
  convention): one chromatic scheme read on the MAJOR scale in every key, so a minor key reads
  `i bIII iv bVI bVII`: `I bII II bIII III IV #IV V bVI VI bVII VII`.

`to_roman` and `parse_roman` round-trip when both are given the same `minor_reference`
(and `parse_roman` the key’s `minor`). To search for numerals taken from a minor key, ask
for `minor_reference="parallel"`.

Upper case is major, lower case minor,
`°` diminished, `ø` half-diminished (`ø7`), `+` augmented, `sus` suspended or
power; the seventh follows as `7`, `maj7` or (after `°`) `°7`. The extensions
`9`, `11`, `13` read as a seventh and `6`, `add9` are ignored, as `chord_parts` reads
the chords they name; `sus2`/`sus4` read as `sus`.

```pycon
>>> from chordsym import Key
>>> to_roman("Am", Key(0)), to_roman("G7", Key(0), level="tetrads"), to_roman("Bb", Key(0))
('vi', 'V7', 'bVII')
>>> to_roman_sequence(["Am", "F", "C", "G"], key=Key(0))
['vi', 'IV', 'I', 'V']
>>> parse_roman("V7"), parse_roman("bVII"), parse_roman("Am")
((7, 0, 1), (10, 0, 0), None)
>>> [to_roman(c, Key(9, minor=True)) for c in ("Am", "F", "C", "G")]
['i', 'VI', 'III', 'VII']
>>> [to_roman(c, Key(9, minor=True), minor_reference="parallel") for c in ("Am", "F", "C", "G")]
['i', 'bVI', 'bIII', 'bVII']
>>> parse_roman("VI", minor=True, minor_reference="relative")
(8, 0, 0)
```

### Module Attributes

| [`DEFAULT_MINOR_REFERENCE`](_autosummary/chordseq.roman.html.md#chordseq.roman.DEFAULT_MINOR_REFERENCE)   | `parse_roman`, queries, n-gram keys.                                                                       |
|----------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|
| [`DISPLAY_MINOR_REFERENCE`](_autosummary/chordseq.roman.html.md#chordseq.roman.DISPLAY_MINOR_REFERENCE)   | `to_roman`, `to_roman_sequence`.                                                                           |
| [`NUMERALS_RELATIVE`](_autosummary/chordseq.roman.html.md#chordseq.roman.NUMERALS_RELATIVE)         | Names of the twelve degrees in a minor key read on its natural-minor scale (`minor_reference="relative"`). |

### Functions

| [`check_minor_reference`](_autosummary/chordseq.roman.html.md#chordseq.roman.check_minor_reference)(minor_reference)            | `minor_reference` if it is one of `MINOR_REFERENCES`; a `ValueError` naming them otherwise.                            |
|----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------|
| [`is_roman`](_autosummary/chordseq.roman.html.md#chordseq.roman.is_roman)(token)                                   | Whether `token` is a Roman-numeral chord as [`parse_roman()`](_autosummary/chordseq.roman.html.md#chordseq.roman.parse_roman) reads them. |
| [`parse_roman`](_autosummary/chordseq.roman.html.md#chordseq.roman.parse_roman)(token, \*[, minor, minor_reference])  | `(degree, triad index, seventh index)` of a Roman numeral; None if it is not one.                                      |
| [`roman_from_parts`](_autosummary/chordseq.roman.html.md#chordseq.roman.roman_from_parts)(parts, \*[, level, minor, ...])  | The Roman numeral for `(degree, triad, seventh)` (degree = semitones above the tonic).                                 |
| [`to_roman`](_autosummary/chordseq.roman.html.md#chordseq.roman.to_roman)(symbol, key, \*[, level, dialect, ...])  | The Roman numeral of `symbol` in `key`; None if `symbol` is not a chord.                                               |
| [`to_roman_sequence`](_autosummary/chordseq.roman.html.md#chordseq.roman.to_roman_sequence)(symbols, \*[, key, level, ...]) | Roman numerals of a chord sequence in `key` (estimated from the sequence when None).                                   |

### chordseq.roman.DEFAULT_MINOR_REFERENCE *= 'parallel'*

`parse_roman`, queries, n-gram keys.

* **Type:**
  How numerals are read

### chordseq.roman.DISPLAY_MINOR_REFERENCE *= 'relative'*

`to_roman`, `to_roman_sequence`.

* **Type:**
  How numerals are shown

### chordseq.roman.NUMERALS_RELATIVE *= ('I', 'bII', 'II', 'III', '#III', 'IV', '#IV', 'V', 'VI', '#VI', 'VII', '#VII')*

Names of the twelve degrees in a minor key read on its natural-minor scale (`minor_reference="relative"`).

### chordseq.roman.check_minor_reference(minor_reference)

`minor_reference` if it is one of `MINOR_REFERENCES`; a `ValueError` naming them otherwise.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### chordseq.roman.is_roman(token)

Whether `token` is a Roman-numeral chord as [`parse_roman()`](_autosummary/chordseq.roman.html.md#chordseq.roman.parse_roman) reads them.

* **Return type:**
  [`bool`](https://docs.python.org/3/builtins/functions.html#bool)

### chordseq.roman.parse_roman(token, `*`, minor=False, minor_reference='parallel')

`(degree, triad index, seventh index)` of a Roman numeral; None if it is not one.

The degree is semitones above the tonic. Case gives major or minor; `°7` is a
diminished seventh chord, `ø` and `ø7` a half-diminished one. With `minor=True` and
`minor_reference="relative"` the numeral is read on the natural-minor scale (`VI` is
8 semitones up); otherwise on the major scale.

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)] | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### chordseq.roman.roman_from_parts(parts, `*`, level='triads', minor=False, minor_reference='parallel')

The Roman numeral for `(degree, triad, seventh)` (degree = semitones above the tonic).

`minor` says the key is minor; it matters only with `minor_reference="relative"`.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### chordseq.roman.to_roman(symbol, key, `*`, level='triads', dialect='default', minor_reference='relative')

The Roman numeral of `symbol` in `key`; None if `symbol` is not a chord.

`minor_reference` (see the module docstring) only changes what a *minor* `key` reads.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### chordseq.roman.to_roman_sequence(symbols, `*`, key=None, level='triads', dialect='default', minor_reference='relative')

Roman numerals of a chord sequence in `key` (estimated from the sequence when None).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)]


# _autosummary/chordseq.tokens.html.md

# chordseq.tokens

Chord symbols to comparable tokens, at one of three levels of detail.

A chord is reduced to `(root, triad, seventh)`: the root pitch class, one of five triad
classes and one of four seventh classes. The *level* decides how much of that survives
into the token the search compares (names follow mir_eval’s chord-evaluation levels):

- `"root"`: the root only (`E`, `Em` and `E7` are the same token).
- `"triads"` (default): root and triad (`E` and `E7` match, `E` and `Em` do not).
- `"tetrads"`: root, triad and seventh (`E` and `E7` differ).

Inversions are always ignored. Spans of chords that are not chords at all (`N`, section
markers such as `<verse_1>`) become the token `NO_CHORD`, which matches nothing.

```pycon
>>> chord_parts("Am7"), chord_parts("E7"), chord_parts("Bdim7"), chord_parts("Bridge")
((9, 1, 1), (4, 0, 1), (11, 2, 3), None)
>>> token("E7", level="triads") == token("E", level="triads")
True
>>> token("E7", level="tetrads") == token("E", level="tetrads")
False
>>> token("Bridge") == NO_CHORD
True
```

### Functions

| [`check_level`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.check_level)(level)                               | `level` if it is one of `LEVELS`; a `ValueError` naming them otherwise.                            |
|---------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| [`chord_parts`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.chord_parts)(symbol, \*[, dialect])               | `(root, triad index, seventh index)` of a chord symbol; None if it is not a chord.                 |
| [`collapse_runs`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.collapse_runs)(chars)                             | Runs of equal tokens as `(token, first index, last index)`.                                        |
| [`encode`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.encode)(sequence, \*[, level, collapse, dialect]) | A sequence as token runs `(token, first, last)` over its original indices, plus its items.         |
| [`parts_token`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.parts_token)(parts, \*[, level])                  | The one-character token for `(root, triad, seventh)` at `level`.                                   |
| [`split_item`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.split_item)(item)                                 | `(symbol, payload)` of a sequence item: a bare symbol, or a `(symbol, payload)` pair.              |
| [`token`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.token)(symbol, \*[, level, dialect])              | The one-character token of a chord symbol at `level`; `NO_CHORD` if not a chord.                   |
| [`token_parts`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.token_parts)(char)                                | Inverse of [`parts_token()`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.parts_token) (`None` for `NO_CHORD`). |
| [`transpose_token`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.transpose_token)(char, semitones)                 | `char` moved up `semitones` (`NO_CHORD` stays).                                                    |

### chordseq.tokens.check_level(level)

`level` if it is one of `LEVELS`; a `ValueError` naming them otherwise.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### chordseq.tokens.chord_parts(symbol, `*`, dialect='default')

`(root, triad index, seventh index)` of a chord symbol; None if it is not a chord.

The indices point into `TRIADS` and `SEVENTHS`. Sixths and added ninths
are ignored (`C6` is a C major triad); a bass note is ignored.

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)] | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### chordseq.tokens.collapse_runs(chars)

Runs of equal tokens as `(token, first index, last index)`.

```pycon
>>> collapse_runs("aabcc")
[('a', 0, 1), ('b', 2, 2), ('c', 3, 4)]
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)]]

### chordseq.tokens.encode(sequence, `*`, level='triads', collapse=True, dialect='default')

A sequence as token runs `(token, first, last)` over its original indices, plus its items.

With `collapse=True` (default) consecutive equal tokens share one run, so a chord
held for four bars and one written once are the same; with `collapse=False` every
item is its own run.

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)]], [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)]

### chordseq.tokens.parts_token(parts, `*`, level='triads')

The one-character token for `(root, triad, seventh)` at `level`.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### chordseq.tokens.split_item(item)

`(symbol, payload)` of a sequence item: a bare symbol, or a `(symbol, payload)` pair.

```pycon
>>> split_item("Am"), split_item(("Am", {"t": 1.5}))
(('Am', None), ('Am', {'t': 1.5}))
```

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`object`](https://docs.python.org/3/builtins/functions.html#object)]

### chordseq.tokens.token(symbol, `*`, level='triads', dialect='default')

The one-character token of a chord symbol at `level`; `NO_CHORD` if not a chord.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### chordseq.tokens.token_parts(char)

Inverse of [`parts_token()`](_autosummary/chordseq.tokens.html.md#chordseq.tokens.parts_token) (`None` for `NO_CHORD`).

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)] | [`None`](https://docs.python.org/3/builtins/constants.html#None)

### chordseq.tokens.transpose_token(char, semitones)

`char` moved up `semitones` (`NO_CHORD` stays).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-24 01:05 UTC** from commit 2789011 on branch main, for **chordseq 0.0.5** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.5) is behind the latest release on PyPI (0.0.6): `pip install chordseq` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 27890116126454934622c15a730d2396a94b9794 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/chordseq   |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/chordseq                                                           |
| Run          | 51478896458                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 27890116126454934622c15a730d2396a94b9794 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #93332d                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.6, newer than the documented version (0.0.5).

## Reproduce

```bash
git clone https://github.com/thorwhalen/chordseq && cd chordseq
git checkout 27890116126454934622c15a730d2396a94b9794
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


