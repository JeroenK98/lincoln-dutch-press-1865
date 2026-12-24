"""Unit tests for cer.py. Run with:  pytest"""
import pytest

from cer import alto_lines, edits, join_words, key, measure, normalise, rates


def alto(tmp_path, *lines):
    """A tiny ALTO file; every line is (baseline y, left, right, text)."""
    body = ''.join(f'<TextLine BASELINE="{l} {y} {r} {y}"><String CONTENT="{t}"/></TextLine>'
                   for y, l, r, t in lines)
    path = tmp_path / 'page.xml'
    path.write_text(f'<alto xmlns="http://www.loc.gov/standards/alto/ns-v4#">{body}</alto>',
                    encoding='utf-8')
    return path


@pytest.mark.parametrize('a, b, distance', [
    ('jet', 'yet', 1), ('colour', 'color', 1), ('kitten', 'sitting', 3),
    ('', 'abc', 3), ('abc', '', 3), ('Goud', 'Goud', 0)])
def test_edit_distance(a, b, distance):
    assert len(edits(a, b)) == distance


def test_edits_say_what_was_misread():
    assert edits('een', 'cen') == [('e', 'c', 0)]
    assert edits('51½', '511') == [('½', '1', 2)]


def test_decomposed_accents_and_line_end_signs_are_no_errors():
    assert normalise(['e\u0301e\u0301n  Was¬']) == 'één Was-'


def test_broken_words_are_joined():
    assert join_words('ge- pleegd te Nieuw- York') == 'gepleegd te Nieuw-York'
    assert join_words('in- en uitvoer, Goud-agio 515- Wegens') == 'in- en uitvoer, Goud-agio 515- Wegens'


def test_lines_are_read_from_top_to_bottom(tmp_path):
    path = alto(tmp_path, (60, 0, 90, 'drie'), (20, 0, 90, 'een'), (40, 0, 90, 'twee'))
    assert alto_lines(path) == ['een', 'twee', 'drie']


def test_pieces_of_one_line_are_read_from_left_to_right(tmp_path):
    path = alto(tmp_path, (20, 50, 90, 'April'), (22, 0, 45, '15'),
                (42, 0, 90, 'twee'), (62, 0, 90, 'drie'), (82, 0, 90, 'vier'))
    assert alto_lines(path) == ['15 April', 'twee', 'drie', 'vier']


def test_rates_divide_by_the_ground_truth():
    counts, _, _ = measure(['de beurs is'], ['de bcurs'])     # 1 wrong, 3 missed, of 11
    assert (counts['substituted'], counts['missed'], counts['added']) == (1, 3, 0)
    assert rates(counts) == (4 / 11, 4 / 11, 2 / 3)


def test_file_names_match(tmp_path):
    names = ['NRC_27-04_gt.txt', 'NRC_27-04.xml', 'NRC 27_04.xml']
    assert {key(tmp_path / n) for n in names} == {'nrc_27_04'}
