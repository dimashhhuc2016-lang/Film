"""Generate review sheet from a successful local proof report. Requires Pillow."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]).resolve()
report=json.loads((folder/'report.json').read_text(encoding='utf8'))
assert report['stage']=='proofs' and 'mean_frame_seconds' in report
board=Image.new('RGB',(2020,1560),'#0a0e12')
d=ImageDraw.Draw(board)
font=ImageFont.load_default(size=25)
d.text((50,28),'THE LAST OATH    /    LOOK DEVELOPMENT 04',font=font,fill='#d8ae79')
for j,(i,name) in enumerate(((32,'01-HUMANITY'),(330,'03-THE-DRAGON'))):
    proof=folder/f"proof-{report['selected']}-{i}.png"
    x=50+990*j
    for k,(label,path) in enumerate([('REFERENCE',root/'References'/f'{name}.png'),('LOOK 03',root/'Look03/stills'/f'{i:04d}.png'),('LOOK 04',proof)]):
        with Image.open(path) as src:
            if k==2:assert src.size==(3840,1608)
            im=src.convert('RGB')
        im.thumbnail((930,400),Image.Resampling.LANCZOS)
        d.text((x,97+k*478),f'{i:04d}   /   {label}',font=font,fill='#cdd3da')
        board.paste(im,(x,139+k*478))
board.save(folder/'Comparison.jpg',quality=96,subsampling=0)
