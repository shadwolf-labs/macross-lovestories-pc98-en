"""Contact sheet: python tools/contact.py OUT.png COLUMNS PICTURE... (a picture the same as the one before it is left out)"""
import sys
from PIL import Image
o, c, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
im = [Image.open(x).convert('RGB') for x in f]; im = [i for k, i in enumerate(im) if not k or i.tobytes() != im[k - 1].tobytes()]; W = max(i.width for i in im) + 4; H = max(i.height for i in im) + 4
s = Image.new('RGB', (W * c, H * -(-len(im) // c)), (120, 0, 120))
for k, i in enumerate(im): s.paste(i, (k % c * W, k // c * H))
s.save(o); print(o, s.size, im[0].size)
