"""Ground-truth ALTO v4 for the five Dutch flash witnesses (27 April 1865),
same structure as Leader_ground_truth. Diplomatic transcription by line.
Conventions: line-end hyphen as '-', fractions as '½', small capitals as
lower case (New York), full capitals kept (NEW-YORK)."""
import numpy as np
from PIL import Image, ImageDraw
from xml.sax.saxutils import quoteattr

U = '/mnt/user-data/uploads/'
DOCS = {
 'Algemeen_Handelsblad_27-04': ('ebec2958-image.jpg', [
  ((80, 11, 575, 52), "TELEGRAMMEN."),
  ((202, 53, 457, 78), "(REUTER'S OFFICE.)"),
  ((27, 93, 648, 117), "LONDEN, 26 April. Uit New-York wordt dd. 15 jl. het volgende"),
  ((10, 116, 648, 139), "gemeld. Gisteren avond is een aanslag op het leven van den president"),
  ((10, 138, 648, 160), "Lincoln gepleegd, tijdens hij de voorstelling in den schouwburg te"),
  ((10, 158, 648, 181), "Washington bijwoonde. Door een pistoolschot gewond is hij heden ochtend"),
  ((9, 180, 648, 203), "aan de gevolgen daarvan bezweken. In denzelfden avond is eene poging"),
  ((9, 201, 648, 223), "gedaan om den Heer Seward, minister van buitenl. zaken van het leven"),
  ((9, 222, 648, 245), "te berooven; ook hij is zoo gevaarlijk gekwetst, dat aan zijn behoud"),
  ((9, 243, 648, 265), "wordt gewanhoopt. De generaal Sherman rukt steeds voorwaarts. Het"),
  ((9, 264, 648, 287), "gerucht dat Raleigh was ontruimd heeft zich ten volle bevestigd. Goud"),
  ((7, 285, 648, 308), "agio 51½. De beurs is allerwege gesloten, uithoofde van het overlijden"),
  ((9, 305, 246, 326), "van den president Lincoln."),
 ]),
 'Dagblad_ZH_Sgravenhage_27-04': ('582cef37-image.jpg', [
  ((27, 2, 491, 28), "*NEW-YORK, 15 April. De President der"),
  ((7, 29, 491, 56), "Noordelijke Staten, de heer ABRAHAM"),
  ((6, 56, 491, 82), "LINCOLN, werd gister avond door een"),
  ((6, 81, 491, 108), "moordenaar in den Schouwburg te Was-"),
  ((5, 106, 491, 134), "hington doodelijk getroffen. Heden ochtend"),
  ((5, 132, 185, 160), "is hij overleden."),
  ((32, 161, 488, 189), "In denzelfden avond is een aanslag ge-"),
  ((6, 188, 491, 215), "pleegd op het leven van den Minister van"),
  ((6, 214, 491, 241), "Buitenlandsche Zaken Seward, die mede"),
  ((6, 241, 491, 269), "dermate is getroffen, dat men aan zijn be-"),
  ((6, 269, 180, 294), "houd wanhoopt."),
  ((33, 294, 488, 322), "Generaal Sherman, der Noordelijken, rukt"),
  ((6, 321, 488, 348), "voorwaarts. De ontruiming van Raleigh wordt"),
  ((7, 348, 111, 374), "bevestigd."),
  ((32, 373, 486, 400), "Het Goud staat 51½ pCt. agio, zijnde 5 pCt."),
  ((7, 400, 319, 427), "hooger dan den 13den dezer."),
  ((34, 425, 488, 452), "De Beurs is wegens den dood van den"),
  ((8, 453, 299, 480), "President Lincoln gesloten."),
 ]),
 'NRC_27-04': ('91c3446c-image.jpg', [
  ((91, 5, 424, 58), "Per Telegraaf."),
  ((8, 62, 487, 87), "New-York, 15 April. Gisteren avond is de president"),
  ((4, 87, 487, 109), "Lincoln in den schouwburg te Washington door een pistoolschot"),
  ((3, 109, 487, 130), "getroffen geworden; hij is heden ochtend aan de gevolgen over-"),
  ((3, 130, 60, 150), "leden."),
  ((21, 151, 487, 171), "Denzelfden avond is een aanslag beproefd op het leven van"),
  ((5, 172, 487, 193), "den minister van buitenlandsche zaken, den heer Seward."),
  ((5, 193, 488, 213), "Men gelooft niet, dat hij het overleven zal. Sherman rukt voort."),
  ((6, 214, 340, 235), "De ontruiming van Raleigh wordt bevestigd."),
  ((22, 236, 143, 256), "Goud agio 51½."),
  ((22, 256, 448, 277), "Wegens den dood van Lincoln zijn de beurzen gesloten."),
 ]),
 'RC_27-04': ('2034d29a-image.jpg', [
  ((33, 4, 455, 54), "Per Telegraaf."),
  ((123, 55, 365, 78), "(Reuter's Office.)"),
  ((117, 77, 369, 98), "New-York 15 April."),
  ((29, 96, 481, 119), "President Lincoln is gisteren avond in den"),
  ((3, 121, 485, 145), "schouwburg te Washington door een moordenaar"),
  ((4, 147, 486, 171), "door een schot getroffen en heden morgen overleden."),
  ((3, 173, 484, 197), "Dien zelfden avond is een aanslag op het leven"),
  ((5, 199, 484, 223), "van den heer Seward gedaan, en men vreesde dat"),
  ((3, 225, 249, 249), "hij het niet overleven zou."),
  ((24, 251, 482, 273), "Generaal Sherman rukt voorwaarts. De ont-"),
  ((3, 277, 338, 301), "ruiming van Raleigh bevestigt zich."),
  ((24, 303, 484, 327), "De beurzen zijn wegens den dood van den heer"),
  ((3, 329, 159, 353), "Lincoln gesloten."),
  ((24, 355, 161, 377), "Goud-agio 51½."),
 ]),
 'Nederlandsche_Staatscourant_27_04': ('5d14f39c-image.jpg', [
  ((43, 3, 980, 36), "New York, 15 April. Gisteren avond is in den schouwburg te"),
  ((13, 35, 980, 68), "Washington een pistoolschot op den President Lincoln gelost, die heden"),
  ((13, 66, 980, 99), "morgen aan de bekomen wonde overleden is. Bijna gelijktijdig is een"),
  ((13, 98, 980, 131), "aanslag op het leven van den heer Seward gedaan, wiens toestand als"),
  ((14, 130, 376, 162), "hopeloos beschouwd wordt."),
  ((43, 160, 980, 194), "Sherman rukt steeds voort. Het berigt van de ontruiming van"),
  ((12, 192, 350, 225), "Raleigh wordt bevestigd."),
  ((42, 223, 981, 256), "Goud-agio 51½. De beurs is wegens den dood van den President"),
  ((11, 257, 238, 290), "Lincoln gesloten."),
 ]),
}

def baseline_y(ink, l, t, r, b):
    prof = ink[t:b, l:r].sum(1)
    return t + int(np.where(prof >= 0.35 * prof.max())[0].max())

for name, (fn, lines) in DOCS.items():
    im = Image.open(U + fn).convert('L'); W, H = im.size
    ink = (np.asarray(im) < 140).astype(int)
    out, v = [], Image.open(U + fn).convert('RGB'); d = ImageDraw.Draw(v)
    for i, ((l, t, r, b), txt) in enumerate(lines, 1):
        y = baseline_y(ink, l, t, r, b)
        out.append(f'''          <TextLine ID="gt_line_{i}" TAGREFS="LT1" BASELINE="{l} {y} {r} {y}" HPOS="{l}" VPOS="{t}" WIDTH="{r-l}" HEIGHT="{b-t}">
            <Shape><Polygon POINTS="{l} {t} {r} {t} {r} {b} {l} {b}"/></Shape>
            <String CONTENT={quoteattr(txt)} HPOS="{l}" VPOS="{t}" WIDTH="{r-l}" HEIGHT="{b-t}"/>
          </TextLine>''')
        d.rectangle((l, t, r, b), outline=(200, 0, 200)); d.line((l, y, r, y), fill=(0, 0, 255), width=2)
    xs = [c for (l,t,r,b),_ in lines for c in (l, r)]; ys = [c for (l,t,r,b),_ in lines for c in (t, b)]
    L, T, R, B = min(xs), min(ys), max(xs), max(ys)
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<alto xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
      xmlns="http://www.loc.gov/standards/alto/ns-v4#"
      xsi:schemaLocation="http://www.loc.gov/standards/alto/ns-v4# http://www.loc.gov/standards/alto/v4/alto-4-2.xsd">
  <Description>
    <MeasurementUnit>pixel</MeasurementUnit>
    <sourceImageInformation>
      <fileName>{name}.jpg</fileName>
    </sourceImageInformation>
    <Processing ID="P1"><processingStepDescription>Manual diplomatic transcription (ground truth); line coordinates measured, baselines approximate</processingStepDescription></Processing>
  </Description>
  <Tags>
    <OtherTag ID="BT1" LABEL="text" DESCRIPTION="block type text"/>
    <OtherTag ID="LT1" LABEL="default" DESCRIPTION="line type default"/>
  </Tags>
  <Layout>
    <Page WIDTH="{W}" HEIGHT="{H}" PHYSICAL_IMG_NR="0" ID="page_{name}">
      <PrintSpace HPOS="0" VPOS="0" WIDTH="{W}" HEIGHT="{H}">
        <TextBlock ID="gt_block_1" TAGREFS="BT1" HPOS="{L}" VPOS="{T}" WIDTH="{R-L}" HEIGHT="{B-T}">
          <Shape><Polygon POINTS="{L} {T} {R} {T} {R} {B} {L} {B}"/></Shape>
''' + '\n'.join(out) + '''
        </TextBlock>
      </PrintSpace>
    </Page>
  </Layout>
</alto>
'''
    open(f'{name}_gt.xml', 'w', encoding='utf-8').write(xml)
    open(f'{name}_gt.txt', 'w', encoding='utf-8').write('\n'.join(t for _, t in lines) + '\n')
    v.save(f'check_{name}.png')
print('ok')
