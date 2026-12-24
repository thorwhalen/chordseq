"""Roman numerals: chords relative to a key, both ways.

Degrees are semitones above the key's tonic. Two ways to name them in a minor key, chosen by
``minor_reference``:

- ``"relative"`` (what ``to_roman`` and ``to_roman_sequence`` show by default, the classical
  convention): a minor key is read on its own natural-minor scale, so it reads
  ``i III iv VI VII``: ``I bII II III #III IV #IV V VI #VI VII #VII``. A major key is unaffected.
  A chord on the raised leading tone is written with its sign (``#vii°``).
- ``"parallel"`` (how ``parse_roman``, queries and n-gram keys read by default, the pop/jazz
  convention): one chromatic scheme read on the MAJOR scale in every key, so a minor key reads
  ``i bIII iv bVI bVII``: ``I bII II bIII III IV #IV V bVI VI bVII VII``.

``to_roman`` and ``parse_roman`` round-trip when both are given the same ``minor_reference``
(and ``parse_roman`` the key's ``minor``). To search for numerals taken from a minor key, ask
for ``minor_reference="parallel"``.

Upper case is major, lower case minor,
``°`` diminished, ``ø`` half-diminished (``ø7``), ``+`` augmented, ``sus`` suspended or
power; the seventh follows as ``7``, ``maj7`` or (after ``°``) ``°7``. The extensions
``9``, ``11``, ``13`` read as a seventh and ``6``, ``add9`` are ignored, as ``chord_parts`` reads
the chords they name; ``sus2``/``sus4`` read as ``sus``.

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
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from chordsym import Dialect, Key, estimate_key

from chordseq.tokens import (
    DEFAULT_LEVEL,
    SEVENTHS,
    TRIADS,
    Parts,
    check_level,
    chord_parts,
)

NUMERALS = (
    "I",
    "bII",
    "II",
    "bIII",
    "III",
    "IV",
    "#IV",
    "V",
    "bVI",
    "VI",
    "bVII",
    "VII",
)
MINOR_REFERENCES = ("parallel", "relative")
#: How numerals are read: ``parse_roman``, queries, n-gram keys.
DEFAULT_MINOR_REFERENCE = "parallel"
#: How numerals are shown: ``to_roman``, ``to_roman_sequence``.
DISPLAY_MINOR_REFERENCE = "relative"
#: Names of the twelve degrees in a minor key read on its natural-minor scale (``minor_reference="relative"``).
NUMERALS_RELATIVE = (
    "I",
    "bII",
    "II",
    "III",
    "#III",
    "IV",
    "#IV",
    "V",
    "VI",
    "#VI",
    "VII",
    "#VII",
)
_DEGREE = {"I": 0, "II": 2, "III": 4, "IV": 5, "V": 7, "VI": 9, "VII": 11}
_DEGREE_RELATIVE = {"I": 0, "II": 2, "III": 3, "IV": 5, "V": 7, "VI": 8, "VII": 10}


def check_minor_reference(minor_reference: str) -> str:
    """``minor_reference`` if it is one of :data:`MINOR_REFERENCES`; a ``ValueError`` naming them otherwise."""
    if minor_reference not in MINOR_REFERENCES:
        raise ValueError(
            f"minor_reference must be one of {MINOR_REFERENCES}, not {minor_reference!r}"
        )
    return minor_reference


_ROMAN_RE = re.compile(
    r"(?P<acc>[b#]?)(?P<num>VII|VI|IV|V|III|II|I|vii|vi|iv|v|iii|ii|i)"
    r"(?P<q>°|o|ø|\+|sus[24]?)?(?P<sev>maj7|M7|Δ7?|7|9|11|13|6|add9)?(?P<tail>sus[24]?)?"
)


def is_roman(token: str) -> bool:
    """Whether ``token`` is a Roman-numeral chord as :func:`parse_roman` reads them."""
    return _ROMAN_RE.fullmatch(token) is not None


def parse_roman(
    token: str, *, minor: bool = False, minor_reference: str = DEFAULT_MINOR_REFERENCE
) -> Parts | None:
    """``(degree, triad index, seventh index)`` of a Roman numeral; None if it is not one.

    The degree is semitones above the tonic. Case gives major or minor; ``°7`` is a
    diminished seventh chord, ``ø`` and ``ø7`` a half-diminished one. With ``minor=True`` and
    ``minor_reference="relative"`` the numeral is read on the natural-minor scale (``VI`` is
    8 semitones up); otherwise on the major scale.
    """
    check_minor_reference(minor_reference)
    m = _ROMAN_RE.fullmatch(token)
    if m is None:
        return None
    num = m["num"]
    steps = _DEGREE_RELATIVE if (minor and minor_reference == "relative") else _DEGREE
    degree = (steps[num.upper()] + {"b": -1, "#": 1, "": 0}[m["acc"]]) % 12
    q, sev, tail = m["q"], m["sev"], m["tail"]
    if q and tail:  # one suspension at most
        return None
    if q in ("°", "o", "ø") and sev in ("9", "11", "13", "6", "add9"):
        return None  # no diminished sixth or ninth chords here
    if (q or tail or "").startswith("sus"):
        triad = TRIADS.index("open")
    elif q == "+":
        triad = TRIADS.index("augmented")
    elif q in ("°", "o", "ø"):
        triad = TRIADS.index("diminished")
    else:
        triad = TRIADS.index("minor" if num.islower() else "major")
    if sev in ("maj7", "M7", "Δ7", "Δ"):
        seventh = SEVENTHS.index("maj7")
    elif sev in ("7", "9", "11", "13") or q == "ø":
        seventh = SEVENTHS.index("dim7" if q in ("°", "o") and sev == "7" else "7")
    else:  # a sixth or an added ninth is ignored, as chord_parts ignores it
        seventh = 0
    return degree, triad, seventh


def roman_from_parts(
    parts: Parts,
    *,
    level: str = DEFAULT_LEVEL,
    minor: bool = False,
    minor_reference: str = DEFAULT_MINOR_REFERENCE,
) -> str:
    """The Roman numeral for ``(degree, triad, seventh)`` (degree = semitones above the tonic).

    ``minor`` says the key is minor; it matters only with ``minor_reference="relative"``.
    """
    check_level(level)
    check_minor_reference(minor_reference)
    degree, triad, seventh = parts
    if level == "root":
        triad = seventh = 0
    elif level == "triads":
        seventh = 0
    table = NUMERALS_RELATIVE if (minor and minor_reference == "relative") else NUMERALS
    name, kind, sev = table[degree % 12], TRIADS[triad], SEVENTHS[seventh]
    if kind == "minor":
        name = name.lower()
    if kind == "diminished":
        name = name.lower()
        if sev == "7":
            return name + "ø7"
        return name + ("°7" if sev == "dim7" else "°")
    if kind == "augmented":
        name += "+"
    elif kind == "open":
        name += "sus"
    return name + sev


def to_roman(
    symbol: str,
    key: Key,
    *,
    level: str = DEFAULT_LEVEL,
    dialect: str | Dialect = "default",
    minor_reference: str = DISPLAY_MINOR_REFERENCE,
) -> str | None:
    """The Roman numeral of ``symbol`` in ``key``; None if ``symbol`` is not a chord.

    ``minor_reference`` (see the module docstring) only changes what a *minor* ``key`` reads.
    """
    parts = chord_parts(symbol, dialect=dialect)
    if parts is None:
        return None
    root, triad, seventh = parts
    return roman_from_parts(
        ((root - key.tonic) % 12, triad, seventh),
        level=level,
        minor=key.minor,
        minor_reference=minor_reference,
    )


def to_roman_sequence(
    symbols: Iterable[str],
    *,
    key: Key | None = None,
    level: str = DEFAULT_LEVEL,
    dialect: str | Dialect = "default",
    minor_reference: str = DISPLAY_MINOR_REFERENCE,
) -> list[str | None]:
    """Roman numerals of a chord sequence in ``key`` (estimated from the sequence when None)."""
    symbols = list(symbols)
    if key is None:
        key = estimate_key(symbols, dialect=dialect)
    if key is None:
        return [None] * len(symbols)
    return [
        to_roman(s, key, level=level, dialect=dialect, minor_reference=minor_reference)
        for s in symbols
    ]
