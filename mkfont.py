"""Точечный шрифт 5x7: python mkfont.py"""
import math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

D = """A ehhvhhh B uhhuhhu C ehggghe D uhhhhhu E vgguggv F vgguggg G ehgnhhf H hhhvhhh I e44444e J 72222ic
K hikokih L ggggggv M hrllhhh N hhpljhh O ehhhhhe P uhhuggg Q ehhhlid R uhhukih S fgge11u T v444444
U hhhhhhe V hhhhha4 W hhhllla X hha4ahh Y hhha444 Z v1248gv
Б vgguhhu Г vgggggg Д 6aaaavh Ё avguggv Ж lle4ell З eh161he И hhjlphh Й a4hjlph Л f99999p П vhhhhhh
У hhhf11e Ф 4ellle4 Ц iiiiiv1 Ч hhhf111 Ш llllllv Щ lllllv1 Ъ o88e99e Ы hhhpllp Ь ggguhhu Э eh171he
Ю illtlli Я fhhf59h
0 ehjlphe 1 4c4444e 2 eh1248v 3 v2421he 4 26aiv22 5 vgu11he 6 68guhhe 7 v124888 8 ehhehhe 9 ehhf12c
. 00000cc , 0000c48 ! 4444404 ? eh12404 : 0cc0cc0 ; 0cc0c48 - 000v000 ( 2488842 ) 8422248 " aaa0000
' 4480000 « 05aka50 » 0ka5ak0 % op248j3 + 044v440 = 00v0v00 / 01248g0 _ 000000v · 00cc000 × 0ha4ah0
* 04lel40 < 248g842 > 8421248 # aavavaa | 4444444 [ e88888e ] e22222e … 00000ll"""
t = D.split()
G = dict(zip(t[::2], t[1::2]))
for ru, en in zip('АВЕКМНОРСТХ', 'ABEKMHOPCTX'):
    G[ru] = G[en]
G['—'] = G['–'] = G['-']


def build(path, radius):
    names, glyphs, cmap = ['.notdef', 'space'], {}, {32: 'space', 160: 'space'}
    glyphs['.notdef'] = TTGlyphPen(None).glyph()
    glyphs['space'] = TTGlyphPen(None).glyph()
    R = radius / math.cos(math.pi / 8)
    for ch, rows in G.items():
        cases = [(ch, 1, R)]
        if ch.isalpha():
            cases.append((ch.lower(), 5 / 7, R * .8))  # строчные ниже заглавных
        for char, scale, rad in cases:
            name = 'u%04X' % ord(char)
            pen = TTGlyphPen(None)
            for r, row in enumerate(rows):
                bits = int(row, 32)
                for c in range(5):
                    if bits & (16 >> c):
                        x, y = c * 100 + 100, ((6 - r) * 100 + 50) * scale
                        pts = [(round(x + rad * math.cos(-i * math.pi / 4)), round(y + rad * math.sin(-i * math.pi / 4))) for i in range(8)]
                        pen.qCurveTo(*pts, None)
                        pen.closePath()
            names.append(name)
            glyphs[name] = pen.glyph()
            cmap[ord(char)] = name
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (600, getattr(fb.font['glyf'][n], 'xMin', 0)) for n in names})
    fb.setupHorizontalHeader(ascent=850, descent=-200)
    fb.setupNameTable({'familyName': 'Dots', 'styleName': 'Regular'})
    fb.setupOS2(sTypoAscender=850, sTypoDescender=-200, usWinAscent=850, usWinDescent=200)
    fb.setupPost(underlinePosition=-120, underlineThickness=60)
    fb.save(path)


for i, r in enumerate((36, 45, 54)):
    build('dots%d.ttf' % i, r)
