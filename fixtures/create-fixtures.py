"""Original public test text; reproduce the visual fixtures on a known Linux font.
Exact binary versions archived; PDF/DOCX metadata may differ across regenerations."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
from docx import Document
import fitz
p=Path(__file__).resolve().parent
txt=(p/"original.txt").read_text()
font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",56,index=3)
im=Image.new("RGB",(1150,500),"white")
d=ImageDraw.Draw(im)
for i,line in enumerate(txt.splitlines()):d.text((80,50+i*100),line,font=font,fill="black")
# Deliberately refuse replacement of archived originals.
out=p/"recreated"
out.mkdir()
im.save(out/"original.png")
im.save(out/"scanned.pdf",resolution=150)
im.crop((0,0,500,500)).filter(ImageFilter.GaussianBlur(3)).save(out/"damaged.png")
doc=Document()
for line in txt.splitlines():doc.add_paragraph(line)
doc.save(out/"original.docx")
pdf=fitz.open();page=pdf.new_page()
page.insert_text((72,100),"Original reading test.\nA question begins understanding.",fontsize=14)
pdf.save(out/"text.pdf")
