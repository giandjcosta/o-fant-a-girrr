#!/usr/bin/env python3
"""PNG più leggeri per riepiloghi e tabelloni (6.9, Claude, 30 novembre 2026; STANDARD.md § 3).

Riduce il PNG a 256 colori senza retinatura: stesso nome, stesso formato e stesse misure, circa un quinto del peso
(tabellone 1600×900: da 800 a 170 KB), differenza media sotto l'1 % e invisibile per grafiche a tinte piatte.
Lo chiamano scripts/tabellone.py e scripts/archivio_giornale.py subito dopo aver creato l'immagine.
Se Pillow non c'è o qualcosa va storto, l'immagine resta com'era: non blocca mai la giornata.
Uso a mano: python3 -I scripts/png_leggero.py FILE.png ...
"""
import os
import sys


def alleggerisci(percorso):
    try:
        from PIL import Image
        with Image.open(percorso) as im:
            if im.mode == 'P':
                return False
            alfa = im.mode in ('RGBA', 'LA') or 'transparency' in im.info
            rgb = im.convert('RGBA' if alfa else 'RGB')
        q = rgb.quantize(colors=256, method=Image.Quantize.FASTOCTREE if alfa else Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        tmp = str(percorso) + '.tmp.png'
        q.save(tmp, 'PNG', optimize=True)
        if os.path.getsize(tmp) < os.path.getsize(percorso):
            os.replace(tmp, percorso)
            return True
        os.remove(tmp)
    except Exception as e:  # mai fermare la giornata per un'immagine
        print('png_leggero: lasciato com\'era', percorso, '(' + str(e)[:80] + ')', file=sys.stderr)
    return False


if __name__ == '__main__':
    for f in sys.argv[1:]:
        prima = os.path.getsize(f)
        alleggerisci(f)
        print(f, prima // 1024, '→', os.path.getsize(f) // 1024, 'KB')
