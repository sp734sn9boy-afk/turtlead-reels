import subprocess
from PIL import Image
S=200/100
R={ # page, box at 100dpi
'lumiere':('p5',(76,66,848,814)),'shotoku':('p5',(76,818,848,1189)),
'atuchi':('p6',(76,66,848,815)),'isamu':('p6',(76,818,848,1189)),
'minesaki':('p7',(76,66,848,815)),'ichiei':('p7',(76,818,848,1189)),
'ozodo':('p7b',(76,66,454,437)),'wadasuido':('p7b',(470,66,848,437)),
'shikine':('p7b',(76,440,454,811)),'henta':('p7b',(470,440,848,811)),
'crane':('p7b',(76,813,454,1184)),'kanda':('p7b',(470,813,848,995)),
'hokka':('p7b',(470,1003,848,1184)),'ambitious':('p3',(58,56,868,1212))}
import os
os.makedirs('img',exist_ok=True)
im={}
for p in('p3','p5','p6','p7','p7b'):
    subprocess.run(['pdftoppm','-r','300','-png','-singlefile',f'pdf/{p}.pdf',f'pdf/{p}_300'],check=True)
    im[p]=Image.open(f'pdf/{p}_300.png').convert('RGB')
t=0
for n,(p,b) in R.items():
    c=im[p].crop([round(x*3) for x in b])
    w=1130 if p=='p7b' else 1500
    if c.width>w: c=c.resize((w,round(c.height*w/c.width)),Image.LANCZOS)
    c.save(f'img/{n}.webp',quality=80,method=6); s=os.path.getsize(f'img/{n}.webp'); t+=s; print(n,c.size,s)
print(t)
