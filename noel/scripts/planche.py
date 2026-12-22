"""Planche du film monté : python3 planche.py sortie.jpg image,image,..."""
import sys; from PIL import Image, ImageDraw
L = [int(v) for v in sys.argv[2].split(',')]; W = Image.new('RGB', (8 * 246, ((len(L) + 7) // 8) * 308))
for k, i in enumerate(L): m = Image.open('../rendus/film/montage/%04d.jpg' % i).resize((244, 305), Image.LANCZOS); ImageDraw.Draw(m).text((5, 5), '%.2f' % (i / 24), fill=(255, 255, 0)); W.paste(m, (k % 8 * 246, k // 8 * 308))
W.save(sys.argv[1], quality=90)
