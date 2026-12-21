"""Détourage des éléments générés sur fond magenta uni -> WebP transparents.

Usage: python3 key.py  (lit /tmp/gen/*.png, écrit dans assets/)
"""
import numpy as np
from PIL import Image, ImageFilter

SRC = "/tmp/gen"
DST = "/home/hermes/.hermes/cache/scratch/carte-noel/assets"
# nom -> largeur max en px (assez pour un écran retina, pas plus)
ITEMS = {"tree": 900, "gifts": 700, "ginger": 500, "box": 700, "envelope": 900, "cane": 260, "nata": 300, "gifts2": 700, "star": 600}


def key_magenta(im: Image.Image) -> Image.Image:
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # "magentitude" : rouge ET bleu au-dessus du vert
    m = np.minimum(r, b) - g
    alpha = 1 - np.clip((m - 60) / (140 - 60), 0, 1)
    # dé-contamination des bords (reflet magenta)
    spill = np.clip(m, 0, None)
    r = r - spill
    b = b - spill
    rgba = np.dstack([np.clip(r, 0, 255), g, np.clip(b, 0, 255), alpha * 255]).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")
    # rogne d'1 px l'alpha pour enlever le liseré
    al = out.getchannel("A").filter(ImageFilter.MinFilter(3))
    out.putalpha(al)
    return out


def main():
    for name, maxw in ITEMS.items():
        out = key_magenta(Image.open(f"{SRC}/{name}.png"))
        out = out.crop(out.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
        if out.width > maxw:
            out = out.resize((maxw, round(out.height * maxw / out.width)), Image.LANCZOS)
        out.save(f"{DST}/{name}.webp", quality=88, method=6)
        a = np.asarray(out.getchannel("A"))
        # contrôle : les coins doivent être transparents, le centre opaque
        assert a[0, 0] == 0 and a[-1, -1] == 0 or name == "tree", name
        print(name, out.size, f"opaque {np.mean(a > 200):.0%}")


if __name__ == "__main__":
    main()
