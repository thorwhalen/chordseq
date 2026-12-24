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

| [`DEFAULT_MINOR_REFERENCE`](#chordseq.roman.DEFAULT_MINOR_REFERENCE)   | `parse_roman`, queries, n-gram keys.                                                                       |
|----------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|
| [`DISPLAY_MINOR_REFERENCE`](#chordseq.roman.DISPLAY_MINOR_REFERENCE)   | `to_roman`, `to_roman_sequence`.                                                                           |
| [`NUMERALS_RELATIVE`](#chordseq.roman.NUMERALS_RELATIVE)         | Names of the twelve degrees in a minor key read on its natural-minor scale (`minor_reference="relative"`). |

### Functions

| [`check_minor_reference`](#chordseq.roman.check_minor_reference)(minor_reference)            | `minor_reference` if it is one of `MINOR_REFERENCES`; a `ValueError` naming them otherwise.                            |
|----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------|
| [`is_roman`](#chordseq.roman.is_roman)(token)                                   | Whether `token` is a Roman-numeral chord as [`parse_roman()`](#chordseq.roman.parse_roman) reads them. |
| [`parse_roman`](#chordseq.roman.parse_roman)(token, \*[, minor, minor_reference])  | `(degree, triad index, seventh index)` of a Roman numeral; None if it is not one.                                      |
| [`roman_from_parts`](#chordseq.roman.roman_from_parts)(parts, \*[, level, minor, ...])  | The Roman numeral for `(degree, triad, seventh)` (degree = semitones above the tonic).                                 |
| [`to_roman`](#chordseq.roman.to_roman)(symbol, key, \*[, level, dialect, ...])  | The Roman numeral of `symbol` in `key`; None if `symbol` is not a chord.                                               |
| [`to_roman_sequence`](#chordseq.roman.to_roman_sequence)(symbols, \*[, key, level, ...]) | Roman numerals of a chord sequence in `key` (estimated from the sequence when None).                                   |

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

Whether `token` is a Roman-numeral chord as [`parse_roman()`](#chordseq.roman.parse_roman) reads them.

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
