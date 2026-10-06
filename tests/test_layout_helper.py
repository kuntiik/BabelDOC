"""Tests for get_char_unicode_string space synthesis.

PDFs often encode inter-word spaces as positioning gaps or line breaks
rather than explicit space characters. get_char_unicode_string synthesizes
them from geometry. The translate-input path interleaves placeholder
*strings* (rich-text style tags, formula placeholders) between PdfCharacter
items; the gap check must look across those strings, otherwise words on
both sides of a placeholder boundary get joined ("tervezett</style>kerítés").
"""

from babeldoc.format.pdf.document_il.il_version_1 import Box
from babeldoc.format.pdf.document_il.il_version_1 import PdfCharacter
from babeldoc.format.pdf.document_il.utils.layout_helper import (
    get_char_unicode_string,
)


_next_id = iter(range(1, 10_000))


def _char(c: str, x: float, y: float = 100.0, width: float = 10.0) -> PdfCharacter:
    return PdfCharacter(
        char_unicode=c,
        box=Box(x=x, y=y, x2=x + width, y2=y + 12.0),
        # is_newline ignores chars without an id (formula heuristic)
        pdf_character_id=next(_next_id),
    )


def _word(text: str, x: float, y: float = 100.0) -> list[PdfCharacter]:
    return [_char(c, x + i * 10.0, y) for i, c in enumerate(text)]


def test_adjacent_chars_no_space() -> None:
    chars = _word("ab", 0)
    assert get_char_unicode_string(chars) == "ab"


def test_gap_inserts_space() -> None:
    # 30pt gap between words, 10pt char advance
    chars = _word("ab", 0) + _word("cd", 50)
    assert get_char_unicode_string(chars) == "ab cd"


def test_newline_inserts_space() -> None:
    # second word on the next line (lower y, starts at left margin)
    chars = _word("ab", 0, y=100) + _word("cd", 0, y=80)
    assert get_char_unicode_string(chars) == "ab cd"


def test_gap_across_placeholder_string_inserts_space() -> None:
    # style placeholder string sits exactly on the word gap
    chars = _word("ab", 0) + ["<style id='1'>"] + _word("cd", 50)
    assert get_char_unicode_string(chars) == "ab <style id='1'>cd"


def test_newline_across_placeholder_string_inserts_space() -> None:
    # line break at a styled-run boundary: "tervezett</style>\nkerítés"
    chars = (
        _word("ab", 100, y=100) + ["</style>"] + _word("cd", 0, y=80)
    )
    assert get_char_unicode_string(chars) == "ab </style>cd"


def test_no_double_space_with_explicit_space_char() -> None:
    chars = _word("ab", 0) + [_char(" ", 20)] + ["<s>"] + _word("cd", 50)
    result = get_char_unicode_string(chars)
    assert "  " not in result
    assert result == "ab <s>cd"


def test_trailing_placeholder_no_space() -> None:
    chars = _word("ab", 0) + ["</style>"]
    assert get_char_unicode_string(chars) == "ab</style>"


def test_formula_placeholder_measures_to_formula_not_past_it() -> None:
    # "0,1 μm" where "1 μ" is detected as a formula: the comma touches the
    # formula, so no space may be synthesized between them. Measuring past
    # the placeholder to "m" spanned the formula's width and produced "0, ".
    from babeldoc.format.pdf.document_il.midend.il_translator import _FormulaToken

    zero, comma = _char("0", 0), _char(",", 10)
    formula = [_char("1", 20), _char(" ", 30), _char("μ", 40)]
    m = _char("m", 50)
    chars = [zero, comma, _FormulaToken("{v1}", formula), m]
    assert get_char_unicode_string(chars) == "0,{v1}m"


def test_formula_placeholder_after_word_gap_keeps_space() -> None:
    from babeldoc.format.pdf.document_il.midend.il_translator import _FormulaToken

    word = _word("de", 0)
    formula = [_char("x", 50)]  # 30pt gap before the formula
    chars = [*word, _FormulaToken("{v1}", formula)]
    assert get_char_unicode_string(chars) == "de {v1}"
