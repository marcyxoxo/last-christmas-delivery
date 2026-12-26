"""Contact sheet with plain Python: python sheet.py out.png w in1.png in2.png ... (two columns)"""
import sys
from PIL import Image
o, w, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; im = [Image.open(p).convert('RGB') for p in f]; im = [i.resize((w, i.height * w // i.width), Image.LANCZOS) for i in im]; h = im[0].height; n = 1 if len(im) == 1 else 2; s = Image.new('RGB', (w * n, h * ((len(im) + n - 1) // n)))
for i, q in enumerate(im): s.paste(q, (i % n * w, i // n * h))
s.save(o)
