"""Error rates for the Lincoln edition: every transcription route against the ground truth.

Each folder in ocr/ is one route (a "source"): eScriptorium's raw ALTO export, Delpher's
own OCR, the Claude draft from before it was checked. Every file in it is compared with the
ground-truth text of the same name.

Run:  python cer.py          (Python 3.9 or later, nothing to install)

Writes  cer_results.csv   one row per source and text, plus totals
        cer_errors.csv    every single difference, with its context

How a text is prepared, the same for ground truth and OCR:
  1. Unicode NFC; "¬" and the soft hyphen become "-"; curly quotes become straight ones.
  2. ALTO lines are sorted by the height of their baseline; pieces of one line, left to right.
  3. Line breaks and runs of spaces become one space.
  4. ",," counts as the single character "„"; a space after an opening quotation mark or
     before : ; ! ? is ignored. "»" and "„" stay different characters.
Capitals and punctuation count. Two character error rates follow:
  CER         keeps the hyphen of a word broken over two lines ("ge- pleegd").
  CER joined  first joins such words ("gepleegd"). Use this one to compare with Delpher,
              whose text may not keep the line breaks. WER is computed on this version too.
"""
import csv
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from statistics import median

# --- Settings ---------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
OCR = HERE / 'ocr'
# Folders with *_gt.txt files: part 1 (27 April) and part 2 (29 April).
GROUND_TRUTH = [HERE.parent / 'Scans' / 'Flash' / 'Delpher pages' / 'Flash_ground_truth',
                HERE.parent / 'Scans' / 'Core' / 'Core_ground_truth']
# Texts whose ground truth was checked line by line against the scan by Jeroen.
# Flash: 18 December 2026, no corrections needed. Reports of 29 and 30 April: OCR corrected by
# him in eScriptorium, 23-24 December 2026. Add a text here only after checking it.
CHECKED = {'algemeen_handelsblad_27_04', 'dagblad_zh_sgravenhage_27_04',
           'nederlandsche_staatscourant_27_04', 'nrc_27_04', 'rc_27_04',
           'nederlandsche_staatscourant_29_04_1', 'nederlandsche_staatscourant_29_04_2',
           'hc_1', 'hc_2', 'bredasche_courant_30_04_1', 'bredasche_courant_30_04_2'}
# Texts where the segmentation failed: there is a second total without them.
SEGMENTATION_FAILED = {'nederlandsche_staatscourant_27_04'}

CHARACTERS = str.maketrans({'¬': '-', '\u00ad': '-', '’': "'", '‘': "'", '“': '"', '”': '"'})


# --- 1. Reading -------------------------------------------------------------------
def key(path):
    """The name both files share: 'NRC_27-04_gt.txt' and 'NRC_27-04.xml' -> 'nrc_27_04'."""
    return re.sub(r'[\s_-]+', '_', re.sub(r'_gt$', '', path.stem)).lower()


def alto_lines(path):
    """The lines of an ALTO file in reading order, whatever order they were exported in."""
    pieces = []                                              # (baseline y, left, right, text)
    for line in ET.parse(path).getroot().findall('.//{*}TextLine'):
        text = ' '.join(s.get('CONTENT', '') for s in line.findall('.//{*}String')).strip()
        if not text:
            continue
        numbers = [float(n) for n in re.findall(r'[\d.]+', line.get('BASELINE') or '')]
        if len(numbers) >= 4:
            xs, ys = numbers[0::2], numbers[1::2]
            pieces.append((sum(ys) / len(ys), min(xs), max(xs), text))
        else:                                                # no baseline: use the box
            left, top, width, height = (float(line.get(a) or 0)
                                        for a in ('HPOS', 'VPOS', 'WIDTH', 'HEIGHT'))
            pieces.append((top + height, left, left + width, text))
    pieces.sort()

    # Two pieces are one printed line if they are less than half a line apart in height
    # and do not overlap from left to right.
    gaps = [b[0] - a[0] for a, b in zip(pieces, pieces[1:])]
    half_line = median(gaps) / 2 if gaps else 0
    rows = []
    for piece in pieces:
        if (rows and piece[0] - rows[-1][0][0] < half_line
                and all(piece[1] >= p[2] or piece[2] <= p[1] for p in rows[-1])):
            rows[-1].append(piece)
        else:
            rows.append([piece])
    return [' '.join(p[3] for p in sorted(row, key=lambda p: p[1])) for row in rows]


def read_lines(path):
    """The non-empty lines of a .txt or ALTO .xml file."""
    if path.suffix.lower() == '.xml':
        return alto_lines(path)
    return [line for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]


def files_by_key(folder, suffixes):
    """{'nrc_27_04': path, ...}; METS.xml is the export's table of contents, not a text."""
    found = {}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() in suffixes and path.name.lower() != 'mets.xml':
            if key(path) in found:
                sys.exit(f'Two files for the same text: {found[key(path)].name} and {path.name} in {folder}')
            found[key(path)] = path
    return found


# --- 2. Preparing the text ----------------------------------------------------------
def normalise(lines):
    text = unicodedata.normalize('NFC', ' '.join(lines)).translate(CHARACTERS)
    text = ' '.join(text.split()).replace(',,', '„')
    text = re.sub(r'([„»]) ', r'\1', text)                   # '» Sherman' -> '»Sherman'
    text = re.sub(r' ([:;!?])', r'\1', text)                 # 'behelst :' -> 'behelst:'
    return re.sub(r':([„»])', r': \1', text)                 # 'uit:„Sic' -> 'uit: „Sic'


def join_words(text):
    """'ge- pleegd' -> 'gepleegd', 'Nieuw- York' -> 'Nieuw-York'; 'in- en uitvoer' stays."""
    text = re.sub(r'(?<=[^\W\d_])- (?!(?:en|of)\b)(?=[a-zà-ÿ])', '', text)
    return re.sub(r'(?<=[^\W\d_])- (?=[A-ZÀ-Þ])', '-', text)


# --- 3. Comparing -------------------------------------------------------------------
def edits(truth, ocr):
    """The cheapest way from truth to ocr (Levenshtein, week 6), step by step:
    a list of (truth item, ocr item, position in truth); '' marks an insertion or a deletion.
    Works on strings (characters) and on lists (words)."""
    table = [list(range(len(ocr) + 1))]
    for i, t in enumerate(truth, 1):
        row = [i]
        for j, o in enumerate(ocr, 1):
            row.append(min(table[-1][j - 1] + (t != o), table[-1][j] + 1, row[-1] + 1))
        table.append(row)
    steps, i, j = [], len(truth), len(ocr)
    while i or j:                                            # walk back through the table
        if i and j and table[i][j] == table[i - 1][j - 1] + (truth[i - 1] != ocr[j - 1]):
            i, j = i - 1, j - 1
            if truth[i] != ocr[j]:
                steps.append((truth[i], ocr[j], i))
        elif i and table[i][j] == table[i - 1][j] + 1:
            i -= 1
            steps.append((truth[i], '', i))
        else:
            j -= 1
            steps.append(('', ocr[j], i))
    return steps[::-1]


def measure(truth_lines, ocr_lines):
    """The counts for one text. Rates are made later, so that totals add up correctly."""
    truth, ocr = normalise(truth_lines), normalise(ocr_lines)
    if not truth:
        raise ValueError('the ground truth is empty')
    steps = edits(truth, ocr)
    truth_joined, ocr_joined = join_words(truth), join_words(ocr)
    counts = Counter({
        'characters': len(truth),
        'edits': len(steps),
        'substituted': sum(1 for t, o, _ in steps if t and o),
        'missed': sum(1 for t, o, _ in steps if not o),
        'added': sum(1 for t, o, _ in steps if not t),
        'characters_joined': len(truth_joined),
        'edits_joined': len(edits(truth_joined, ocr_joined)),
        'words': len(truth_joined.split()),
        'word_edits': len(edits(truth_joined.split(), ocr_joined.split())),
    })
    return counts, steps, truth


def rates(c):
    return (c['edits'] / c['characters'], c['edits_joined'] / c['characters_joined'],
            c['word_edits'] / c['words'])


# --- 4. Reporting -------------------------------------------------------------------
COLUMNS = ['characters', 'edits', 'substituted', 'missed', 'added']


def main():
    sys.stdout.reconfigure(encoding='utf-8')                 # '½' on a Windows terminal
    truths = {}
    for folder in GROUND_TRUTH:
        found = files_by_key(folder, {'.txt'})
        truths.update({k: read_lines(p) for k, p in found.items()})
        for k, p in found.items():                           # the .txt is what counts
            alto = p.with_suffix('.xml')
            if alto.exists() and normalise(read_lines(alto)) != normalise(truths[k]):
                print(f'WARNING: {alto.name} and {p.name} differ; the .txt is used.')

    unchecked = sorted(truths.keys() - CHECKED)
    if unchecked:
        print('WARNING: ground truth not marked as checked against the scan: '
              + ', '.join(unchecked) + '.\nDo not report error rates for these yet.')

    results, errors = [], []
    for source in sorted(p for p in OCR.iterdir() if p.is_dir()):
        files = files_by_key(source, {'.txt', '.xml'})
        for k in sorted(files.keys() - truths.keys()):
            print(f'WARNING: no ground truth for {source.name}/{files[k].name}; skipped.')
        if not files.keys() & truths.keys():
            print(f'{source.name}: no texts to compare yet.\n')
            continue

        per_text, confusions = {}, Counter()
        for k in sorted(truths):
            if k not in files:
                print(f'WARNING: {source.name} has no file for {k}; not in its totals.')
                continue
            per_text[k], steps, truth = measure(truths[k], read_lines(files[k]))
            for t, o, i in steps:
                confusions[t, o] += 1
                errors.append([source.name, k, t, o, truth[max(0, i - 15):i + 16]])

        rows = list(per_text.items())
        rows.append(('TOTAL', sum(per_text.values(), Counter())))
        kept = [c for k, c in per_text.items() if k not in SEGMENTATION_FAILED]
        if 0 < len(kept) < len(per_text):
            rows.append(('TOTAL without failed segmentation', sum(kept, Counter())))

        print(f'{source.name}\n{"":36}{"CER":>8}{"joined":>8}{"WER":>8}'
              + ''.join(f'{c:>12}' for c in COLUMNS))
        for name, c in rows:
            print(f'{name:36}' + ''.join(f'{r:8.1%}' for r in rates(c))
                  + ''.join(f'{c[column]:12}' for column in COLUMNS))
            results.append([source.name, name, *(f'{r:.4f}' for r in rates(c)),
                            *(c[column] for column in COLUMNS)])
        swaps = [(pair, n) for pair, n in confusions.most_common() if all(pair)][:8]
        if swaps:
            print('most frequent misreadings: '
                  + ', '.join(f'{t}→{o} ({n})' for (t, o), n in swaps))
        print()

    for filename, header, rows in (
            ('cer_results.csv', ['source', 'text', 'cer', 'cer_joined', 'wer', *COLUMNS], results),
            ('cer_errors.csv', ['source', 'text', 'ground_truth', 'ocr', 'context'], errors)):
        with open(HERE / filename, 'w', encoding='utf-8-sig', newline='') as f:   # -sig: for Excel
            csv.writer(f).writerows([header, *rows])


if __name__ == '__main__':
    main()
