"""Behaviour of the query language, the matching defaults and the n-gram counts."""

import pytest
from chordsym import Key

from chordseq import QueryError, find, ngrams, parse_query, to_roman_sequence

SEQ = ["Am", "E7", "F", "C", "G", "Am", "E", "F"]


def spans(query, seq=SEQ, **kw):
    return [(m.start, m.stop) for m in find(query, seq, **kw)]


def test_triads_level_matches_sevenths_and_tetrads_does_not():
    assert spans("Am E F") == [(0, 3), (5, 8)]
    assert spans("Am E F", level="tetrads") == [(5, 8)]
    assert spans("Am E7 F", level="tetrads") == [(0, 3)]


def test_root_level_ignores_quality():
    assert spans("A E F", level="root") == [(0, 3), (5, 8)]


def test_transposition_invariance_and_literal_mode():
    assert [m.transposition for m in find("Dm A Bb", SEQ)] == [7, 7]
    assert spans("Dm A Bb", transposition_invariant=False) == []
    assert spans("Am E F", transposition_invariant=False) == [(0, 3), (5, 8)]


def test_wildcard_optional_and_alternatives():
    assert spans("Am . C") == []  # E7 F is two chords
    assert spans("Am . F") == [(0, 3), (5, 8)]
    assert spans("Am * C") == [(0, 4)]
    assert spans("Am E7? F") == [(0, 3), (5, 8)]
    assert spans("Am E|E7 F", level="tetrads") == [(0, 3), (5, 8)]


def test_repeats_collapse_but_spans_cover_originals():
    seq = ["C", "C", "G", "G", "G", "Am"]
    assert spans("C G Am", seq) == [(0, 6)]
    assert spans("C G Am", seq, collapse=False) == []


def test_non_chords_break_matches():
    seq = ["C", "<verse_2>", "G"]
    assert spans("C G", seq) == []
    assert spans("C . G", seq) == []


def test_roman_query_and_key():
    seq = ["Dm", "Bb", "F", "C"]
    assert spans("vi IV I V", seq) == [(0, 4)]
    assert spans("vi IV I V", seq, transposition_invariant=False, key=Key(5)) == [
        (0, 4)
    ]
    assert spans("vi IV I V", seq, transposition_invariant=False, key=Key(0)) == []
    with pytest.raises(ValueError, match="key"):
        find("vi IV", seq, transposition_invariant=False)


def test_payloads_ride_along():
    (m,) = find("Am E F", [("Am", 1), ("E7", 2), ("F", 3), ("C", 4)])
    assert m.payloads == (1, 2, 3) and m.symbols == ("Am", "E7", "F")


def test_bad_queries_are_refused_with_a_hint():
    with pytest.raises(QueryError, match="E\\|E7"):
        parse_query("Am E(7) F")
    with pytest.raises(QueryError, match="mixes"):
        parse_query("Am IV")
    with pytest.raises(QueryError, match="neither"):
        parse_query("Am Zz")
    with pytest.raises(QueryError):
        parse_query(". *")


def test_dialect_for_sequences():
    assert spans("Am F", ["Amin", "F"], dialect="chordonomicon") == [(0, 2)]


def test_ngram_levels_and_relativity():
    seq = ["C", "G7", "Am", "F"]
    assert ngrams([seq], 2, level="tetrads")[("I", "V7")] == 1
    assert ngrams([seq], 2)[("I", "V")] == 1
    assert ngrams([seq], 2, relative_to="first")[("I", "V")] == 1
    assert (
        ngrams([seq], 2, relative_to=None)[("G7", "Am")] == 0
    )  # triads level drops the 7
    assert ngrams([seq], 2, relative_to=None)[("G", "Am")] == 1


def test_ngram_sizes_and_pooling():
    seqs = [["C", "G", "Am", "F"], ["D", "A", "Bm", "G"]]
    pooled = ngrams(seqs, (2, 3, 4))
    assert pooled[("I", "V", "vi", "IV")] == 2
    assert sum(len(c) > 0 for c in ngrams(seqs, 2, per_sequence=True)) == 2


def test_to_roman_sequence():
    assert to_roman_sequence(["G", "D", "Em", "C", "G"]) == ["I", "V", "vi", "IV", "I"]
    assert to_roman_sequence(["Em", "N", "G"], key=Key(7)) == ["vi", None, "I"]


def test_minor_reference_relative_reads_a_minor_key_on_its_own_scale():
    am = Key(9, minor=True)
    chords = ["Am", "Dm", "Em", "F", "C", "G", "E", "Bdim"]
    assert to_roman_sequence(chords, key=am, minor_reference="parallel") == [
        "i",
        "iv",
        "v",
        "bVI",
        "bIII",
        "bVII",
        "V",
        "ii°",
    ]
    assert to_roman_sequence(chords, key=am, minor_reference="relative") == [
        "i",
        "iv",
        "v",
        "VI",
        "III",
        "VII",
        "V",
        "ii°",
    ]
    # a major key is unaffected
    assert to_roman_sequence(
        ["C", "Ab", "Bb"], key=Key(0), minor_reference="relative"
    ) == ["I", "bVI", "bVII"]


def test_minor_reference_round_trips_and_validates():
    import pytest
    from chordseq.roman import NUMERALS_RELATIVE, parse_roman, roman_from_parts

    for degree in range(12):
        for triad in (0, 1):
            tok = roman_from_parts(
                (degree, triad, 0), minor=True, minor_reference="relative"
            )
            assert parse_roman(tok, minor=True, minor_reference="relative") == (
                degree,
                triad,
                0,
            ), tok
    assert len(set(NUMERALS_RELATIVE)) == 12
    with pytest.raises(ValueError, match="minor_reference"):
        to_roman_sequence(["Am"], key=Key(9, minor=True), minor_reference="nope")


def test_ngrams_minor_reference():
    seq = ["Am", "F", "C", "G"] * 3
    c = ngrams([seq], 2, key=Key(9, minor=True), minor_reference="relative")
    assert ("i", "VI") in c and ("VI", "III") in c


@pytest.mark.parametrize(
    "numeral, same_as",
    [
        ("ii9", "ii7"),
        ("V13", "V7"),
        ("V11", "V7"),
        ("I6", "I"),
        ("vi6", "vi"),
        ("Iadd9", "I"),
        ("Vsus4", "Vsus"),
        ("Vsus2", "Vsus"),
        ("V7sus4", "V7sus"),
        ("IΔ7", "Imaj7"),
        ("IΔ", "Imaj7"),
    ],
)
def test_roman_extensions_fold_onto_the_triad_and_seventh(numeral, same_as):
    from chordseq import parse_roman

    assert parse_roman(numeral) == parse_roman(same_as) is not None


def test_roman_extensions_not_read():
    from chordseq import parse_roman

    for numeral in ("vii°9", "vii°6", "Vsus4sus2", "V7sus4sus4", "I69"):
        assert parse_roman(numeral) is None


def test_queries_take_roman_extensions():
    seq = ["Dm9", "G13", "Cmaj7", "Am7", "Dm7", "G7", "C6"]
    assert spans("ii9 V13 Imaj7", seq, level="tetrads") == [(0, 3)]
    assert spans("ii V I", seq) == [(0, 3), (4, 7)]
    assert spans("I6", ["C6", "Am"]) == [(0, 1)]


def test_repeats_in_the_query_collapse_like_those_of_the_sequence():
    seq = ["C", "C7", "F"]
    assert spans("C C7 F", seq) == [(0, 3)]
    assert spans("C C7 F", ["C", "F"]) == [(0, 2)]
    assert spans("I I7 IV", ["G", "G7", "C"]) == [(0, 3)]
    assert spans("C Cm F", ["C", "Cm", "F"], level="root") == [(0, 3)]
    assert spans("C C|C7 C7 F", seq) == [(0, 3)]
    # not the same chord at this level, or repeats kept: every chord is asked for
    assert spans("C C7 F", ["C", "F"], level="tetrads") == []
    assert spans("C C7 F", ["C", "F"], collapse=False) == []
    assert spans("C C7 F", seq, collapse=False) == [(0, 3)]


def test_repeats_next_to_optional_items():
    assert spans("C C7? F", ["C", "C7", "F"]) == [(0, 3)]
    assert spans("C7? C F", ["C", "F"]) == [(0, 2)]
    assert spans("C* C F", ["C", "F"]) == [(0, 2)]
    # these never were repeats of one chord
    assert spans("C . F", ["C", "F"]) == []
    assert spans("C|G C|G F", ["C", "G", "F"]) == [(0, 3)]
    assert spans("C G C F", ["C", "G", "C", "F"]) == [(0, 4)]


def test_a_minor_key_is_shown_the_classical_way_by_default():
    from chordseq import to_roman

    am = Key(9, minor=True)
    chords = ["Am", "F", "C", "G"]
    assert to_roman_sequence(chords, key=am) == ["i", "VI", "III", "VII"]
    assert [to_roman(c, am) for c in chords] == ["i", "VI", "III", "VII"]
    assert to_roman_sequence(chords, key=Key(0)) == ["vi", "IV", "I", "V"]


def test_parsing_queries_and_ngram_keys_read_the_major_scale_by_default():
    from chordseq import parse_roman, to_roman
    from chordseq.roman import roman_from_parts

    assert roman_from_parts((8, 0, 0), minor=True) == "bVI"
    am = Key(9, minor=True)
    chords = ["Am", "F", "C", "G"]
    assert parse_roman("VI", minor=True) == parse_roman("VI") == (9, 0, 0)
    assert ngrams([chords], 4, key=am) == {("i", "bVI", "bIII", "bVII"): 1}
    parallel = " ".join(to_roman(c, am, minor_reference="parallel") for c in chords)
    assert parallel == "i bVI bIII bVII"
    assert spans(parallel, chords) == [(0, 4)]
    assert spans("i VI III VII", chords) == []
