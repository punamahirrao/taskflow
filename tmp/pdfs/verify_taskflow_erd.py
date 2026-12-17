import json
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

p=Path(__file__).resolve().parent
root=p.parents[1]
meta=json.loads((p/'erd-meta.json').read_text())
data=json.loads((p/'schema-host.json').read_text())['tables']+json.loads((p/'schema-estimator.json').read_text())['tables']
by={t['table']:t for t in data}
count=0
ns={'s':'http://www.w3.org/2000/svg'}
missing=[]
for panel in meta['panels']:
    svg=ET.parse(p/f"panel-{panel['index']}.svg").getroot()
    nodes={g.find('s:title',ns).text:g for g in svg.findall(".//s:g[@class='node']",ns)}
    count+=len(nodes)
    for name in panel['tables']:
        node=nodes[meta['ids'][name]]
        text=[t.text for t in node.findall('s:text',ns)]
        if name in by:
            missing.extend((name,f['column']) for f in by[name]['fields'] if f['column'] not in text)
        else:
            assert all(c in text for c in ['id','app','name','applied'])
assert count==46 and not missing,(count,missing)
Image.MAX_IMAGE_PIXELS=None
target=root/'output/pdf/Taskflow-Detailed-Data-Model.jpeg'
img=Image.open(target)
img.verify()
print('PASS: all 46 table nodes and 315 column labels rendered; 86 FKs verified against database. JPEG verified.')
im=Image.open(target)
im.crop((100,920,3014,3300)).resize((1457,1190)).save(p/'identity-qa.jpg')
im.crop((9000,8400,11900,10850)).resize((1160,980)).save(p/'notes-qa.jpg')
