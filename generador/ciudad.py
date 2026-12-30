"""Aguas Profundas: plano propio. Trazado principal a mano, manzanas, callejas y casas generadas."""
import numpy as np, cv2, json, os, re, sys, unicodedata
import render as R
from render import ss, hexc, mix, samp, N, spline

W, H, S = 3553, 7253, 2
rng = np.random.default_rng(1487)
A = 3.463
OF = dict(N=231.5, M=2057., S=4143.5)


def L(s):
    out, v = [], 'N'
    for t in s.replace('|', ' ').split():
        if ',' in t:
            x, y = map(float, t.split(','))
            out.append(((x - 91) * A, OF[v] + y * A) if v != 'W' else (x, y))
        else:
            v = t
    return out


coast = L('N 320,-140 300,-70 295,-20 300,20 250,70 224,95 215,160 205,250 190,330 178,400 175,450 185,500 180,560 178,600 200,640 235,690 265,720 275,760 285,800 275,850 290,900 '
          'M 275,400 265,440 255,490 235,540 240,580 215,640 215,690 195,740 180,790 175,830 S 175,250 195,268 185,285 200,315 225,335 240,352 262,338 268,310 255,270 250,240 238,212 270,212 300,225 310,238 330,235 375,232 420,215 455,215 500,235 525,255 530,280 555,300 600,335 625,370 650,395 680,430 715,455 750,465 775,485 820,515 850,525 865,545 870,580 880,615 870,645 905,612 940,620 960,650 975,690 955,750 945,795 970,785 1000,750 1015,700 1030,680 1060,690 1090,660 1125,680 1300,700') + [(4300, 6000), (4300, -300)]
islands = [L(s) for s in '''S 195,455 225,440 240,480 290,475 250,500 220,535 195,545 178,510 175,480
S 300,605 340,590 380,565 420,550 460,558 425,580 415,620 440,660 480,690 520,725 580,745 640,745 690,730 720,690 760,670 800,690 820,715 815,750 790,775 740,785 690,805 640,812 580,812 530,840 500,830 470,800 420,780 370,745 320,710 295,660'''.splitlines()]
rocks = [(165, 535, 9), (170, 565, 9), (142, 540, 6), (437, 825, 10), (443, 853, 7), (480, 840, 7), (520, 858, 10), (575, 827, 9), (650, 840, 13), (660, 870, 13), (785, 837, 12), (805, 865, 9), (1068, 700, 10)]
city = L('N 382,72 420,97 470,132 520,162 580,182 640,202 690,210 740,227 800,252 850,272 878,290 898,318 913,378 924,432 931,500 939,570 949,650 954,700 949,780 M 943,256 905,250 868,257 816,320 780,362 779,430 769,514 815,545 865,565 906,582 915,615 929,672 942,735 952,790 953,850 S 950,235 963,300 988,362 988,430 978,490 955,528 933,572 908,588 888,572 864,535 848,510 818,498 775,470 748,448 713,438 688,418 658,385 632,353 607,318 565,285 542,265 535,240 505,220 455,200 400,216 335,221 322,195 335,170 380,152 440,148 460,128 480,105 505,85 M 503,655 530,645 560,688 610,695 655,680 665,640 645,602 600,592 520,590 485,583 500,560 470,540 462,500 440,490 418,495 412,440 405,420 425,380 410,330 405,280 385,250 375,215 355,185 330,140 300,105 N 270,625 215,600 200,570 213,547 238,520 246,440 253,390 259,330 263,265 273,215 291,150 316,100')
field = L('N 340,5 385,8 470,33 540,53 610,73 660,92 715,108 775,128 838,162 885,205 930,255 905,280 890,262 850,245 800,225 740,200 690,185 640,175 580,155 520,135 470,105 420,70 388,42 350,40')
grave = L('M 902,263 872,270 828,328 795,368 793,430 783,506 822,530 870,550 912,566 922,500 932,430 942,370 950,300 940,275')
wallsL = [L(s) for s in '''N 330,-11 385,-5 470,20 540,40 610,60 660,80 715,95 775,115 840,150 890,195 940,255
N 330,-11 345,30 378,45 420,80 470,115 520,145 580,165 640,185 690,195 740,210 800,235 850,255 885,270 910,310 925,370 935,430 942,500 950,570 960,650 965,700 958,790 M 955,300 945,370 935,430 925,500 912,570 928,615 942,675 955,735 965,790 965,850 S 960,235 975,300 1000,362 1000,430 990,490 968,535 945,580 918,600
N 378,45 340,70 300,100 275,150 262,210 250,260 247,330 245,390 237,435 232,500 222,540 197,570 182,602 220,650 270,690 288,740 M 298,265 318,330 308,400 318,470 312,530 295,560 270,610 255,660 255,710 235,720 215,760 200,810 S 205,240 235,275 240,300 253,340 238,381
N 885,270 940,255
M 943,262 905,258 870,265 825,325 790,365 788,430 778,510 820,535 870,555 915,572
N 240,415 213,430
N 235,462 213,450
S 375,238 380,270 402,290 397,322 384,360 355,402
S 331,437 291,477 210,498
S 195,470 226,416
S 195,520 240,576
S 270,601 300,625 325,650 360,680 400,715 435,730 470,715 497,735 525,780 605,777 655,787 735,755 780,730 828,680
S 870,641 918,600 960,630 985,660 1003,650 1043,605 1058,565 1075,505 1077,467
S 1060,60 1043,125 1034,180'''.splitlines()]
gates = [(828, 193, 17), (2156, 559, 16), (432, 1757, 0), (2949, 4401, 92), (3041, 5994, 65), (2125, 890, 8)]
cliff = [L(s) for s in '''N 952,258 966,350 962,470 972,580 985,700 975,800 M 965,300 950,400 935,500 960,590 1020,640 1080,690 1200,740
S 1062,-60 1064,60 1045,180 1064,300 1098,350 1090,450 1078,520'''.splitlines()]
mount = L('M 330,300 385,300 398,420 392,490 415,555 470,585 545,592 545,640 500,640 430,690 380,705 300,755 245,785 225,775 262,680 300,600 326,480 322,380')

# calles principales: clase|nombre es|nombre original|trazo
streets = [l.split('|') for l in '''a|Camino Alto|The High Road|N 715,95 700,130 690,190 688,300 690,420 690,560 688,680 M 700,230 708,320 712,420 718,520 720,576 760,590 800,605 840,630 852,680 850,740 865,800 880,862 S 895,330 910,390 925,440 935,490 950,515 968,535
a|Vía del Dragón|The Way of the Dragon|M 795,605 797,680 805,750 815,820 S 832,330 835,400 842,450 880,490 920,505 945,505
a|Vía de Aguas Profundas|Waterdeep Way|M 720,576 666,580 590,580 520,578 480,570 456,540 445,505
a|Calle de las Sedas|The Street of Silks|M 462,220 460,300 465,380 470,470 478,530 482,570
a|Calle de la Plata|The Street of Silver|M 505,245 512,330 515,420 518,500 520,578
a|Vía del Guerrero|Warrior's Way|M 560,245 565,330 575,420 580,500 585,580
a|Calle de la Espada|The Street of the Sword|M 600,247 612,330 618,420 625,500 628,580
a|Calle de las Campanas|The Street of Bells|M 650,238 660,330 667,420 670,500 675,580
a|Vía del Mercader|Trader's Way|M 472,152 560,150 640,150 694,160
a|||M 472,152 462,195 480,228 560,245 640,240 688,205 697,170
a|||N 497,210 497,300 497,420 497,560 482,660 470,680
a|||N 550,232 550,420 550,560 550,674
a|Calle del Escudo|Shield Street|N 603,215 603,420 603,560 603,674
a|Calle del Cobre|Copper Street|N 645,215 645,420 645,560 645,674
a|Calle del Delfín Cantarín|The Street of the Singing Dolphin|N 378,55 370,90 330,135 308,190 325,250 345,320 360,390 375,450 385,500 370,530 310,552
b|Vía del Mercader|Trader's Way|N 300,605 335,625 400,655 440,675 470,688
b|Calle Julthoon|Julthoon Street|N 185,606 300,604 400,600 490,599 690,603
b|Calle Suldown|Suldown Street|N 694,690 760,640 830,600 880,580 945,575
b|Calle de la Serpiente Dorada|Golden Serpent Street|N 700,700 760,705 830,710 900,715 957,716
b|Calle Delzorin|Delzorin Street|N 385,375 440,400 497,418 603,420 690,418 770,414 825,415 880,440 931,430
b|Calle Sulmor|Sulmor Street|N 500,478 603,480 690,497 800,498 862,500 934,503
b|Calle Hassantyr|Hassantyr's Street|N 497,540 603,541 690,543 800,543 862,545 938,560
b|Calle Vondil|Vondil Street|N 497,360 603,360 690,360
b|Calle de las Calaveras|Skulls Street|N 430,205 495,213 520,226 603,226 690,214
b|Calle de las Miradas|Street of Glances|N 262,213 340,205 430,205
b|Calle Saerdoun|Saerdoun Street|N 690,383 770,383 825,385
b|Calle Tarnath|Tarnath Street|N 690,637 760,640 860,636 950,640
b||| N 248,350 310,340 345,318 400,290 455,270 497,250
b||| N 495,215 460,270 440,340 435,400 410,440 383,488
b|Calle del Diamante|Diamond Street|N 240,447 310,450 370,440 405,420
b||| N 497,302 603,302 690,302
b||| N 300,604 300,552 262,520 240,505
b||| N 380,510 440,520 497,520
b||| N 400,600 415,545 450,510 497,478
b||| N 380,500 420,540 450,600 475,655
b||| N 292,350 300,400 310,450 330,520
b||| N 690,330 780,355 830,330 850,300 880,285
b||| N 740,222 770,280 830,330 870,370 926,425
b||| N 737,360 737,497 737,640
b||| N 780,355 795,430 797,540 800,640
b||| N 825,335 825,415 830,500 828,640
b||| N 862,440 862,545 860,640 870,700 850,790 830,820
b||| N 903,370 903,440 903,560 905,640 905,715 930,770
b||| N 700,640 760,690 800,745 835,800
b||| N 690,265 760,262 850,268
b||| N 800,520 800,590 830,650 830,710
b|Calle de las Espadas|Swords Street|N 372,640 380,725 M 410,245 430,270 437,330 428,400 432,475 460,500
b||| M 375,130 392,200 440,225 462,235
b||| M 437,318 505,318 560,320
b|Calle Selduth|Selduth Street|M 428,375 515,382 575,380 667,378 712,378 750,385 786,402
b|Calle Bazar|Bazaar Street|M 480,232 505,246 600,248 650,240 700,225
b||| M 660,440 714,440
b||| M 520,500 580,502
b||| M 625,512 718,515
b||| M 708,300 770,345 788,362
b||| M 715,250 760,262 800,290 826,322
b||| M 716,465 750,440 785,432
b||| M 720,500 760,540 800,560 850,590 905,618 932,640
b||| M 805,605 830,570 850,558
b|Calle del Río|River Street|M 680,678 743,681 800,682 850,680 940,676
b||| M 880,590 905,650 890,700 900,740 935,768 958,800
b||| M 855,742 900,745 955,745
b||| M 868,800 910,805 960,832
b||| M 730,745 800,750 852,745
b||| M 733,815 815,820 870,812
b||| M 760,592 765,640 768,680 770,750 772,815
b||| S 830,285 895,290 975,300
b||| S 838,345 900,350 995,364
b||| S 845,430 920,425 992,432
b||| S 925,195 930,250 925,330 950,400 965,470
b||| S 865,205 862,290 868,350 875,425 890,485
b||| S 935,500 940,545 915,590
b|Calle del Caracol|Snail Street|M 722,580 728,680 730,760 735,840 S 750,330 760,390 748,428 735,440
b|Calle de Belnimbra|Belnimbra's Street|M 480,752 572,758 630,745 690,712 728,680
b||| M 640,596 650,640 672,672 690,690
b||| M 505,700 560,705 640,700 728,722
b|Calle del Muelle|Dock Street|S 330,226 400,218 455,203 520,212 560,240 600,270 640,300 655,325 690,355 720,400 735,440 790,480 850,515 900,575
b|Calle del Pescado|Fish Street|S 455,203 450,160 480,110
b|Calle de la Red|Net Street|S 735,440 780,405 836,400
b|Calle de los Barcos|Ship Street|S 640,298 700,290 742,288
b||| S 572,155 565,200 560,238
b||| S 610,110 612,200 640,298
b||| S 690,90 690,230 700,290 720,400
b||| S 690,350 752,335 832,330
b||| S 740,232 820,238
b||| S 735,165 800,162
b||| S 390,218 400,180 450,160 500,165 572,155
b||| S 600,270 650,235 690,230
b|Calle de los Herreros|The Street of Smiths|S 820,255 865,240 895,215
b||| N 352,18 400,48 470,78 560,108 640,140 715,140 800,185 870,232 925,262
b||| N 715,95 716,140 700,190
b||| N 420,20 440,60 470,78 520,60 600,85 680,110 716,120
b||| N 716,125 780,150 840,185 880,215 920,245'''.splitlines()]
ANCHO = dict(a=30, b=17)

piers = [l for l in '''290,225,292,268 335,235,337,262 378,237,378,262 407,220,407,250 435,213,435,245 460,213,460,262 487,226,487,247 510,240,527,264 540,280,500,325 498,303,522,337 552,297,550,328 570,308,568,330 590,322,582,337 605,336,590,355 610,350,592,372 625,368,592,408 650,392,638,410 680,428,658,447 692,440,662,468 702,450,690,473 768,478,787,515 748,502,792,488 722,692,700,668 700,714,674,688'''.split()]
farms = [L('N ' + s) for s in ('960,45 1083,165 1040,215 905,120', '1050,235 1110,262 1060,330 1010,280', '1030,510 1075,515 1070,580 1028,575', '1085,410 1108,420 1082,500 1065,480', '1095,190 1140,205 1130,240 1090,225')]
roads = [L(s) for s in ('N 715,95 735,20 760,-30 800,-66', 'M 942,676 1010,672 1050,690 1075,660 1105,700 1200,760', 'S 968,535 1000,548 1060,568 1200,590', 'N 760,-30 840,20 930,60 1000,230 1010,400 1000,600', 'N 215,440 200,470')]


def mask(polys, smooth=True):
    m = np.zeros((H, W), np.uint8)
    for p in polys:
        q = spline(p, 8, closed=True) if smooth else np.array(p)
        cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 1, shift=4)
    return m


def linea(m, p, w, v=1, sm=True):
    q = spline(p, 8) if sm else np.array(p)
    cv2.polylines(m, [np.round(np.array(q) * 16).astype(np.int32)], False, v, int(w), shift=4)


def sdf(m):
    m = (m > 0).astype(np.uint8)
    return (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)).astype(np.float32)


# ---------- lugares
def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()).strip('-')


sites = []
for ln in open('aguas.txt'):
    if ln[0] == '#' or not ln.strip():
        continue
    p = [x.strip() for x in ln.split('|')]
    x, y = map(float, p[0].split())
    sites.append(dict(x=x, y=y, t=p[1], k=int(p[2]), n=p[3], o=p[4], r=p[5], d=p[6], e=p[7] if len(p) > 7 else ''))


def barrio(x, y):
    hr = np.interp(y, [560, 890, 2590, 2850, 3500, 4050], [2160, 2075, 2070, 2110, 2150, 2180])
    if y > 4060:
        hr = 2206
    if y < 2309:
        return 'mar' if x < 1773 else 'norte'
    if x > hr and y < 2888 + max(0, (x - 2110)) * .68 and y < 3200:
        return 'norte'
    if x <= hr and y < 4500 and not (x < 1500 and y > 4250):
        return 'castillo'
    wd = np.interp(y, [4150, 5000, 5290, 5700, 5890], [2440, 2495, 2566, 2600, 2900])
    if y > 5000 and x > wd:
        return 'sur'
    if x > hr and y <= 5000:
        return 'comercio'
    return 'puerto'


PAL = dict(mar=['#5f7f9c', '#6d8ea8', '#8b9aa6', '#a7b0b0', '#4f6f8f', '#b9a98c'], norte=['#6d5f86', '#7d7096', '#8a7a70', '#5f6b8c', '#9a8a86', '#74658f'],
           castillo=['#a8583c', '#b86a48', '#9a4d38', '#c27c55', '#8f5a48', '#b3714f'], comercio=['#b5402f', '#c25540', '#9d3a2e', '#c96a4a', '#a84a3a', '#8b3b32'],
           puerto=['#7a5a40', '#8b6a4b', '#6a5040', '#96785a', '#74604e', '#5f5248'], sur=['#b98a4a', '#a87a40', '#c79a5a', '#96703f', '#b07f52', '#c08e62'],
           campos=['#a8935c', '#94804e', '#b8a269', '#8a7a55', '#9d8a62', '#7f7050'])
TAM = dict(mar=(26, 44, 24, 36, .24), norte=(22, 38, 22, 32, .16), castillo=(18, 32, 20, 30, .07), comercio=(15, 28, 18, 28, .04), puerto=(15, 30, 17, 28, .05), sur=(16, 28, 17, 26, .07), campos=(11, 19, 11, 18, .12))


def main():
    R.noises()
    os.makedirs('../docs/c', exist_ok=True)
    land = mask([coast] + islands)
    for x, y, r in rocks:
        X, Y = L(f'S {x},{y}')[0]
        a = np.linspace(0, 6.28, 9, endpoint=False)
        q = np.c_[X + np.cos(a) * r * A * .5 * rng.uniform(.8, 1.4, 9), Y + np.sin(a) * r * A * .45 * rng.uniform(.8, 1.4, 9)]
        land |= mask([q])
    # deformar costa
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    wx = samp(N['w2x'], xs, ys) * 5; wy = samp(N['w2y'], xs, ys) * 5
    cit = mask([city], False); fie = mask([field], False); gra = mask([grave], False)
    near = cv2.GaussianBlur(cv2.dilate(cit | fie, np.ones((41, 41))).astype(np.float32), (0, 0), 15)
    k = 1 - near * .75
    land = cv2.remap(land, xs + wx * k, ys + wy * k, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    land |= cit
    del wx, wy, near, k
    pl = np.zeros((H, W), np.uint8); cv2.ellipse(pl, (1205, 3965), (215, 118), 42, 0, 360, 1, -1); cit |= pl
    ur = cit | fie
    st = np.zeros((H, W), np.uint8)
    for c, es, en, p in streets:
        linea(st, L(p), ANCHO[c])
    plaza = np.zeros((H, W), np.uint8)
    cv2.ellipse(plaza, (1690, 2685), (355, 118), 0, 0, 360, 1, -1)
    plaza |= pl
    for s in sites:
        if s['t'] == 'M' and s['k'] == 4:
            cv2.circle(plaza, (int(s['x']), int(s['y'])), 44 if 'Jard' in s['n'] else 34, 1, -1)
    park = np.zeros((H, W), np.uint8)
    cv2.ellipse(park, (1430, 815), (62, 95), 10, 0, 360, 1, -1)
    cv2.circle(plaza, (2160, 640), 42, 1, -1)
    # ---- reservas de edificios singulares
    esp = np.zeros((H, W), np.uint8)
    cv2.circle(esp, (1784, 4235), 150, 1, -1); cv2.circle(esp, (1150, 3915), 105, 1, -1); cv2.circle(esp, (1265, 3980), 30, 1, -1); cv2.circle(esp, (989, 2842), 36, 1, -1)
    arena = np.array([(480, 2255), (600, 2185), (765, 2150), (790, 2210), (770, 2275), (600, 2290), (510, 2292)], float) + (12, 0)
    cv2.fillPoly(esp, [arena.astype(np.int32)], 1); esp = cv2.dilate(esp, np.ones((9, 9)))
    marca = []
    for s in sites:
        if s['e']:
            r = 34 if s['e'].startswith(('villa', 'gran')) else 30
            cv2.circle(esp, (int(s['x']), int(s['y'])), r, 1, -1)
        if s['t'] == 'W' and s['n'] != 'El Grifo':
            cv2.circle(esp, (int(s['x']), int(s['y'])), 19, 1, -1)
    # ---- callejas: partir manzanas
    libre = ur & (1 - st) & (1 - plaza) & (1 - park) & (1 - esp)
    calle = np.zeros((H, W), np.uint8)
    cola = []
    def comps(m, x0, y0):
        n, lb, stt, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
        for i in range(1, n):
            x, y, w, h, a = stt[i]
            if a > 160:
                yield (lb[y:y + h, x:x + w] == i).astype(np.uint8), x0 + x, y0 + y, a
    cola = list(comps(libre, 0, 0)); bloques = []
    while cola:
        m, x0, y0, a = cola.pop()
        yy, xx = np.nonzero(m)
        (cx, cy), (rw, rh), ang = cv2.minAreaRect(np.c_[xx, yy].astype(np.float32))
        b = barrio(x0 + cx, y0 + cy) if not fie[int(min(H - 1, y0 + cy)), int(min(W - 1, x0 + cx))] else 'campos'
        lim = dict(mar=21000, norte=17000, castillo=13500, comercio=10500, puerto=10500, sur=10500, campos=6500)[b]
        if a > lim or max(rw, rh) > 250:
            if rw < rh:
                rw, rh = rh, rw; ang += 90
            t = np.deg2rad(ang); u = np.array([np.cos(t), np.sin(t)]); v = np.array([-u[1], u[0]])
            c = np.array([cx, cy]) + u * rw * rng.uniform(-.13, .13)
            j = rng.uniform(-.10, .10) if b in ('mar', 'norte', 'castillo') else rng.uniform(-.25, .25)
            v = v + u * j
            p = np.array([c - v * rh, c + u * rng.uniform(-6, 6), c + v * rh])
            m2 = m.copy()
            cv2.polylines(m2, [np.round(p * 16).astype(np.int32)], False, 0, 9 if b != 'campos' else 7, shift=4)
            sub = list(comps(m2, x0, y0))
            if len(sub) > 1:
                cola += sub
                continue
        bloques.append((m, x0, y0, b))
    print('manzanas', len(bloques))
    # ---- casas
    casas = []; ocup = np.zeros((H, W), np.uint8); verde = np.zeros((H, W), np.uint8)
    for m, x0, y0, b in bloques:
        w0, w1, d0, d1, huec = TAM[b]
        m = cv2.copyMakeBorder(m, 2, 2, 2, 2, cv2.BORDER_CONSTANT)
        oc = 1 - m
        capa = m.copy()
        for vuelta in range(3):
            cs, _ = cv2.findContours(capa, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            for ct in cs:
                if cv2.contourArea(ct) < 120:
                    continue
                ap = cv2.approxPolyDP(ct, 4, True)[:, 0].astype(float)
                if cv2.contourArea(ap.astype(np.int32), True) > 0:
                    ap = ap[::-1]
                for i in range(len(ap)):
                    p, q = ap[i], ap[(i + 1) % len(ap)]
                    ln = np.linalg.norm(q - p)
                    if ln < 9:
                        continue
                    u = (q - p) / ln; nn = np.array([u[1], -u[0]])
                    c = (p + q) / 2 + nn * 4
                    if not (0 <= int(c[1]) < m.shape[0] and 0 <= int(c[0]) < m.shape[1] and capa[int(c[1]), int(c[0])]):
                        nn = -nn
                    s = rng.uniform(1, 3)
                    while s < ln - 7:
                        ww = min(rng.uniform(w0, w1), ln - s + 4); dd = rng.uniform(d0, d1) * (.9 if vuelta else 1)
                        if ww < 9:
                            break
                        ok = False
                        for f in (1, .75, .52):
                            D = dd * f; ce = p + u * (s + ww / 2) + nn * (D / 2 + 1.5)
                            j = rng.uniform(-.05, .05) if b != 'campos' else rng.uniform(-.2, .2)
                            uu = u * np.cos(j) + nn * np.sin(j); vv = np.array([-uu[1], uu[0]])
                            hw, hd = ww / 2 - .6, D / 2
                            r = np.array([ce - uu * hw - vv * hd, ce + uu * hw - vv * hd, ce + uu * hw + vv * hd, ce - uu * hw + vv * hd])
                            a0 = np.floor(r.min(0)).astype(int); a1 = np.ceil(r.max(0)).astype(int) + 1
                            a0 = np.maximum(a0, 0); a1 = np.minimum(a1, [m.shape[1], m.shape[0]])
                            if (a1 - a0 < 3).any():
                                continue
                            t = np.zeros((a1[1] - a0[1], a1[0] - a0[0]), np.uint8)
                            cv2.fillConvexPoly(t, np.round((r - a0) * 16).astype(np.int32), 1, shift=4)
                            if (t & oc[a0[1]:a1[1], a0[0]:a1[0]]).sum() <= .05 * t.sum():
                                ok = True; break
                        if ok:
                            if rng.random() > huec * (1.6 if vuelta else .6):
                                oc[a0[1]:a1[1], a0[0]:a1[0]] |= t
                                casas.append((ce[0] + x0 - 2, ce[1] + y0 - 2, hw, hd, np.arctan2(uu[1], uu[0]), b))
                            else:
                                oc[a0[1]:a1[1], a0[0]:a1[0]] |= t
                                verde[a0[1] + y0 - 2:a1[1] + y0 - 2, a0[0] + x0 - 2:a1[0] + x0 - 2] |= t[:max(0, H - (a0[1] + y0 - 2)), :]
                            s += ww + (rng.uniform(4, 9) if rng.random() < .1 else 0)
                        else:
                            s += 6
            # siguiente anillo interior
            capa = cv2.erode((1 - oc).astype(np.uint8), np.ones((5, 5)))
            if capa.sum() < 500:
                break
    print('casas', len(casas))
    calle = ur & (1 - st) & (1 - plaza)
    F = dict(land=sdf(land), ur=sdf(ur), st=sdf(st), plaza=sdf(plaza), gra=sdf(gra), park=sdf(park | verde), mt=sdf(mask([mount])), verde=verde)
    p1 = mask([cliff[0] + [(4400, 7600), (-200, 7600), (-200, -300), (3000, -300)]], False)
    p1 = mask([cliff[0] + [(cliff[0][-1][0] + 700, cliff[0][-1][1] + 100), (4400, 7600), (-200, 7600), (-200, -400), (cliff[0][0][0], -400)]], False)
    F['cl'] = sdf(p1)
    p2 = mask([cliff[1] + [(cliff[1][-1][0], 7600), (-200, 7600), (-200, 3900)]], False)
    F['cl2'] = sdf(p2)
    F['lodo'] = sdf(mask([L('N 260,60 215,95 200,160 190,250 175,330 160,400 160,450 165,500 165,560 165,610 182,602 222,540 232,500 237,435 245,390 247,330 250,260 262,210 270,140')]))
    a = np.zeros((H, W), np.uint8)
    for p in roads:
        linea(a, p, 14)
    F['ro'] = sdf(a)
    a = np.zeros((H, W), np.uint8)
    for p in farms:
        cv2.fillPoly(a, [np.array(p, np.int32)], 1)
    F['fa'] = sdf(a)
    a[:] = 0
    # senderos del cementerio
    gp = L('M 912,275 880,300 850,350 860,400 830,440 850,490 900,540 | M 880,300 910,350 895,420 920,440 890,500 850,490 | M 850,350 810,380 805,440 830,440 | M 860,400 895,420 | M 930,300 910,350')
    for t in 'M 912,275 880,300 850,350 860,400 830,440 850,490 900,540;M 880,300 910,350 895,420 915,460 890,500 850,490;M 850,350 812,385 808,440 830,440 800,500;M 860,400 895,420;M 935,300 910,350;M 792,400 812,385'.split(';'):
        linea(a, L(t), 9)
    F['gp'] = sdf(a)
    pintar(F, casas, ocup, gra)


def pintar(F, casas, ocup, gra):
    full = np.zeros((H * S, W * S, 3), np.uint8)
    T = 1000
    for j in range(-(-H * S // T)):
        for i in range(-(-W * S // T)):
            w, h = min(T, W * S - i * T), min(T, H * S - j * T)
            full[j * T:j * T + h, i * T:i * T + w] = suelo(F, i * T / S, j * T / S, w, h)
    print('suelo listo', flush=True)
    vectores(full, casas, gra, F)
    guardar(full)


def suelo(F, x0, y0, w, h):
    m = 4
    xs = ((np.arange(-m, w + m) + .5) / S + x0).astype(np.float32); ys = ((np.arange(-m, h + m) + .5) / S + y0).astype(np.float32)
    X, Y = np.meshgrid(xs, ys)
    g = lambda k: cv2.remap(F[k].astype(np.float32), X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    fine = samp(N['fine'], X, Y); mid = samp(N['mid'], X, Y); lo = samp(N['lo'], X, Y)
    r2 = samp(N['r2'], X, Y); r3 = samp(N['r3'], X, Y)
    e = mid * 4 + fine * 1.2
    land = g('land') + (fine * 1.2 + r3 * 1.2) * (1 - ss(-20, -5, g('ur')))
    isl = ss(-.3, .3, land)
    urb = ss(-2, 2, g('ur'))
    mtd = g('mt') + e * 1.5
    mt = ss(-22, 25, mtd); core = np.clip(mtd / 150, 0, 1)
    r = np.zeros_like(X); amp, prev = .62, 1.
    for i in range(5):
        n = 1 - np.abs(samp(N['r%d' % i], X * .42 + mid * 5 + fine * (1.2 if i < 4 else 0), Y * .42 + lo * 5 + samp(N['h'], X, Y) * 3)) * .95
        n = np.clip(n, -.6, 1); n = np.where(n > 0, n * n, n * .3); r += n * amp * prev
        prev = np.clip(.35 + n * .9, .1, 1.1); amp *= (1.25 if i == 0 else .6)
    c1, c2 = g('cl') + e * .9 + r3 * 1.5, g('cl2') + e * .9 + r3 * 1.5
    fuera = (1 - urb) * ss(6, 30, land)
    baja = ss(1050, 1700, Y)
    esc = np.maximum(ss(-22, -14, c1) * ss(10, 0, c1) * baja, ss(-20, -12, c2) * ss(8, 0, c2) * (Y > 4100)) * fuera
    cl = np.minimum(np.abs(c1), np.abs(c2))
    cos = ss(16, 3, land) * (1 - urb) * ss(0, 2, land)
    Z = (lo * 1.2 + mid * 1.1 + fine * .16) * (1 - urb * .92) + mt * (6 + 26 * r + core * (70 + 74 * r)) * (1 - urb)
    Z += 26 * (1 - ss(3, -20, c1) * baja) + 22 * (1 - ss(3, -18, c2) * ss(4050, 4300, Y)) + esc * (r3 * 1.6 + r2 * 2)
    fa = ss(-1, 2, g('fa')); ang = np.floor((X + Y * .2) / 210) * 1.3
    Z += fa * np.sin((X * np.cos(ang) + Y * np.sin(ang)) * .75) * .5
    bos = ss(1.25, 1.6, samp(N['mid'], X * 1.3 + 400, Y * 1.3) * .8 + lo * .3) * (1 - urb) * (land > 10) * (1 - ss(-12, 0, g('ro'))) * (1 - fa) * (cl > 24) * (1 - ss(.35, .6, mt))
    gr = ss(-2, 2, g('gra')); pk = ss(-1, 1, g('park')); gp = ss(-1.5, .5, g('gp')) * gr
    bos = np.maximum(bos, np.maximum(gr * (samp(N['r2'], X * 1.2, Y * 1.2) > 1.0), pk * (r2 > .15)) * (1 - gp))
    Tn, tid = R.trees(X, Y, 9.5)
    bos = bos * (Tn > .12)
    Z += bos * Tn * 6
    gy, gx = np.gradient(Z, 1 / S)
    nz = 1 / np.sqrt(1 + (gx * .62)**2 + (gy * .62)**2)
    sh = np.clip((gx * .62 * .55 + gy * .62 * .62 + .56) * nz / .56, 0, 1.9)
    c = np.empty(X.shape + (3,), np.float32); c[:] = hexc('#a9c06c')
    c = mix(c, '#c9cd80', np.clip(lo * .25 + mid * .18 + .5, 0, 1) * .75)
    c = mix(c, '#8aae5e', np.clip(-mid * .3, 0, 1) * .6)
    fc = np.where(((np.floor((X + Y * .2) / 210).astype(int) % 2) == 0)[..., None], hexc('#d3b766'), hexc('#9fae58'))
    c = c + (fc - c) * (fa * .85)[..., None]
    rock = mix(np.broadcast_to(hexc('#998d70'), c.shape).copy(), '#7a736a', ss(.5, 1.5, r))
    c = c + (rock - c) * np.clip(ss(.22, .5, mt * (.45 + r * .4)) * .95 + esc * .85 + cos * .22, 0, 1)[..., None]
    c = mix(c, '#eef1f2', ss(1.25, 1.5, r * (.25 + .75 * core) + core * .55) * mt * .85)
    c = mix(c, '#d3bf8e', ss(-6, 6, g('lodo') + e) * (1 - urb))
    c = mix(c, '#b59f74', ss(-6, 6, g('lodo') + e) * (1 - urb) * ss(.2, 1.2, r2 * .6 + mid * .5) * .6)
    c = mix(c, '#d8c391', ss(-3, 1, g('ro')) * (1 - urb))
    # ciudad: patios, calles, plazas
    pat = mix(np.broadcast_to(hexc('#c3b187'), c.shape).copy(), '#a59467', np.clip(mid * .4 + fine * .15, 0, 1))
    c = c + (pat - c) * urb[..., None]
    c = mix(c, '#8fb057', pk * .9)
    f, fid = R.cells(X, Y, 5.2)
    pav = mix(np.broadcast_to(hexc('#d6cbb0'), c.shape).copy(), '#bdb196', fid * .7)
    pav = mix(pav, '#9a8f78', ss(.14, .02, f) * .55)
    std = g('st')
    c = c + (pav - c) * (ss(-1, 1, std))[..., None]
    c = mix(c, '#8f8468', ss(1.6, .2, np.abs(std)) * urb * .55)
    c = c + (pav * np.array([1.02, .98, .9], np.float32) - c) * (ss(-1, 1, g('plaza')) * urb * .95)[..., None]
    c = mix(c, '#93b45f', gr); c = mix(c, '#d9c99b', gp * .95)
    # copas
    tc = mix(np.broadcast_to(hexc('#4f8a3f'), c.shape).copy(), '#7aa84a', tid * .6)
    c = c + (tc - c) * bos[..., None]
    kk = np.where(sh < 1, .32 + .68 * sh, 1 + (sh - 1) * .42)
    c = c * kk[..., None]; c *= (1 + fine * .014)[..., None]
    playa = ss(9, 2, land) * (1 - urb) * (1 - ss(.2, .6, mt)) * ss(300, 380, np.where(X > 900, 900, Y))
    c = mix(c, '#ecdca4', ss(8, 2, land) * (1 - urb) * (1 - ss(.15, .5, mt)) * .85)
    dep = -land
    wc = np.empty_like(c); wc[:] = hexc('#a9dcd8')
    wc = mix(wc, '#64b7c8', ss(0, 38, dep)); wc = mix(wc, '#3f93b4', ss(28, 130, dep)); wc = mix(wc, '#2c749d', ss(110, 420, dep + lo * 30))
    for q, al in ((8, .55), (18, .36), (31, .2)):
        wc = mix(wc, '#e8f7f2', ss(1.1, .2, np.abs(dep - q + fine * .5)) * al)
    wc *= (1 + (samp(N['r4'], X * .45, Y * 1.5) + samp(N['r3'], X * .5, Y * 1.4)) * .011 + lo * .012)[..., None]
    out = wc + (c - wc) * isl[..., None]
    out = mix(out, '#33403c', ss(1.3, .1, np.abs(land)) * .7)
    return np.clip(out, 0, 255)[m:-m, m:-m].astype(np.uint8)


LUZ = np.array([-.62, -.78])


class V:
    def __init__(s, im):
        s.im = im; s.sb = np.zeros(im.shape[:2], np.uint8)

    def poly(s, p, col, im=None):
        cv2.fillPoly(s.im if im is None else im, [np.round(np.array(p) * S * 16).astype(np.int32)], tuple(float(v) for v in np.clip(col, 0, 255)) if im is None else col, cv2.LINE_AA, shift=4)

    def som(s, p, h):
        p = np.array(p, float); d = np.array([.62, .78]) * h
        hull = cv2.convexHull(np.vstack([p, p + d]).astype(np.float32))[:, 0]
        s.poly(hull, 255, s.sb)

    def aplica(s, k=.46):
        for y in range(0, s.sb.shape[0], 1000):
            b = cv2.GaussianBlur(s.sb[max(0, y - 8):y + 1008], (0, 0), 1.3)[(8 if y else 0):][:min(1000, s.sb.shape[0] - y)].astype(np.float32) / 255 * k
            z = s.im[y:y + 1000].astype(np.float32)
            s.im[y:y + 1000] = (z * (1 - b[..., None]) + np.array([14, 20, 44]) * b[..., None] * .55).astype(np.uint8)
        s.sb[:] = 0


def rect(x, y, hw, hd, a):
    u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([x, y])
    return c - u * hw - v * hd, c + u * hw - v * hd, c + u * hw + v * hd, c - u * hw + v * hd, u, v


def techo(q, x, y, hw, hd, a, col, cad=.0):
    """tejado a dos aguas (o a cuatro si cad>0)"""
    if hd > hw:
        hw, hd, a = hd, hw, a + np.pi / 2
    p0, p1, p2, p3, u, v = rect(x, y, hw, hd, a)
    c = np.array([x, y]); k = hw - hd * cad if cad else hw
    r0, r1 = c - u * k, c + u * k
    s1 = float(np.dot(-v, LUZ)); s2 = -s1
    f = lambda s: .80 + .34 * s
    q.poly([p0, p1, r1, r0], col * f(s1)); q.poly([p3, p2, r1, r0], col * f(s2))
    if cad:
        t = float(np.dot(-u, LUZ)); q.poly([p0, r0, p3], col * f(t)); q.poly([p1, r1, p2], col * f(-t))
    pt = lambda z: tuple(np.round(z * S * 16).astype(int).tolist())
    cv2.line(q.im, pt(r0), pt(r1), tuple((col * 1.22).clip(0, 255).tolist()), 1, cv2.LINE_AA, 4)
    cv2.polylines(q.im, [np.round(np.array([p0, p1, p2, p3]) * S * 16).astype(np.int32)], True, tuple((col * .42).tolist()), 1, cv2.LINE_AA, 4)


def cono(q, x, y, r, col, dom=False):
    n = 20; a = np.linspace(0, 2 * np.pi, n + 1); c = np.array([x, y]); P = np.c_[np.cos(a), np.sin(a)]
    q.poly(c + P * (r + 1.3), hexc('#4a4238'))
    q.poly(c + P * r, hexc('#cdc3ae'))
    R2 = r * .84
    if dom:
        for i, t in enumerate(np.linspace(1, .08, 12)):
            q.poly(c + LUZ * R2 * (1 - t) * .5 + P * R2 * t, col * (.66 + .62 * (1 - t)))
    else:
        for i in range(n):
            m = (a[i] + a[i + 1]) / 2
            q.poly([c, c + P[i] * R2, c + P[i + 1] * R2], col * (.8 + .36 * float(np.dot([np.cos(m), np.sin(m)], LUZ))))


def muro(q, p, w=8, sombra=False, sm=None):
    p = np.array(p, float)
    for a, b in zip(p[:-1], p[1:]):
        d = b - a; l = np.linalg.norm(d)
        if l < 1:
            continue
        ang = np.arctan2(d[1], d[0]); c = (a + b) / 2
        r = rect(c[0], c[1], l / 2 + w * .3, w / 2, ang)
        if sombra:
            q.som(r[:4], 13); continue
        q.poly(r[:4], hexc('#5a5145'))
        r2 = rect(c[0], c[1], l / 2 + w * .3, w / 2 - 1.1, ang); q.poly(r2[:4], hexc('#cfc3a8'))
        n = r[5]; k = 1 if np.dot(n, LUZ) < 0 else -1
        r3 = rect(*(c + n * k * (w / 2 - 2.2)), l / 2, .8, ang); q.poly(r3[:4], hexc('#8d816c'))
        for t in np.arange(4, l - 3, 6):
            z = a + d / l * t + n * (w / 2 - 1.3); q.poly(rect(z[0], z[1], 1.4, .9, ang)[:4], hexc('#efe6d0'))
            z = a + d / l * t - n * (w / 2 - 1.3); q.poly(rect(z[0], z[1], 1.4, .9, ang)[:4], hexc('#efe6d0'))


def circ(x, y, r):
    a = np.linspace(0, 6.283, 14); return np.c_[x + np.cos(a) * r, y + np.sin(a) * r]


COL = dict(rosa='#d98a95', oro='#e0b040', azul='#3f78b8', cobre='#b8703c', blanco='#e6e2d6', gris='#8d929a', verde='#4f9068', rojo='#b03a2c')


def singular(q, s, fase):
    x, y = s['x'], s['y']; t = s['e'].split()
    col = hexc(COL[t[1]]) if len(t) > 1 else hexc('#7d8aa0')
    if t[0] == 'domo':
        if fase: q.som(rect(x, y, 26, 26, .1)[:4], 12); q.som(circ(x, y, 18), 26); return
        techo(q, x, y, 26, 22, .1, hexc('#d8d0be'), .8)
        for dx, dy in ((-22, -18), (22, -18), (-22, 18), (22, 18)): cono(q, x + dx, y + dy, 6, col)
        cono(q, x, y, 17, col, True)
    elif t[0] == 'cruz':
        k = 1.35 if s['k'] == 2 else 1
        if fase: q.som(rect(x, y, 32 * k, 11 * k, 1.5)[:4], 20); q.som(rect(x, y - 4, 22 * k, 9 * k, 0)[:4], 18); q.som(circ(x, y + 26 * k, 8), 34); return
        techo(q, x, y - 4, 23 * k, 9 * k, 0, col); techo(q, x, y, 32 * k, 11 * k, 1.5, col)
        cono(q, x - 9 * k, y + 27 * k, 6.5 * k, col * .9); cono(q, x + 9 * k, y + 27 * k, 6.5 * k, col * .9)
    elif t[0] == 'torre':
        if fase: q.som(circ(x, y, 17), 44); return
        cono(q, x, y, 24, hexc('#c9c0ac'), False); cono(q, x, y, 15, col)
    elif t[0] == 'gran':
        if fase: q.som(rect(x, y, 27, 18, .25)[:4], 17); return
        techo(q, x, y, 27, 17, .25, col); techo(q, x + 8, y + 12, 13, 9, .25 + 1.57, col * .94)
    elif t[0] == 'villa':
        if fase: q.som(rect(x, y, 22, 14, .1)[:4], 14); return
        muro(q, np.array([(-30, -26), (30, -26), (30, 26), (-30, 26), (-30, -26)]) + (x, y), 4)
        techo(q, x, y - 6, 20, 10, .1, col, .6); techo(q, x - 14, y + 6, 13, 7, 1.67, col, .0); cono(q, x + 20, y - 6, 7, col)


def vectores(im, casas, gra, F):
    q = V(im)
    # muelles
    mad = hexc('#9a7650')
    for l in piers:
        a, b, c, d = map(float, l.split(',')); p0, p1 = np.array(L(f'S {a},{b} {c},{d}'))
        v = p1 - p0; ln = np.linalg.norm(v); m = (p0 + p1) / 2; an = np.arctan2(v[1], v[0])
        q.som(rect(*m, ln / 2, 8, an)[:4], 4)
    q.aplica(.35)
    for l in piers:
        a, b, c, d = map(float, l.split(',')); p0, p1 = np.array(L(f'S {a},{b} {c},{d}'))
        v = p1 - p0; ln = np.linalg.norm(v); m = (p0 + p1) / 2; an = np.arctan2(v[1], v[0])
        q.poly(rect(*m, ln / 2, 8.6, an)[:4], mad * .5); q.poly(rect(*m, ln / 2 - .8, 7.6, an)[:4], mad)
        for t in np.arange(3, ln, 4.5):
            z = p0 + v / ln * t; q.poly(rect(z[0], z[1], .5, 7.4, an)[:4], mad * .72)
    # barcos
    barcos = []
    for X, Y, a, k in [(1010, 5080, 1.2, 1), (1240, 5030, 1.5, .9), (1420, 5020, 1.5, 1.1), (1530, 5250, 2.3, 1.2), (1660, 5420, .9, .9), (1820, 5490, 2.3, 1.1), (1900, 5650, 2.4, 1), (2060, 5760, 2.3, .9), (2330, 5930, .6, 1), (1300, 5550, .4, 1.4), (1700, 6000, -.6, 1.5), (1150, 5950, 2.8, 1.3), (2300, 6250, .2, 1.3), (780, 5480, 1.8, 1.2), (900, 5250, 1.4, 1.1), (200, 4600, -1.2, 1.4), (300, 6500, .7, 1.4), (240, 2300, 1.7, 1.3), (300, 6000, 2.4, 1), (2700, 6500, 2, 1), (180, 1500, -.4, 1.1), (3300, 6950, .3, 1.2)]:
        barcos.append((X, Y, a, k * 1.15))
    def casco(X, Y, a, k):
        t = np.array([(-20, 0), (-19, -5), (-6, -7), (8, -6), (22, 0), (8, 6), (-6, 7), (-19, 5)]) * k
        ro = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); return t @ ro + (X, Y), ro
    for b in barcos: q.som(casco(*b)[0], 10)
    q.aplica(.4)
    for b in barcos:
        p, ro = casco(*b); k = b[3]; c = np.array(b[:2])
        q.poly((p - c) * 1.07 + c, hexc('#3c2a1c')); q.poly(p, hexc('#8a5f3a')); q.poly((p - c) * .74 + c, hexc('#b98a58'))
        for dx, w in ((-9, 11), (5, 13)):
            v = np.array([(dx - 1, -w), (dx + 4, -w * .5), (dx + 5.5, 0), (dx + 4, w * .5), (dx - 1, w)]) * k @ ro + c
            q.poly(v, hexc('#f3ecda')); q.poly(np.array([(dx - 1.6, -w), (dx + .2, -w), (dx + .2, w), (dx - 1.6, w)]) * k @ ro + c, hexc('#6b4a2c'))
    # sombras de casas y murallas
    alt = rng.uniform(6, 13, len(casas))
    for (x, y, hw, hd, a, b), h in zip(casas, alt): q.som(rect(x, y, hw, hd, a)[:4], h * (1 if b != 'campos' else .7))
    W2 = [spline(w, 60) if i in (1, 2) else np.array(w) for i, w in enumerate(wallsL)]
    W2 = [np.array(w) for w in wallsL]
    for w in W2: muro(q, w, 9, True)
    torres = []
    for i, w in enumerate(W2):
        for a, b in zip(w[:-1], w[1:]):
            torres.append(tuple(a)); l = np.linalg.norm(b - a)
            for t in range(1, int(l // 200) + 1): torres.append(tuple(a + (b - a) * t / (l // 200 + 1)))
        torres.append(tuple(w[-1]))
    torres = [t for t in torres if all(np.hypot(t[0] - g[0], t[1] - g[1]) > 30 for g in gates)]
    for x, y in torres: q.som(circ(x, y, 9), 18)
    for s in sites:
        if s['e']: singular(q, s, True)
    # castillo, palacio
    CA = np.array([(-120, 20), (-95, -55), (-20, -85), (55, -95), (105, -45), (110, 35), (60, 70), (-30, 80), (-95, 75), (-120, 20)]) * .92 + (1784, 4240)
    PA = np.array([(-62, -78), (0, -58), (45, -28), (72, 12), (45, 66), (-8, 68), (-48, 10), (-62, -78)]) + (1150, 3915)
    muro(q, CA, 11, True); muro(q, PA, 8, True)
    for x, y in list(CA) : q.som(circ(x, y, 15), 30)
    for x, y in PA: q.som(circ(x, y, 11), 24)
    q.som(rect(1770, 4225, 46, 30, -.3)[:4], 30); q.som(rect(1140, 3920, 34, 24, 1.2)[:4], 24)
    q.som(circ(1265, 3980, 17), 50); q.som(circ(989, 2842, 20), 60); q.som(circ(935, 4021, 22), 26)
    fu = [(531, 5180, .1), (2350, 6590, .6), (440, 5835, 0), (892, 6330, .4), (3205, 6340, .5), (3372, 6090, .3), (3390, 4560, .2), (3077, 6640, .4)]
    for x, y, a in fu: q.som(rect(x, y, 34, 24, a)[:4], 18)
    # cementerio
    mau = []
    for _ in range(3000):
        x, y = rng.uniform(2400, 2980), rng.uniform(2970, 3980)
        if gra[int(y), int(x)] and F['gra'][int(y), int(x)] > 24 and F['gp'][int(y), int(x)] < -13 and all(np.hypot(x - m[0], y - m[1]) > 44 for m in mau): mau.append((x, y, rng.uniform(7, 13), rng.uniform(5, 9), rng.uniform(0, 3.1)))
    for m in mau: q.som(rect(*m)[:4], 8)
    # estatuas
    est = [s for s in sites if s['t'] == 'W']
    for s in est: q.som(rect(s['x'], s['y'], 9, 6, .8)[:4], 50)
    q.aplica(.46)
    # ---- dibujar
    for x, y, hw, hd, a, b in casas:
        col = hexc(PAL[b][rng.integers(len(PAL[b]))]) * rng.uniform(.88, 1.1)
        z = rng.random()
        if z < .2 and min(hw, hd) > 8:  # en L
            techo(q, x, y, hw, hd * .62, a, col); u = np.array([np.cos(a), np.sin(a)]); s = 1 if rng.random() < .5 else -1
            techo(q, *(np.array([x, y]) + u * hw * .55 * s), hw * .42, hd, a, col * .96)
        else:
            techo(q, x, y, hw, hd, a, col, .75 if z > .72 else 0)
        if rng.random() < .55:
            u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([x, y]) + u * hw * rng.uniform(-.6, .6) + v * hd * rng.uniform(-.3, .3)
            q.poly(rect(c[0], c[1], 1.5, 1.5, a)[:4], hexc('#4b3a34')); q.poly(rect(c[0] - .4, c[1] - .4, .8, .8, a)[:4], hexc('#d8c8b0'))
    for m in mau: techo(q, *m, hexc('#a9aaa6') * rng.uniform(.9, 1.08))
    # puestos del mercado
    for _ in range(420):
        t, k = rng.uniform(0, 6.28), np.sqrt(rng.uniform(0, 1)); x, y = 1690 + np.cos(t) * k * 325, 2685 + np.sin(t) * k * 98
        c = hexc(['#c8382c', '#2f7fb8', '#e0b040', '#4f9a58', '#f0e8d8', '#b0509a'][rng.integers(6)])
        r = rect(x, y, 4.6, 3.6, rng.uniform(-.2, .2)); q.poly([p + (1.6, 2) for p in r[:4]], hexc('#7d7156')); q.poly(r[:4], c); q.poly([r[0], r[1], (r[1] + r[2]) / 2, (r[0] + r[3]) / 2], c * 1.18)
    # estadio
    ar = np.array([(480, 2255), (600, 2185), (765, 2150), (790, 2210), (770, 2275), (600, 2290), (510, 2292)], float) + (12, 0); ce = ar.mean(0)
    for k, c in ((1, '#5a5145'), (.975, '#d8ccb0'), (.88, '#b3a488'), (.84, '#d2c5a8'), (.76, '#a99a7e'), (.72, '#ccbfa2'), (.64, '#6f6450'), (.62, '#e6cf98')): q.poly((ar - ce) * (k, (k - 1) * 2.2 + 1) + ce, hexc(c))
    for w in W2: muro(q, w, 9)
    for x, y in torres: cono(q, x, y, 9.5, hexc('#8a5a48'))
    for x, y, a in gates:
        a = np.deg2rad(a); u = np.array([np.cos(a), np.sin(a)])
        techo(q, x, y, 26, 12, a, hexc('#8f4a3a'))
        for s in (-1, 1): cono(q, *(np.array([x, y]) + u * 27 * s), 13, hexc('#8a4438'))
    for x, y, a in fu:
        techo(q, x, y, 30, 18, a, hexc('#8c8f96')); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]])
        for s in (-1, 1):
            for r in (-1, 1): cono(q, *(np.array([x, y]) + u * 32 * s + v * 19 * r), 10, hexc('#6f7f95'))
    q.poly(CA, hexc('#b9ad90')); muro(q, CA, 11)
    techo(q, 1770, 4225, 46, 26, -.3, hexc('#7c8794'), .7); techo(q, 1800, 4270, 30, 13, .5, hexc('#7c8794')); techo(q, 1715, 4262, 22, 12, 1.2, hexc('#8b6a55'))
    for x, y in CA[:-1]: cono(q, x, y, 16, hexc('#6f7f95'))
    cono(q, 1745, 4205, 19, hexc('#5a6c86')); cono(q, 1812, 4212, 17, hexc('#5a6c86'))
    q.poly(PA, hexc('#d9d0ba')); muro(q, PA, 8)
    techo(q, 1140, 3920, 36, 22, 1.2, hexc('#e4dfd2'), .7); techo(q, 1165, 3945, 20, 12, .5, hexc('#dcd6c6'), .5)
    for x, y in PA[:-1]: cono(q, x, y, 12, hexc('#3f8f8a'))
    cono(q, 1128, 3900, 14, hexc('#3f8f8a'), True)
    cono(q, 1265, 3980, 26, hexc('#e8e4d8')); cono(q, 1265, 3980, 15, hexc('#dfe6ea'), True)
    cono(q, 989, 2842, 30, hexc('#b8b0a0')); cono(q, 989, 2842, 20, hexc('#2c2c34'))
    cono(q, 935, 4021, 24, hexc('#a89a80')); cono(q, 935, 4021, 12, hexc('#8a4438'))
    for s in sites:
        if s['e']: singular(q, s, False)
    for s in est:
        x, y = s['x'], s['y']; pi = hexc('#cfcabd')
        q.poly(circ(x, y, 16), hexc('#7d7565')); q.poly(circ(x, y, 14.5), hexc('#ddd3ba'))
        q.poly(rect(x, y, 6, 9.5, .3)[:4], pi * .62); q.poly(rect(x - .8, y - .8, 5, 8.4, .3)[:4], pi); q.poly(rect(x, y - 3, 10, 2.6, .3)[:4], pi * .94)
        q.poly(circ(x - .6, y - 5, 4), pi * .7); q.poly(circ(x - 1, y - 5.6, 3.3), pi * 1.1)
    print('vectores listos', flush=True)


def guardar(full):
    T = 2000; z = 3; im = full
    while True:
        h, w = im.shape[:2]
        if z == 0:
            cv2.imwrite('../docs/c/0.webp', im[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 84]); break
        for j in range(-(-h // T)):
            for i in range(-(-w // T)):
                cv2.imwrite(f'../docs/c/{z}_{i}_{j}.webp', im[j * T:j * T + T, i * T:i * T + T, ::-1], [cv2.IMWRITE_WEBP_QUALITY, 80 if z == 3 else 82])
        im = cv2.resize(im, (w // 2, h // 2), interpolation=cv2.INTER_AREA); z -= 1
    cv2.imwrite('/tmp/ciudad.png', cv2.resize(im, (im.shape[1], im.shape[0]))[..., ::-1])


def datos():
    out = [];  seen = set()
    for s in sites:
        i = 'ap-' + slug(s['n'])
        if i in seen: i += '-' + slug(s['r'])
        seen.add(i)
        out.append(dict(id=i, x=s['x'], y=s['y'], t=s['t'], k=s['k'], n=s['n'], o=s['o'], r=s['r'], d=s['d']))
    DES = dict([l.split('|', 1) for l in open('calles.txt').read().strip().splitlines()])
    for c, es, en, p in streets:
        if not es or es in seen: continue
        seen.add(es)
        i = 'ap-' + slug(es)
        if i in seen: i += '-2'
        seen.add(i)
        q = spline(L(p), 8); le = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        n = max(1, int(le[-1] // 1300)); et = []
        for j in range(n):
            t = le[-1] * (j + .5) / n; k = int(np.searchsorted(le, t)); a, b = q[max(0, k - 5)], q[min(len(q) - 1, k + 5)]
            an = np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])); an = (an + 90) % 180 - 90
            et.append([round(float(q[k][0])), round(float(q[k][1])), round(float(an))])
        m = et[len(et) // 2]
        out.append(dict(id=i, x=m[0], y=m[1], t='C', k=2 if c == 'a' else 3, n=es, o=en, r='Calles', d=DES[es], e=et))
    open('../docs/aguas-profundas.json', 'w').write('[\n' + ',\n'.join(json.dumps(o, ensure_ascii=False) for o in out) + '\n]\n')
    print(len(out), 'lugares')


if __name__ == '__main__':
    if 'datos' in sys.argv: datos()
    else: main()
