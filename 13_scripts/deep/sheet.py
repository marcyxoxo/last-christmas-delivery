"""Contact sheet with plain numpy inside Blender-free Python. python sheet.py out.png a.png b.png ... (2 per row)"""
import sys
from PIL import Image
o, *f = sys.argv[1:]; I = [Image.open(x).convert('RGB') for x in f]; w, h = I[0].size; n = 2 if len(I) > 1 else 1; r = (len(I) + n - 1) // n; S = Image.new('RGB', (w * n, h * r))
for i, x in enumerate(I): S.paste(x.resize((w, h)), ((i % n) * w, (i // n) * h))
S.save(o)
