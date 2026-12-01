"""Story objects and set pieces -> assets/objects/*.svg

Flat base colours only (albedo); light comes from the compositor. Only what the script needs.
Colours: INK silhouettes, CHAR walls/wood in shadow, WOOD a slightly warmer dark, TIN metal,
OX ledger cover, BRASS lock, PAPER pages/envelope.
"""
import math
from pathlib import Path

from svgkit import capsule, ellipse, poly, smooth, write_svg

OUT = Path(__file__).resolve().parent / "objects"
INK, CHAR, WOOD, TIN = "#07090D", "#16191F", "#241C17", "#2A2F36"
OX, BRASS, PAPER, ENV = "#6B1E1C", "#B98A3E", "#CFC6B2", "#8A6B45"


def g(fill, body):
    return f'<g fill="{fill}">{body}</g>'


def P(d, fill=None):
    return f'<path d="{d}"' + (f' fill="{fill}"' if fill else "") + "/>"


# ------------------------------------------------------------------ ledger + lock
def ledger_front():
    """Closed ledger seen from the front, 600 x 820: oxblood cloth cover, brass hasp + padlock."""
    b = P(smooth([(30, 26), (560, 18), (578, 40), (582, 780), (560, 800), (36, 806), (16, 786), (14, 50)], tension=0.2), OX)
    b += P(poly([(14, 50), (52, 46), (58, 790), (16, 786)]), "#4A1414")                # spine shade
    for y in (170, 650):                                                               # cloth bands
        b += P(poly([(16, y), (580, y - 6), (580, y + 14), (16, y + 20)]), "#541716")
    b += P(poly([(500, 392), (584, 388), (586, 420), (502, 424)]), "#7A5A26")              # hasp strap
    b += P(smooth([(538, 480), (536, 432), (556, 402), (590, 400), (612, 428), (614, 480), (598, 480),
                   (598, 434), (588, 418), (562, 418), (552, 434), (554, 480)], tension=0.3), "#9C7432")  # shackle
    b += P(smooth([(520, 470), (630, 470), (636, 500), (636, 568), (622, 588), (528, 588), (514, 568), (514, 500)], tension=0.2), BRASS)
    b += P(poly([(514, 540), (636, 540), (636, 568), (622, 588), (528, 588), (514, 568)]), "#8E6A2C")  # lower half in shade
    b += '<ellipse cx="575" cy="518" rx="7" ry="10" fill="#3A2A12"/><rect x="572" y="522" width="6" height="18" fill="#3A2A12"/>'
    return 640, 820, b


def padlock_detail(broken=False):
    """Large brass padlock, 400 x 520. broken: shackle snapped open and twisted."""
    if not broken:
        sh = smooth([(90, 250), (90, 140), (130, 70), (200, 52), (270, 70), (310, 140), (310, 250), (270, 250),
                     (270, 150), (245, 108), (200, 96), (155, 108), (130, 150), (130, 250)], tension=0.3)
    else:
        sh = smooth([(90, 250), (84, 150), (110, 80), (170, 46), (230, 40), (250, 60), (214, 78), (160, 102),
                     (128, 160), (130, 250)], tension=0.3)
    b = P(sh, "#8F6A2E")
    b += P(smooth([(40, 240), (360, 240), (372, 270), (372, 470), (350, 500), (50, 500), (28, 470), (28, 270)], tension=0.2), BRASS)
    b += f'<ellipse cx="200" cy="350" rx="20" ry="30" fill="#2A1E0C"/><rect x="190" y="360" width="20" height="60" fill="#2A1E0C"/>'
    return 400, 520, b


def ledger_open_vouchers():
    """Open ledger seen from above (blank bank vouchers inside), 1200 x 760. No legible text."""
    b = P(poly([(20, 60), (590, 30), (600, 730), (30, 740)]), OX)
    b += P(poly([(600, 30), (1180, 60), (1170, 740), (600, 730)]), OX)
    b += P(poly([(60, 90), (585, 66), (592, 700), (70, 708)]), PAPER)
    b += P(poly([(608, 66), (1140, 90), (1130, 708), (608, 700)]), PAPER)
    for k in range(9):    # faint ruled lines only, no text
        y = 150 + k * 62
        b += P(poly([(110, y), (560, y - 18), (560, y - 14), (110, y + 4)]), "#B8AE98")
        b += P(poly([(640, y - 16), (1100, y + 2), (1100, y + 6), (640, y - 12)]), "#B8AE98")
    b += P(poly([(590, 30), (610, 30), (608, 735), (592, 735)]), "#3A0F0E")
    return 1200, 760, b


# ------------------------------------------------------------------ hands (close-ups)
def finger(x, y, ang, length, w):
    a = math.radians(ang)
    return P(capsule((x, y), w, (x + length * math.sin(a), y - length * math.cos(a)), w * 0.86))


def finger_stack(base_x, top_y, tip_dx, n, fw, gap, curl):
    """Fused curled fingers as ONE outline: n fingers stacked vertically, starting at base_x and
    reaching base_x + tip_dx (negative = pointing left). Gentle notches between fingers."""
    sgn = 1 if tip_dx > 0 else -1
    out, inner = [], []
    for k in range(n):
        y0 = top_y + k * (fw + gap)
        L = abs(tip_dx) * (1 - 0.08 * abs(k - 1.2)) * (0.9 if k == n - 1 else 1)
        tip = base_x + sgn * L
        out += [(base_x + sgn * 8, y0 + 4), (tip - sgn * fw * 0.45, y0 + curl), (tip, y0 + fw * 0.5 + curl),
                (tip - sgn * fw * 0.45, y0 + fw + curl), (base_x + sgn * 10, y0 + fw + gap * 0.5)]
    return out


def hands_clutch_ledger():
    """Two hands pressing the closed ledger to a shirt front. 1600 x 1000. Fingers curl over the
    ledger's edges (palms behind); the lock stays visible. Hands + forearms are INK."""
    W, H = 1600, 1500                      # body continues below the hands (frame bottom)
    shirt = P(smooth([(470, -40), (1660, -40), (1660, 1540), (-60, 1540), (-20, 1200), (150, 760), (300, 420), (400, 120)], tension=0.3), "#0F1216")
    shirt += P(poly([(760, -40), (840, -40), (825, 1540), (775, 1540)]), "#111419")      # placket shadow
    ledger = f'<g transform="translate(520,90) rotate(-6) scale(0.95)">{ledger_front()[2]}</g>'
    # left hand: forearm from lower left, palm on the shirt, four fingers over the left edge
    left = [(60, 1540), (130, 1150), (250, 790), (340, 650), (440, 560), (520, 470)]
    left += finger_stack(525, 430, 118, 4, 50, 8, 6)
    left += [(500, 690), (430, 770), (380, 860), (330, 1150), (300, 1540)]
    # right hand: forearm from the right, fingers over the right edge above the lock
    right = [(1600, 560), (1430, 400), (1300, 300), (1190, 230), (1128, 150)]
    right += finger_stack(1122, 130, -112, 4, 46, 8, -4)
    right += [(1150, 368), (1230, 440), (1360, 540), (1600, 720)]
    return W, H, shirt + ledger + g(INK, P(smooth(left, tension=0.38)) + P(smooth(right, tension=0.38)))


def hand_envelope():
    """A hand slipping a folded brown envelope into another, cupped hand; 1600 x 900."""
    env = P(poly([(600, 360), (1010, 320), (1040, 540), (630, 585)]), ENV)
    env += P(poly([(600, 360), (1010, 320), (810, 455)]), "#6E5333")
    giver = [(0, 470), (260, 420), (470, 400), (600, 390), (700, 372), (760, 380), (745, 410), (660, 430),
             (640, 520), (560, 600), (380, 640), (0, 700)]                                # thumb on top, fingers behind
    taker = [(1600, 640), (1350, 600), (1150, 610), (1020, 640), (960, 660), (930, 690), (960, 712),
             (1000, 704), (990, 735), (1030, 760), (1150, 790), (1350, 790), (1600, 800)]  # cupped palm, fingers curled
    return 1600, 900, env + g(INK, P(smooth(giver, tension=0.38)) + P(smooth(taker, tension=0.38)))


def hands_cup():
    """Two hands cradling a tea cup; fingers wrap the cup body. 1200 x 900."""
    cup = P(smooth([(420, 360), (780, 360), (760, 560), (700, 620), (500, 620), (440, 560)], tension=0.3))
    cup += P(smooth([(780, 410), (860, 420), (870, 500), (790, 520), (790, 495), (840, 488), (838, 440), (776, 438)], tension=0.3))
    left = [(120, 900), (190, 700), (300, 580), (420, 500), (450, 520)] + finger_stack(440, 520, 150, 3, 30, 5, 4) + \
           [(430, 640), (360, 720), (320, 900)]
    right = [(1080, 900), (1010, 700), (900, 590), (800, 530), (770, 550)] + finger_stack(770, 550, -130, 3, 30, 5, 4) + \
            [(780, 660), (850, 740), (880, 900)]
    return 1200, 900, g(INK, cup + P(smooth(left, tension=0.38)) + P(smooth(right, tension=0.38)))


# ------------------------------------------------------------------ furniture & set pieces
def chair_wood():
    """Old wooden shop chair, 3/4 profile, 520 x 900."""
    b = ""
    b += P(poly([(70, 440), (420, 420), (450, 470), (90, 492)]))                       # seat
    for x0, x1 in [(90, 96), (400, 410), (150, 150), (440, 446)]:                       # legs
        b += P(poly([(x0, 470), (x0 + 22, 470), (x1 + 20, 890), (x1, 890)]))
    b += P(poly([(100, 640), (430, 628), (430, 646), (100, 658)]))                       # stretcher
    b += P(poly([(80, 60), (104, 60), (110, 470), (86, 470)]))                           # back posts
    b += P(poly([(380, 70), (404, 70), (414, 440), (390, 440)]))
    b += P(smooth([(70, 50), (230, 20), (420, 56), (420, 100), (230, 70), (76, 96)], tension=0.3))  # top rail
    for x in (160, 230, 300):                                                            # spindles
        b += P(poly([(x, 80), (x + 12, 80), (x + 16, 440), (x + 4, 440)]))
    return 520, 900, g(WOOD, b)


def tin_door():
    """Corrugated tin shop shutter (ঝাঁপ) in a wooden frame, 1400 x 1700. Ribs as alternating
    light/dark bands so a side light reads them; a gap at the bottom for street light."""
    b = P(poly([(0, 0), (1400, 0), (1400, 1700), (0, 1700)]), WOOD)
    b += P(poly([(70, 60), (1330, 60), (1330, 1620), (70, 1620)]), TIN)
    for k in range(32):
        x = 80 + k * 39
        b += P(poly([(x, 66), (x + 16, 66), (x + 18, 1612), (x + 2, 1612)]), "#1E2228")
        b += P(poly([(x + 19, 66), (x + 25, 66), (x + 27, 1612), (x + 21, 1612)]), "#3A414A")
    for y in (420, 900, 1380):
        b += P(poly([(70, y), (1330, y - 4), (1330, y + 22), (70, y + 26)]), "#20252B")
    b += P(poly([(640, 820), (760, 818), (762, 860), (642, 862)]), "#262A30")             # bolt plate
    b += P(poly([(70, 1620), (1330, 1620), (1330, 1650), (70, 1650)]), "#000000")         # gap (lit separately)
    return 1400, 1700, b


def bulb_wire():
    """Bare bulb hanging on a twisted wire, 200 x 1200 (bulb at the bottom)."""
    b = P(poly([(96, 0), (104, 0), (104, 1010), (96, 1010)]), INK)
    b += P(poly([(84, 1000), (116, 1000), (118, 1060), (82, 1060)]), "#30333A")
    b += P(smooth([(82, 1060), (118, 1060), (150, 1110), (148, 1160), (100, 1196), (52, 1160), (50, 1110)], tension=0.35), "#E8C27A")
    return 200, 1200, b


def hurricane_lantern():
    b = P(poly([(130, 0), (170, 0), (170, 30), (130, 30)]))
    b += P(smooth([(90, 40), (210, 40), (230, 70), (70, 70)], tension=0.2))
    b += P(smooth([(100, 70), (200, 70), (232, 180), (210, 300), (90, 300), (68, 180)], tension=0.35), "#E0B060")
    for x in (82, 214):
        b += P(poly([(x, 70), (x + 6, 70), (x + 6, 310), (x, 310)]))
    b += P(smooth([(60, 300), (240, 300), (250, 380), (50, 380)], tension=0.2))
    b += P(poly([(140, 150), (160, 150), (164, 250), (136, 250)]), "#FFE2A0")
    return 300, 390, g(INK, b)


def ceiling_fan():
    """Ceiling fan seen slightly from below, 1400 x 420."""
    b = P(poly([(690, 0), (710, 0), (712, 170), (688, 170)]))
    b += P(smooth([(620, 170), (780, 170), (800, 220), (760, 260), (640, 260), (600, 220)], tension=0.3))
    b += P(smooth([(640, 230), (90, 300), (60, 330), (110, 345), (650, 262)], tension=0.3))
    b += P(smooth([(760, 230), (1310, 300), (1340, 330), (1290, 345), (750, 262)], tension=0.3))
    b += P(smooth([(700, 255), (740, 410), (700, 418), (660, 410)], tension=0.3))
    return 1400, 420, g(INK, b)


def window_grille(w=900, h=1200):
    """Window with a Bangladeshi iron grille (vertical bars, two rails, a simple lozenge row)."""
    b = P(poly([(0, 0), (w, 0), (w, 40), (0, 40)])) + P(poly([(0, h - 40), (w, h - 40), (w, h), (0, h)]))
    b += P(poly([(0, 0), (40, 0), (40, h), (0, h)])) + P(poly([(w - 40, 0), (w, 0), (w, h), (w - 40, h)]))
    for k in range(1, 9):
        x = k * w / 9
        b += P(poly([(x - 7, 40), (x + 7, 40), (x + 7, h - 40), (x - 7, h - 40)]))
    for y in (h * 0.33, h * 0.66):
        b += P(poly([(40, y - 8), (w - 40, y - 8), (w - 40, y + 8), (40, y + 8)]))
    for k in range(9):
        cx, cy = (k + 0.5) * w / 9, h * 0.5
        b += P(poly([(cx, cy - 60), (cx + 46, cy), (cx, cy + 60), (cx - 46, cy)]).replace("Z", "") +
               f" M{cx:.1f},{cy - 44:.1f} L{cx + 32:.1f},{cy:.1f} L{cx:.1f},{cy + 44:.1f} L{cx - 32:.1f},{cy:.1f} Z",
               None).replace("<path", '<path fill-rule="evenodd"')
    return w, h, g(INK, b)


def shelf_jars():
    """Plank shelves with jars, tins and bottles, 1000 x 1500."""
    b = ""
    for y in (300, 620, 940, 1260):
        b += P(poly([(0, y), (1000, y), (1000, y + 26), (0, y + 26)]))
    b += P(poly([(0, 0), (30, 0), (30, 1500), (0, 1500)])) + P(poly([(970, 0), (1000, 0), (1000, 1500), (970, 1500)]))
    import random
    rnd = random.Random(7)
    for y in (300, 620, 940, 1260):
        x = 50
        while x < 930:
            kind = rnd.choice(["jar", "tin", "bottle", "box", "jar"])
            if kind == "jar":
                w, h = rnd.randint(60, 90), rnd.randint(110, 170)
                b += P(smooth([(x, y), (x + w, y), (x + w, y - h + 20), (x + w - 10, y - h), (x + 10, y - h), (x, y - h + 20)], tension=0.2))
                b += P(poly([(x + 8, y - h - 18), (x + w - 8, y - h - 18), (x + w - 8, y - h + 2), (x + 8, y - h + 2)]))
            elif kind == "tin":
                w, h = rnd.randint(70, 110), rnd.randint(90, 140)
                b += P(poly([(x, y), (x + w, y), (x + w, y - h), (x, y - h)]))
            elif kind == "bottle":
                w, h = rnd.randint(40, 56), rnd.randint(170, 220)
                b += P(smooth([(x, y), (x + w, y), (x + w, y - h * 0.6), (x + w * 0.66, y - h * 0.75), (x + w * 0.66, y - h),
                                (x + w * 0.34, y - h), (x + w * 0.34, y - h * 0.75), (x, y - h * 0.6)], tension=0.2))
            else:
                w, h = rnd.randint(110, 160), rnd.randint(70, 110)
                b += P(poly([(x, y), (x + w, y), (x + w - 6, y - h), (x + 6, y - h)]))
            x += w + rnd.randint(10, 34)
    return 1000, 1500, g(INK, b)


def counter():
    b = P(poly([(0, 0), (1400, 0), (1400, 40), (0, 40)]))
    b += P(poly([(20, 40), (1380, 40), (1380, 420), (20, 420)]), WOOD)
    for x in range(60, 1380, 220):
        b += P(poly([(x, 60), (x + 8, 60), (x + 8, 400), (x, 400)]), "#1A1410")
    return 1400, 420, g(INK, b)


def floor_planks(w=3000, h=500):
    """Wooden floor in perspective (horizon at the top); one plank sits slightly raised (loose)."""
    b = P(poly([(0, 0), (w, 0), (w, h), (0, h)]), "#231D18")
    vx = w / 2
    for k in range(-14, 15):
        x0 = vx + k * 60
        x1 = vx + k * 260
        b += P(poly([(x0 - 2, 0), (x0 + 2, 0), (x1 + 6, h), (x1 - 6, h)]), "#0E0C0A")
    b += P(poly([(vx + 60, 0), (vx + 120, 0), (vx + 520, h), (vx + 260, h)]), "#2E261F")   # the loose board
    b += P(poly([(vx + 58, 0), (vx + 64, 0), (vx + 268, h), (vx + 256, h)]), "#050404")   # its raised edge gap
    return w, h, b


def envelope():
    b = P(poly([(0, 30), (500, 0), (520, 300), (20, 330)]), ENV)
    b += P(poly([(0, 30), (500, 0), (260, 170)]), "#6E5333")
    return 520, 330, b


def teacups_plate():
    b = ""
    for cx in (220, 620):
        b += P(smooth([(cx - 150, 250), (cx + 150, 250), (cx + 130, 270), (cx - 130, 270)], tension=0.2))
        b += P(smooth([(cx - 90, 120), (cx + 90, 120), (cx + 78, 220), (cx + 40, 252), (cx - 40, 252), (cx - 78, 220)], tension=0.3))
        b += P(smooth([(cx + 88, 140), (cx + 130, 150), (cx + 128, 200), (cx + 80, 210), (cx + 82, 192), (cx + 110, 186), (cx + 110, 160), (cx + 86, 158)], tension=0.3))
    b += P(smooth([(820, 262), (1180, 262), (1160, 282), (840, 282)], tension=0.2))          # plate
    for k, x in enumerate((880, 960, 1040, 1110, 920, 1010)):
        y = 250 if k < 4 else 220
        b += f'<ellipse cx="{x}" cy="{y}" rx="44" ry="30"/>'                                   # piyaju
    return 1200, 300, g(INK, b)


def file_rack():
    b = ""
    for x in (0, 560):
        b += P(poly([(x, 0), (x + 24, 0), (x + 24, 1500), (x, 1500)]))
    import random
    rnd = random.Random(3)
    for y in (260, 560, 860, 1160, 1460):
        b += P(poly([(0, y), (584, y), (584, y + 16), (0, y + 16)]))
        x = 30
        while x < 550:
            w, h = rnd.randint(40, 80), rnd.randint(160, 250)
            b += P(poly([(x, y), (x + w, y), (x + w - 4, y - h), (x + 4, y - h)]))
            x += w + rnd.randint(2, 10)
    return 600, 1500, g(INK, b)


def desk_lamp():
    b = P(smooth([(40, 560), (260, 560), (250, 600), (50, 600)], tension=0.2))
    b += P(capsule((150, 560), 14, (210, 300), 12) + capsule((210, 300), 12, (110, 120), 12))
    b += P(smooth([(60, 80), (190, 60), (250, 160), (40, 200)], tension=0.3))
    return 300, 600, g(INK, b)


def sofa():
    b = P(smooth([(0, 420), (40, 160), (120, 120), (1300, 120), (1380, 160), (1400, 420), (1400, 560), (0, 560)], tension=0.15))
    b += P(smooth([(-10, 300), (80, 260), (130, 300), (110, 560), (-10, 560)], tension=0.3))
    b += P(smooth([(1290, 300), (1380, 260), (1430, 300), (1430, 560), (1300, 560)], tension=0.3))
    for x in (60, 1340):
        b += P(poly([(x, 560), (x + 30, 560), (x + 26, 640), (x + 4, 640)]))
    return 1440, 640, g(INK, b)


def tong_stall():
    """Tea stall across the lane: awning, counter, kettle, bench. 1200 x 1000."""
    b = P(poly([(0, 120), (1200, 60), (1200, 120), (0, 190)]))                            # tin awning
    b += P(poly([(60, 160), (90, 160), (90, 1000), (60, 1000)])) + P(poly([(1110, 120), (1140, 120), (1140, 1000), (1110, 1000)]))
    b += P(poly([(140, 600), (1060, 600), (1060, 1000), (140, 1000)]))                    # counter
    b += P(smooth([(400, 600), (390, 520), (430, 470), (520, 470), (560, 520), (620, 500), (570, 560), (560, 600)], tension=0.3))  # kettle
    b += P(poly([(700, 520), (760, 520), (756, 600), (704, 600)])) + P(poly([(790, 540), (840, 540), (836, 600), (794, 600)]))  # glasses
    b += P(poly([(-200, 820), (60, 820), (60, 850), (-200, 850)]))                        # bench
    return 1200, 1000, g(INK, b)


def street_light():
    b = P(poly([(90, 80), (110, 80), (118, 1600), (82, 1600)]))
    b += P(smooth([(100, 80), (180, 40), (300, 50), (300, 70), (190, 68), (110, 100)], tension=0.3))
    b += P(smooth([(250, 66), (340, 66), (330, 96), (260, 96)], tension=0.3))
    b += P(poly([(262, 96), (328, 96), (322, 110), (268, 110)]), "#E8D2A0")
    return 360, 1600, g(INK, b)


def lane_houses():
    """Narrow bazaar lane: tin awnings and leaning walls on both sides, sagging wires. 3000 x 1400."""
    b = ""
    b += P(poly([(0, 0), (900, 0), (1180, 380), (1180, 1400), (0, 1400)]))               # left wall mass
    b += P(poly([(3000, 0), (2100, 0), (1820, 380), (1820, 1400), (3000, 1400)]))        # right wall mass
    for k in range(4):                                                                     # awnings
        y = 300 + k * 260
        b += P(poly([(0, y), (1050 - k * 40, y + 120), (1050 - k * 40, y + 140), (0, y + 30)]))
        b += P(poly([(3000, y + 40), (1950 + k * 40, y + 150), (1950 + k * 40, y + 170), (3000, y + 70)]))
    for k in range(3):                                                                     # wires
        y = 160 + k * 70
        b += f'<path d="M0,{y} Q1500,{y + 220} 3000,{y - 30}" fill="none" stroke="{INK}" stroke-width="6"/>'
    return 3000, 1400, g(INK, b)


def glass_frame():
    b = P(poly([(0, 0), (500, 0), (500, 380), (0, 380)]), WOOD)
    b += P(poly([(30, 30), (470, 30), (470, 350), (30, 350)]), "#3E4650")
    b += P(poly([(150, 110), (350, 110), (350, 270), (150, 270)]), PAPER)                 # the receipt (no text)
    b += P(poly([(30, 30), (200, 30), (60, 350), (30, 350)]), "#56606B")                   # glass reflection band
    return 500, 380, b


def veranda_railing():
    b = P(poly([(0, 0), (3000, 0), (3000, 40), (0, 40)]))
    b += P(poly([(0, 560), (3000, 560), (3000, 600), (0, 600)]))
    for k in range(60):
        x = k * 50 + 20
        b += P(poly([(x, 40), (x + 10, 40), (x + 10, 560), (x, 560)]))
        if k % 3 == 0:
            b += f'<circle cx="{x + 5}" cy="300" r="22" fill="none" stroke="{INK}" stroke-width="9"/>'
    return 3000, 600, g(INK, b)


def godown_door():
    b = P(poly([(0, 0), (1400, 0), (1400, 1600), (0, 1600)]), "#1A1C1E")
    b += P(poly([(100, 100), (690, 100), (690, 1600), (100, 1600)]), "#24272A")
    b += P(poly([(710, 100), (1300, 100), (1300, 1600), (710, 1600)]), "#202326")
    for y in range(160, 1600, 160):
        b += P(poly([(100, y), (1300, y), (1300, y + 10), (100, y + 10)]), "#141618")
    return 1400, 1600, b


# ------------------------------------------------------------------ added for the shot list
def desk_table():
    b = P(poly([(0, 0), (1600, 0), (1600, 46), (0, 46)]))
    for x in (40, 1500):
        b += P(poly([(x, 46), (x + 50, 46), (x + 50, 700), (x, 700)]))
    b += P(poly([(100, 46), (1500, 46), (1500, 260), (100, 260)]), "#120E0B")
    return 1600, 700, g(WOOD, b)


def bowl():
    b = P(smooth([(0, 40), (400, 40), (370, 150), (300, 190), (100, 190), (30, 150)], tension=0.3), "#3A3F46")
    b += P(smooth([(10, 40), (390, 40), (380, 62), (20, 62)], tension=0.2), "#5A626C")
    return 400, 200, b


def tiffin():
    b = ""
    for k in range(3):
        y = 120 + k * 150
        b += P(smooth([(20, y), (300, y), (300, y + 140), (20, y + 140)], tension=0.1), "#4C525A")
        b += P(poly([(14, y + 2), (306, y + 2), (306, y + 14), (14, y + 14)]), "#6A7179")
    b += P(poly([(0, 90), (320, 90), (320, 120), (0, 120)]), "#5A6068")
    b += P(smooth([(60, 92), (60, 20), (160, 0), (260, 20), (260, 92), (236, 92), (236, 34), (160, 22), (84, 34), (84, 92)], tension=0.3), "#3E444B")
    return 320, 580, b


def cng():
    """CNG auto-rickshaw in profile, facing right, 1500 x 1000: rounded hood, open rear sides with
    a grille door (see-through), one wheel each end in profile."""
    outer = smooth([(160, 830), (150, 420), (220, 230), (420, 120), (900, 110), (1120, 160), (1260, 300),
                    (1350, 520), (1420, 700), (1420, 830)], tension=0.25)
    opening = poly([(330, 300), (900, 290), (905, 720), (330, 720)])
    screen = poly([(1040, 250), (1190, 320), (1280, 520), (1040, 520)])
    b = f'<path d="{outer} {opening} {screen}" fill="#1B2A22" fill-rule="evenodd"/>'
    for k in range(8):                                                                                     # grille door
        x = 360 + k * 72
        b += P(poly([(x, 300), (x + 8, 300), (x + 8, 720), (x, 720)]), INK)
    b += P(poly([(330, 500), (905, 500), (905, 512), (330, 512)]), INK)
    b += f'<circle cx="420" cy="860" r="120" fill="{INK}"/><circle cx="1260" cy="870" r="100" fill="{INK}"/>'
    b += P(poly([(1380, 640), (1424, 640), (1424, 676), (1380, 676)]), "#E9D8A8")                          # headlamp
    return 1500, 1000, b


def thana_front():
    """Police-station front: steps, a lit doorway with a grille gate, a covered porch. 2000 x 1400."""
    b = P(poly([(0, 300), (2000, 300), (2000, 1400), (0, 1400)]), "#1C1F24")
    b += P(poly([(-50, 220), (2050, 220), (2050, 320), (-50, 320)]), "#121418")
    b += P(poly([(820, 560), (1180, 560), (1180, 1180), (820, 1180)]), "#E9C98C")                          # lit doorway
    for k in range(1, 6):
        x = 820 + k * 60
        b += P(poly([(x - 5, 560), (x + 5, 560), (x + 5, 1180), (x - 5, 1180)]), INK)
    for k in range(5):                                                                                     # steps
        y = 1180 + k * 44
        b += P(poly([(700 - k * 40, y), (1300 + k * 40, y), (1300 + k * 40, y + 44), (700 - k * 40, y + 44)]), "#24282E")
    for x in (560, 1400):
        b += P(poly([(x, 320), (x + 50, 320), (x + 50, 1180), (x, 1180)]), "#15171B")
    for x in (200, 1650):
        b += P(poly([(x, 600), (x + 160, 600), (x + 160, 860), (x, 860)]), "#0C0E11")                      # dark windows
    return 2000, 1400, b


def warehouse_shutter():
    """Big rolling shutter in a brick-frame opening, 1800 x 1500 (the shutter is a separate panel)."""
    b = P(poly([(0, 0), (1800, 0), (1800, 1500), (0, 1500)]), "#1E1A17")
    b += P(poly([(200, 260), (1600, 260), (1600, 1500), (200, 1500)]), "#050505")
    return 1800, 1500, b


def shutter_panel():
    b = P(poly([(0, 0), (1400, 0), (1400, 1240), (0, 1240)]), TIN)
    for y in range(0, 1240, 34):
        b += P(poly([(0, y), (1400, y), (1400, y + 8), (0, y + 8)]), "#1D2126")
    b += P(poly([(0, 1200), (1400, 1200), (1400, 1240), (0, 1240)]), "#3A3F46")
    return 1400, 1240, b


def key_ribbon():
    b = f'<path d="M40,20 C120,120 60,240 150,320" fill="none" stroke="#7A1E1C" stroke-width="10"/>'
    b += f'<circle cx="160" cy="340" r="34" fill="none" stroke="{BRASS}" stroke-width="12"/>'
    b += P(poly([(180, 360), (196, 350), (300, 470), (284, 480)]), BRASS)
    b += P(poly([(256, 440), (280, 420), (296, 440), (272, 460)]), BRASS)
    return 320, 500, b


def glass():
    b = P(poly([(0, 0), (160, 0), (146, 260), (14, 260)]), "#6E8090")
    b += P(poly([(10, 90), (150, 90), (146, 250), (14, 250)]), "#8DA4B5")
    b += P(poly([(20, 10), (44, 10), (40, 240), (26, 240)]), "#C8D6E0")
    return 160, 260, b


def stamp_desk():
    """Ten-years-ago desk detail: a rubber stamp and a stack of papers (no text). 1200 x 600."""
    b = P(poly([(0, 420), (1200, 420), (1200, 600), (0, 600)]), WOOD)
    b += P(poly([(200, 380), (760, 360), (780, 420), (210, 430)]), PAPER)
    b += P(poly([(220, 360), (770, 342), (776, 362), (226, 378)]), "#BDB39E")
    b += P(smooth([(900, 120), (980, 120), (990, 300), (890, 300)], tension=0.2), "#2A2018")
    b += P(poly([(860, 300), (1020, 300), (1020, 360), (860, 360)]), "#1A1410")
    return 1200, 600, b


def voucher_bundle():
    b = ""
    for k in range(7):
        y = 300 - k * 22
        b += P(poly([(60 + k * 3, y), (900 + k * 2, y - 8), (910 + k * 2, y + 16), (64 + k * 3, y + 24)]),
               PAPER if k % 2 else "#BFB6A2")
    b += P(poly([(420, 120), (470, 120), (480, 330), (430, 330)]), "#7A1E1C")                              # band
    return 960, 360, b


def hand_lift_board():
    """Detail: a hand lifting a loose floorboard; the ledger and its key underneath. 1600 x 900.
    No background: the floor comes from the scene so there is never an edge."""
    b = P(poly([(460, 320), (1140, 320), (1140, 760), (460, 760)]), "#030303")                             # cavity
    b += f'<g transform="translate(560,360) scale(0.5)">{ledger_front()[2]}</g>'
    b += f'<g transform="translate(900,420) scale(0.55)">{key_ribbon()[2]}</g>'
    b += P(poly([(440, 330), (1160, 300), (1180, 120), (460, 150)]), "#2B241E")                            # board, raised
    b += g(INK, P(smooth([(1120, 160), (1300, 120), (1600, 150), (1600, 330), (1320, 300), (1180, 260)], tension=0.35))
           + P(smooth([(1120, 160), (1060, 180), (1040, 230), (1100, 250), (1180, 260)], tension=0.35)))
    return 1600, 900, b


def hand_rest():
    """A hand coming in from the right and resting flat, fingers forward (seen from above). 1200 x 500."""
    pts = [(1200, 120), (900, 150), (700, 170), (610, 190)] + finger_stack(600, 170, -230, 4, 52, 6, 0) + \
          [(640, 400), (760, 400), (950, 380), (1200, 400)]
    return 1200, 500, g(INK, P(smooth(pts, tension=0.38)))


def hands_write_ledger():
    """Old hands writing in the open red ledger (no legible text), 1400 x 900."""
    w, h, led = ledger_open_vouchers()
    b = f'<g transform="translate(100,80)">{led}</g>'
    pen = P(poly([(860, 300), (880, 292), (1040, 560), (1022, 570)]), "#2A2A2A")
    hand = P(smooth([(990, 430), (1060, 420), (1180, 470), (1400, 520), (1400, 720), (1200, 700), (1050, 600), (980, 520)], tension=0.35))
    hand += P(smooth([(980, 520), (940, 470), (960, 430), (1010, 440)], tension=0.35))
    left = P(smooth([(0, 620), (180, 560), (330, 600), (360, 680), (300, 740), (0, 800)], tension=0.35))
    return 1400, 900, b + pen + g(INK, hand + left)


def rooftops():
    """Wet tin rooftops of a small town, 3000 x 900 (ridges catch the dawn light)."""
    import random
    rnd = random.Random(12)
    b = ""
    x = -60
    while x < 3000:
        w, h = rnd.randint(180, 380), rnd.randint(120, 360)
        y0 = 900 - h
        b += P(poly([(x, 900), (x, y0 + 60), (x + w / 2, y0), (x + w, y0 + 60), (x + w, 900)]), "#101318")
        b += P(poly([(x, y0 + 60), (x + w / 2, y0), (x + w / 2 + 8, y0 + 4), (x + 10, y0 + 66)]), "#3A4652")
        x += w - rnd.randint(10, 60)
    b += P(poly([(1400, 300), (1420, 300), (1420, 900), (1400, 900)]), "#101318")                         # a pole
    return 3000, 900, b


OBJECTS = {
    "ledger_front": ledger_front, "padlock": padlock_detail,
    "padlock_broken": lambda: padlock_detail(True), "ledger_open_vouchers": ledger_open_vouchers,
    "hands_clutch_ledger": hands_clutch_ledger, "hand_envelope": hand_envelope, "hands_cup": hands_cup,
    "chair_wood": chair_wood, "tin_door": tin_door, "bulb_wire": bulb_wire,
    "hurricane_lantern": hurricane_lantern, "ceiling_fan": ceiling_fan, "window_grille": window_grille,
    "shelf_jars": shelf_jars, "counter": counter, "floor_planks": floor_planks, "envelope": envelope,
    "teacups_plate": teacups_plate, "file_rack": file_rack, "desk_lamp": desk_lamp, "sofa": sofa,
    "tong_stall": tong_stall, "street_light": street_light, "lane_houses": lane_houses,
    "glass_frame": glass_frame, "veranda_railing": veranda_railing, "godown_door": godown_door,
    "desk_table": desk_table, "bowl": bowl, "tiffin": tiffin, "cng": cng, "thana_front": thana_front,
    "warehouse_shutter": warehouse_shutter, "shutter_panel": shutter_panel, "key_ribbon": key_ribbon,
    "glass": glass, "stamp_desk": stamp_desk, "voucher_bundle": voucher_bundle,
    "hand_lift_board": hand_lift_board, "hand_rest": hand_rest, "hands_write_ledger": hands_write_ledger, "rooftops": rooftops,
}


def main():
    for name, fn in OBJECTS.items():
        w, h, body = fn()
        write_svg(OUT / f"{name}.svg", w, h, body, fill=INK)
    print(f"{len(OBJECTS)} object SVGs -> {OUT}")


if __name__ == "__main__":
    main()
