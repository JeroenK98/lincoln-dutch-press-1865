"""ALTO (eScriptorium) to a TEI skeleton: the material layer only.

For every document: data/SIGLUM/SIGLUM.xml with header, zones and one <lb/> per line.
The text comes from the corrected *_gt.txt files, the coordinates from the ALTO files. Plus its images as SIGLUM_1.jpg, SIGLUM_2.jpg. Head, paragraphs, <s n>, names, notes and
hyphens are added by hand afterwards. An existing SIGLUM.xml is never overwritten.

Run:  python alto_to_tei.py
"""
import shutil
from pathlib import Path
from lxml import etree
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / 'data'
SCHEMA = HERE / 'schema/tei_all.rng'      # TEI P5, from tei-c.org
CORE = HERE / 'Scans/Core'
FLASH = HERE / 'Scans/Flash/Delpher pages'
CT = CORE / 'Core_ground_truth'
CC, FG, LG = CORE / 'Core_corrected', FLASH / 'Flash_ground_truth', FLASH / 'Leader_ground_truth'

# siglum: (newspaper, date, language, [(ALTO file, image), ...]).  Check sigla and dates.
DOCS = {
    'SC1': ('Nederlandsche Staatscourant', '1865-04-27', 'nl', [(FG / 'Nederlandsche_Staatscourant_27_04_gt.xml', FLASH / 'Nederlandsche Staatscourant 27_04.jpg')]),
    'RC': ('Rotterdamsche Courant', '1865-04-27', 'nl', [(FG / 'RC_27-04_gt.xml', FLASH / 'RC_27-04.jpg')]),
    'AH': ('Algemeen Handelsblad', '1865-04-27', 'nl', [(FG / 'Algemeen_Handelsblad_27-04_gt.xml', FLASH / 'Algemeen Handelsblad 27-04.jpg')]),
    'NRC': ('Nieuwe Rotterdamsche Courant', '1865-04-27', 'nl', [(FG / 'NRC_27-04_gt.xml', FLASH / 'NRC_27-04.jpg')]),
    'DZH': ("Dagblad van Zuidholland en 's Gravenhage", '1865-04-27', 'nl', [(FG / 'Dagblad_ZH_Sgravenhage_27-04_gt.xml', FLASH / 'Dagblad_ZH_Sgravenhage 27-04.jpg')]),
    'SC2': ('Nederlandsche Staatscourant', '1865-04-29', 'nl', [(CC / f'Nederlandsche Staatscourant 29_04_{i}.xml', CORE / f'Nederlandsche Staatscourant 29_04_{i}.jpg') for i in (1, 2)]),
    'BC': ('Bredasche Courant', '1865-04-30', 'nl', [(CC / f'Bredasche_Courant_30_04_{i}.xml', CORE / f'Bredasche_Courant_30_04_{i}.jpg') for i in (1, 2)]),
    'HC': ('Opregte Haarlemsche Courant', '1865-04-29', 'nl', [(CC / f'HC_{i}.xml', CORE / f'HC_{i}.jpg') for i in (1, 2)]),
    'TL': ('The Leader (Melbourne)', '1865-07-01', 'en', [(LG / f'Reuters_Telegram_{i}_gt.xml', FLASH / f'Reuters_Telegram_{i}.jpg') for i in (1, 2, 3)]),
}

NS = 'http://www.tei-c.org/ns/1.0'
T = '{' + NS + '}'
XML = '{http://www.w3.org/XML/1998/namespace}'
MODEL = ('href="https://vault.tei-c.org/P5/current/xml/tei/custom/schema/relaxng/tei_all.rng" '
         'schematypens="http://relaxng.org/ns/structure/1.0" type="application/xml"')


def sub(parent, tag, text=None, **attributes):
    el = etree.SubElement(parent, T + tag, **attributes)
    el.text = text
    return el


def zone_points(line):
    """ALTO writes 'x y x y', TEI wants 'x,y x,y'."""
    numbers = line.find('.//{*}Polygon').get('POINTS').replace(',', ' ').split()
    return ' '.join(f'{x},{y}' for x, y in zip(numbers[::2], numbers[1::2]))


def corrected_text(alto):
    """The lines of the *_gt.txt that belongs to this ALTO file."""
    if alto.parent == CC:
        txt = CT / (alto.stem.replace(' ', '_') + '_gt.txt')
    else:
        txt = alto.with_suffix('.txt')
    return [l.strip() for l in txt.read_text(encoding='utf-8').splitlines() if l.strip()]


def skeleton(siglum, paper, date, lang, pages):
    tei = etree.Element(T + 'TEI', nsmap={None: NS})
    desc = sub(sub(tei, 'teiHeader'), 'fileDesc')
    sub(sub(desc, 'titleStmt'), 'title', f'Tegenstrijdige lezingen, witness {siglum}')
    sub(sub(desc, 'publicationStmt'), 'p', 'Text as Data, University of Antwerp, 2026.')
    bibl = sub(sub(desc, 'sourceDesc'), 'bibl')
    sub(bibl, 'title', paper, level='j').tail = ', '
    sub(bibl, 'date', date or 'to fill in', **({'when': date} if date else {})).tail = '.'

    facsimile = sub(tei, 'facsimile')
    text = sub(tei, 'text')
    text.set(XML + 'lang', lang)
    body = sub(text, 'body')
    p = None
    n = 0
    for page_n, (alto, image) in enumerate(pages, start=1):
        page_id = f'{siglum}_{page_n}'
        tree = etree.parse(str(alto))
        width, height = Image.open(image).size
        page = tree.find('.//{*}Page')
        if (page.get('WIDTH'), page.get('HEIGHT')) != (str(width), str(height)):
            print(f'  {page_id}: image and ALTO differ in size, zones may be off')
        surface = sub(facsimile, 'surface', ulx='0', uly='0', lrx=str(width), lry=str(height))
        surface.set(XML + 'id', page_id)
        sub(surface, 'graphic', url=page_id + '.jpg')
        pb = sub(body if p is None else p, 'pb', n=str(page_n), facs='#' + page_id)
        if p is None:
            p = sub(body, 'p', '\n')
        else:
            pb.tail = '\n'
        lines = [l for l in tree.iterfind('.//{*}TextLine')
                 if ''.join(x.get('CONTENT') for x in l.iterfind('.//{*}String')).strip()]
        texts = corrected_text(alto)
        if len(lines) != len(texts):
            raise SystemExit(f'{page_id}: {len(lines)} lines in ALTO, {len(texts)} in the text file')
        for line, words in zip(lines, texts):
            n += 1
            zone_id = f'z_{page_n}_{line.get("ID")}'
            sub(surface, 'zone', points=zone_points(line)).set(XML + 'id', zone_id)
            sub(p, 'lb', n=str(n), facs='#' + zone_id).tail = words + '\n'
    return tei, n


if __name__ == '__main__':
    schema = etree.RelaxNG(etree.parse(str(SCHEMA)))
    for siglum, (paper, date, lang, pages) in DOCS.items():
        target = OUT / siglum / f'{siglum}.xml'
        if target.exists():
            print(f'{siglum}: exists already, not overwritten')
            continue
        tei, lines = skeleton(siglum, paper, date, lang, pages)
        target.parent.mkdir(parents=True, exist_ok=True)
        tei.addprevious(etree.ProcessingInstruction('xml-model', MODEL))
        etree.ElementTree(tei).write(str(target), pretty_print=True, xml_declaration=True, encoding='UTF-8')
        for page_n, (_, image) in enumerate(pages, start=1):
            shutil.copy(image, target.parent / f'{siglum}_{page_n}.jpg')
        print(f'{siglum}: {lines} lines, valid: {schema.validate(etree.parse(str(target)))}')
