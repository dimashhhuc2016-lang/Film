"""From Look02, validate the five proofs, local links and reference hashes."""
from PIL import Image
from pathlib import Path
import re,hashlib
root=Path('..')
for line in (root/'References/SHA256SUMS').read_text().splitlines():
 expected,name=line.split()
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,name
 print('SHA256 OK',name)
for base,size,ext in [('stills',(1280,536),'png'),('compare',(1280,1192),'jpg')]:
 paths=sorted(Path(base).glob('*.'+ext))
 assert [int(p.stem) for p in paths]==[32,114,192,269,330]
 for p in paths:
  with Image.open(p) as image:
   assert image.size==size
   image.verify()
 print(base,'OK')
with Image.open('Comparison.jpg') as image:
 assert image.size==(2020,2420)
 image.verify()
for doc in (root/'ART_DIRECTION.md',root/'ASSETS.md',root/'README.md',Path('SOURCES.md'),Path('README.md')):
 for link in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  if link.startswith(('https://','http://','#')):continue
  assert (doc.parent/link.split('#')[0]).exists(),(doc,link)
 print(doc,'local paths OK')
