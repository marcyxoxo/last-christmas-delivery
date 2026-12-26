"""python sheet.py out.png cols w file1 file2 ...  -> contact sheet"""
import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; I=[Image.open(x).convert('RGB') for x in f]; h=int(w*I[0].height/I[0].width); s=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for i,m in enumerate(I): s.paste(m.resize((w,h),3),((i%c)*w,(i//c)*h))
s.save(o,quality=90)
