"""Alignment detection from a paragraph's source line edges."""

from babeldoc.format.pdf.document_il.midend.paragraph_finder import _detect_alignment

EPS = 6.0  # 0.6 em at 10pt


def test_justified_body_lines_share_both_edges() -> None:
    edges = [(72, 520), (72, 520.4), (72, 519.8), (72, 300)]
    assert _detect_alignment(edges, EPS) == "justify"


def test_first_line_indent_still_justified() -> None:
    edges = [(90, 520), (72, 520), (72, 520), (72, 410)]
    assert _detect_alignment(edges, EPS) == "justify"


def test_ragged_right_is_left() -> None:
    edges = [(72, 505), (72, 470), (72, 512), (72, 300)]
    assert _detect_alignment(edges, EPS) == "left"


def test_two_line_paragraph_is_never_called_justified() -> None:
    # The first line of any wrapped paragraph ends at the widest point.
    assert _detect_alignment([(72, 520), (72, 400)], EPS) == "left"


def test_centred_lines() -> None:
    edges = [(150, 450), (180, 420), (200, 400)]
    assert _detect_alignment(edges, EPS) == "center"


def test_right_aligned_lines() -> None:
    edges = [(300, 520), (250, 520), (400, 520)]
    assert _detect_alignment(edges, EPS) == "right"
