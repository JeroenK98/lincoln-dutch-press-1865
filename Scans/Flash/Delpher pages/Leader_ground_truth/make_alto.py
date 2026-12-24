"""Hand-made ground-truth ALTO v4 for the three Leader crops, in the same
structure as the eScriptorium exports (one TextBlock, TextLine with BASELINE,
Shape and one String per line). Coordinates are measured from the image:
line boxes by hand/Tesseract, baseline by horizontal ink profile."""
import numpy as np
from PIL import Image
from xml.sax.saxutils import quoteattr

U = '/mnt/user-data/uploads/'
DOCS = {
 'Reuters_Telegram_1': ('ba71b587-image.jpg', [
   ((183, 10, 517, 37), "ANOTHER ACCOUNT."),
   ((58, 52, 640, 84), "(By Telegram through Mr Reuter's Office.)"),
   ((267, 94, 651, 124), "New York, 15th April, 9 a.m."),
   ((42, 123, 682, 154), "President Lincoln was shot by an assassin last"),
   ((13, 154, 392, 183), "night, and died this morning."),
   ((42, 183, 680, 214), "An attempt was likewise made to assassinate Mr"),
   ((14, 213, 512, 240), "Seward, and he is not expected to live."),
 ]),
 'Reuters_Telegram_2': ('e753dbbf-image.jpg', [
   ((42, 1, 687, 32), "Business is almost entirely suspended on account"),
   ((11, 31, 685, 62), "of Lincoln's assassination. The stock and gold"),
   ((12, 60, 685, 92), "boards will not meet to-day. Gold is selling in the"),
   ((10, 92, 194, 122), "street at 151½."),
 ]),
 'Reuters_Telegram_3': ('1bc6139c-image.jpg', [
   ((254, 3, 648, 34), "New York, 15th April (Noon)."),
   ((40, 34, 679, 63), "General Sherman moved in three columns from"),
   ((14, 63, 679, 93), "Goldsboro', on the 9th inst. Johnstone evacuated"),
   ((14, 94, 679, 124), "Raleigh and moved west of the town, leaving it in"),
   ((12, 124, 679, 154), "possession of Hampton's cavalry. Johnstone is re-"),
   ((15, 153, 473, 182), "ported to have gone to Greensboro'."),
 ]),
}

def baseline_y(ink, l, t, r, b):
    # lowest row in the box whose ink density is still >=35% of the peak row
    prof = ink[t:b, l:r].sum(1)
    rows = np.where(prof >= 0.35 * prof.max())[0]
    return t + int(rows.max())

for name, (fn, lines) in DOCS.items():
    im = Image.open(U + fn).convert('L'); W, H = im.size
    ink = (np.asarray(im) < 128).astype(int)
    out = []
    for i, ((l, t, r, b), txt) in enumerate(lines, 1):
        y = baseline_y(ink, l, t, r, b)
        out.append(f'''          <TextLine ID="gt_line_{i}" TAGREFS="LT1" BASELINE="{l} {y} {r} {y}" HPOS="{l}" VPOS="{t}" WIDTH="{r-l}" HEIGHT="{b-t}">
            <Shape><Polygon POINTS="{l} {t} {r} {t} {r} {b} {l} {b}"/></Shape>
            <String CONTENT={quoteattr(txt)} HPOS="{l}" VPOS="{t}" WIDTH="{r-l}" HEIGHT="{b-t}"/>
          </TextLine>''')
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
    # overlay for visual check
    from PIL import ImageDraw
    v = Image.open(U + fn).convert('RGB'); d = ImageDraw.Draw(v)
    for (l,t,r,b), _ in lines:
        d.rectangle((l,t,r,b), outline=(200,0,200)); y = baseline_y(ink,l,t,r,b); d.line((l,y,r,y), fill=(0,0,255), width=2)
    v.save(f'check_{name}.png')
print('ok')
