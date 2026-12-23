import math
import random

from covers_art import GOLD, SOFT, FAINT, afill, aline, line, rect, ellipse, poly, dot, bust, window_grid


def knife_table(d, cx, cy, accent, seed):
    # table
    rect(d, (420, 1350, 1180, 1460), outline=GOLD, width=4, fill=afill(accent, 35), radius=40)
    for x in (480, 1100):
        line(d, (x, 1460, x, 1640), fill=GOLD, width=4)
    # two chairs
    for x in (560, 1040):
        rect(d, (x - 60, 1200, x + 60, 1340), outline=SOFT, width=2, fill=afill(accent, 30), radius=12)
        dot(d, (x, 1185), 14, fill=aline(accent, 180))
    # two knives crossing
    line(d, (650, 1310, 950, 1410), fill=GOLD, width=5)
    line(d, (950, 1310, 650, 1410), fill=GOLD, width=5)
    poly(d, [(650, 1310), (610, 1290), (625, 1330)], outline=GOLD, width=2, fill=afill(accent, 80))
    poly(d, [(950, 1310), (990, 1290), (975, 1330)], outline=GOLD, width=2, fill=afill(accent, 80))
    # plates / debts
    for x in (600, 1000):
        ellipse(d, (x - 55, 1380, x + 55, 1420), outline=SOFT, width=2)
    # overhead lamp
    line(d, (800, 900, 800, 1090), fill=SOFT, width=1)
    ellipse(d, (740, 1090, 860, 1140), outline=GOLD, width=3, fill=afill(accent, 70))


def clock(d, cx, cy, accent, seed):
    # clock face
    ellipse(d, (520, 920, 1080, 1480), outline=GOLD, width=6)
    ellipse(d, (555, 955, 1045, 1445), outline=SOFT, width=2)
    # ticks
    for i in range(12):
        ang = i * math.pi / 6
        x1 = 800 + 230 * math.sin(ang)
        y1 = 1200 - 230 * math.cos(ang)
        x2 = 800 + 205 * math.sin(ang)
        y2 = 1200 - 205 * math.cos(ang)
        line(d, (x1, y1, x2, y2), fill=GOLD if i % 3 == 0 else SOFT, width=4 if i % 3 == 0 else 2)
    # hands at 4:00
    line(d, (800, 1200, 800 + 120 * math.sin(math.pi / 6), 1200 - 120 * math.cos(math.pi / 6)), fill=GOLD, width=6)
    line(d, (800, 1200, 800 + 175 * math.sin(math.pi * 2 / 3), 1200 - 175 * math.cos(math.pi * 2 / 3)), fill=GOLD, width=4)
    dot(d, (800, 1200), 12, fill=aline(accent, 230))
    # small 4 AM mark
    line(d, (800, 1480, 800, 1540), fill=SOFT, width=2)
    line(d, (770, 1540, 830, 1540), fill=SOFT, width=2)


def contract(d, cx, cy, accent, seed):
    # paper
    rect(d, (470, 1010, 1130, 1600), outline=GOLD, width=3, fill=afill(accent, 20))
    # folded corner
    poly(d, [(1010, 1010), (1130, 1130), (1010, 1130)], outline=GOLD, width=2, fill=afill(accent, 55))
    # text lines
    for i in range(9):
        line(d, (530, 1100 + i * 42, 1030, 1100 + i * 42), fill=FAINT, width=1)
    # signature
    line(d, (530, 1490, 850, 1490), fill=(*accent, 160), width=2)
    # signature scrawl
    pts = [(560, 1470), (610, 1505), (660, 1455), (710, 1500), (760, 1465), (810, 1495)]
    line(d, pts, fill=(232, 216, 180, 210), width=4)
    # seal
    ellipse(d, (930, 1410, 1070, 1550), outline=(*accent, 180), width=3)
    ellipse(d, (955, 1435, 1045, 1525), outline=(*accent, 120), width=1)
    line(d, (970, 1480, 1030, 1480), fill=(*accent, 150), width=2)
    # pen
    line(d, (900, 1640, 1120, 1450), fill=GOLD, width=5)
    poly(d, [(1120, 1450), (1150, 1420), (1130, 1470)], outline=GOLD, width=2, fill=afill(accent, 80))


def bricks(d, cx, cy, accent, seed):
    # kiln arch
    d.arc((520, 1030, 1080, 1510), 180, 360, fill=GOLD, width=5)
    line(d, (520, 1270, 520, 1600), fill=GOLD, width=4)
    line(d, (1080, 1270, 1080, 1600), fill=GOLD, width=4)
    # stacked bricks
    for row in range(4):
        for col in range(4 - row):
            x = 590 + col * 110 + row * 55
            y = 1540 - row * 58
            rect(d, (x, y, x + 100, y + 48), outline=GOLD, width=2, fill=afill(accent, 55))
            line(d, (x + 12, y + 14, x + 88, y + 14), fill=(255, 235, 210, 55), width=1)
    # kiln glow
    ellipse(d, (740, 1350, 860, 1440), outline=None, width=0, fill=afill(accent, 90))
    # smoke
    for i in range(4):
        x = 760 + i * 22
        d.arc((x - 30, 900 - i * 30, x + 30, 1000 - i * 30), 200, 340, fill=SOFT, width=2)


def stage(d, cx, cy, accent, seed):
    # curtains
    for x in (360, 1180):
        for i in range(4):
            d.arc((x - 60 + i * 30, 900, x + 60 + i * 30, 1650), 270, 90, fill=(*accent, 80), width=3)
    # spotlight cone
    poly(d, [(800, 900), (500, 1600), (1100, 1600)], outline=None, width=0, fill=(*accent, 28))
    # stage floor
    line(d, (400, 1600, 1200, 1600), fill=GOLD, width=4)
    line(d, (450, 1640, 1150, 1640), fill=SOFT, width=2)
    # performer
    bust(d, 800, 1100, accent, 42, 108, 150)
    # footlights
    for x in range(480, 1130, 90):
        dot(d, (x, 1585), 5, fill=GOLD)


def bed(d, cx, cy, accent, seed):
    # two beds
    for i, x in enumerate((360, 860)):
        rect(d, (x, 1320, x + 380, 1590), outline=GOLD, width=3, fill=afill(accent, 24), radius=10)
        rect(d, (x + 20, 1260, x + 100, 1330), outline=GOLD, width=3, fill=afill(accent, 50), radius=8)
        # pillow
        rect(d, (x + 110, 1300, x + 220, 1360), outline=SOFT, width=2, fill=afill(accent, 45), radius=10)
        # blanket
        line(d, (x + 20, 1430, x + 360, 1430), fill=(*accent, 120), width=2)
        # legs
        line(d, (x + 30, 1590, x + 30, 1640), fill=GOLD, width=3)
        line(d, (x + 350, 1590, x + 350, 1640), fill=GOLD, width=3)
    # nightstand and lamp
    rect(d, (760, 1390, 840, 1590), outline=SOFT, width=2, fill=afill(accent, 35))
    line(d, (800, 1390, 800, 1300), fill=SOFT, width=2)
    poly(d, [(760, 1300), (840, 1300), (820, 1250), (780, 1250)], outline=GOLD, width=2, fill=afill(accent, 70))
    # wall line
    line(d, (300, 1180, 1300, 1180), fill=FAINT, width=2)


def camera(d, cx, cy, accent, seed):
    # tripod
    line(d, (800, 1350, 680, 1660), fill=GOLD, width=4)
    line(d, (800, 1350, 920, 1660), fill=GOLD, width=4)
    line(d, (800, 1350, 800, 1660), fill=GOLD, width=4)
    # camera body
    rect(d, (620, 1080, 980, 1350), outline=GOLD, width=4, fill=afill(accent, 40), radius=18)
    # lens
    ellipse(d, (900, 1140, 1080, 1300), outline=GOLD, width=5)
    ellipse(d, (940, 1175, 1040, 1265), outline=SOFT, width=2, fill=(13, 11, 9, 255))
    ellipse(d, (965, 1195, 1015, 1245), outline=None, width=0, fill=afill(accent, 80))
    # viewfinder
    rect(d, (660, 1020, 780, 1085), outline=GOLD, width=3, fill=afill(accent, 55))
    # film reels
    for x in (690, 790):
        ellipse(d, (x - 35, 1150, x + 35, 1220), outline=SOFT, width=2)
        dot(d, (x, 1185), 5, fill=SOFT)
    # red tally light
    dot(d, (640, 1100), 6, fill=(200, 60, 50, 255))
    # cable
    line(d, (980, 1340, 1120, 1500, 1160, 1650), fill=SOFT, width=2)


def film_edit(d, cx, cy, accent, seed):
    # film strip
    for i, y in enumerate((1080, 1320, 1560)):
        rect(d, (360, y, 1240, y + 190), outline=GOLD, width=3, fill=afill(accent, 20))
        for x in range(380, 1220, 45):
            rect(d, (x, y + 8, x + 24, y + 28), outline=SOFT, width=1)
            rect(d, (x, y + 162, x + 24, y + 182), outline=SOFT, width=1)
        # frames
        for x in range(400, 1180, 130):
            rect(d, (x, y + 38, x + 105, y + 152), outline=SOFT, width=1, fill=afill(accent, 25))
    # scissors
    line(d, (700, 1040, 900, 1270), fill=GOLD, width=5)
    line(d, (900, 1040, 700, 1270), fill=GOLD, width=5)
    ellipse(d, (650, 990, 730, 1060), outline=GOLD, width=3)
    ellipse(d, (870, 990, 950, 1060), outline=GOLD, width=3)
    dot(d, (800, 1155), 7, fill=aline(accent, 230))
    # cut line
    line(d, (800, 1155, 800, 1560), fill=(*accent, 100), width=2)


def desk_lamp(d, cx, cy, accent, seed):
    # desk
    rect(d, (420, 1400, 1180, 1500), outline=GOLD, width=4, fill=afill(accent, 30))
    line(d, (470, 1500, 470, 1640), fill=GOLD, width=4)
    line(d, (1130, 1500, 1130, 1640), fill=GOLD, width=4)
    # lamp
    line(d, (800, 1400, 800, 1180), fill=GOLD, width=4)
    poly(d, [(700, 1180), (900, 1180), (840, 1080), (760, 1080)], outline=GOLD, width=3, fill=afill(accent, 65))
    line(d, (800, 1080, 800, 1020), fill=SOFT, width=2)
    # light cone
    poly(d, [(740, 1180), (860, 1180), (980, 1400), (620, 1400)], outline=None, width=0, fill=(*accent, 22))
    # three chairs / sons
    for x in (540, 660, 780):
        rect(d, (x - 28, 1500, x + 28, 1610), outline=SOFT, width=2, fill=afill(accent, 35), radius=8)
        dot(d, (x, 1480), 11, fill=aline(accent, 160))
    # papers
    rect(d, (900, 1410, 1080, 1490), outline=SOFT, width=2, fill=afill(accent, 30))
    for i in range(3):
        line(d, (920, 1430 + i * 18, 1060, 1430 + i * 18), fill=FAINT, width=1)


def wall(d, cx, cy, accent, seed):
    # brick wall
    for row in range(8):
        for col in range(7):
            x = 350 + col * 130 + (65 if row % 2 else 0)
            y = 1010 + row * 80
            rect(d, (x, y, x + 120, y + 70), outline=FAINT, width=1)
    # slogan lines
    line(d, (440, 1190, 1160, 1190), fill=(*accent, 180), width=10)
    line(d, (440, 1240, 1040, 1240), fill=(*accent, 140), width=7)
    line(d, (440, 1280, 900, 1280), fill=(*accent, 100), width=4)
    # crowd dots below
    random.seed(seed)
    for _ in range(80):
        x = random.randrange(340, 1260)
        y = random.randrange(1450, 1660)
        r = random.randrange(4, 9)
        dot(d, (x, y), r, fill=(*accent, random.randrange(35, 90)))
    # raised arms
    for x in range(380, 1240, 70):
        line(d, (x, 1530, x - 12, 1460), fill=SOFT, width=2)
        line(d, (x, 1530, x + 12, 1460), fill=SOFT, width=2)


def escalator(d, cx, cy, accent, seed):
    # diagonal steps
    for i in range(9):
        x = 480 + i * 70
        y = 1100 + i * 55
        rect(d, (x, y, x + 110, y + 38), outline=GOLD, width=2, fill=afill(accent, 35))
        line(d, (x + 10, y + 38, x + 100, y + 38), fill=SOFT, width=1)
    # handrails
    line(d, (460, 1060, 1140, 1590), fill=GOLD, width=4)
    line(d, (500, 1020, 1180, 1550), fill=SOFT, width=2)
    # side panel
    line(d, (460, 1100, 460, 1640), fill=SOFT, width=2)
    line(d, (1140, 1630, 1140, 1690), fill=SOFT, width=2)
    # lone figure descending
    ellipse(d, (800, 1260, 850, 1310), outline=GOLD, width=3, fill=afill(accent, 65))
    line(d, (825, 1310, 825, 1430), fill=GOLD, width=3)
    line(d, (825, 1350, 790, 1410), fill=GOLD, width=2)
    line(d, (825, 1350, 860, 1410), fill=GOLD, width=2)


def podium(d, cx, cy, accent, seed):
    # crowd dots
    random.seed(seed)
    for _ in range(110):
        x = random.randrange(330, 1270)
        y = random.randrange(1460, 1680)
        dot(d, (x, y), random.randrange(3, 7), fill=(*accent, random.randrange(30, 80)))
    # rays behind the speaker
    for a in range(-40, 41, 20):
        ang = math.radians(a - 90)
        line(d, (800, 1060, 800 + 280 * math.cos(ang), 1060 + 280 * math.sin(ang)), fill=(*accent, 45), width=2)
    # speaker behind the podium
    bust(d, 800, 1120, accent, 38, 96, 132)
    # podium
    poly(d, [(650, 1320), (950, 1320), (1000, 1600), (600, 1600)], outline=GOLD, width=4, fill=afill(accent, 40))
    rect(d, (690, 1370, 910, 1430), outline=SOFT, width=2, fill=afill(accent, 55))
    # microphones in front
    for x in (740, 800, 860):
        line(d, (x, 1320, x, 1210), fill=GOLD, width=3)
        ellipse(d, (x - 18, 1175, x + 18, 1215), outline=GOLD, width=2, fill=afill(accent, 70))


def map(d, cx, cy, accent, seed):
    # map sheet
    rect(d, (400, 1020, 1200, 1600), outline=GOLD, width=3, fill=afill(accent, 16))
    # grid
    for x in range(450, 1200, 80):
        line(d, (x, 1040, x, 1580), fill=FAINT, width=1)
    for y in range(1060, 1600, 80):
        line(d, (420, y, 1180, y), fill=FAINT, width=1)
    # abstract landmass
    coast = [(470, 1120), (600, 1080), (720, 1140), (840, 1090), (980, 1160), (1120, 1130),
             (1100, 1290), (1000, 1360), (1040, 1480), (900, 1540), (780, 1460), (650, 1510), (560, 1410), (470, 1440)]
    poly(d, coast, outline=GOLD, width=3, fill=(*accent, 24))
    # red areas
    random.seed(seed)
    for _ in range(13):
        x = random.randrange(520, 1060)
        y = random.randrange(1160, 1460)
        poly(d, [(x, y), (x + 55, y - 18), (x + 70, y + 30), (x + 20, y + 45)], outline=None, width=0, fill=(*accent, 130))
    # pins
    for x, y in ((600, 1200), (820, 1280), (980, 1380)):
        line(d, (x, y, x, y - 35), fill=GOLD, width=2)
        dot(d, (x, y - 40), 7, fill=GOLD)
    # folded corner
    poly(d, [(1100, 1600), (1200, 1500), (1200, 1600)], outline=GOLD, width=2, fill=afill(accent, 40))


def ballot(d, cx, cy, accent, seed):
    # box
    rect(d, (560, 1250, 1040, 1600), outline=GOLD, width=4, fill=afill(accent, 32), radius=8)
    rect(d, (650, 1200, 950, 1260), outline=GOLD, width=3, fill=afill(accent, 50))
    # slot
    rect(d, (710, 1220, 890, 1240), outline=None, width=0, fill=(13, 11, 9, 255))
    # seal on the front of the box
    ellipse(d, (720, 1400, 880, 1560), outline=GOLD, width=3, fill=afill(accent, 45))
    star = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = 52 if i % 2 == 0 else 21
        star.append((800 + r * math.cos(ang), 1480 + r * math.sin(ang)))
    poly(d, star, outline=GOLD, width=3, fill=afill(accent, 75))
    line(d, (640, 1580, 960, 1580), fill=SOFT, width=2)
    # papers
    for i, x in enumerate((680, 760, 840)):
        rect(d, (x, 1080 + i * 22, x + 90, 1210 + i * 22), outline=SOFT, width=2, fill=afill(accent, 35))
        line(d, (x + 15, 1120 + i * 22, x + 75, 1120 + i * 22), fill=FAINT, width=2)
        line(d, (x + 15, 1150 + i * 22, x + 65, 1150 + i * 22), fill=FAINT, width=1)
    # the ballot being dropped in
    ballot_sheet = [(820, 1010), (960, 1040), (920, 1200), (780, 1170)]
    poly(d, ballot_sheet, outline=GOLD, width=3, fill=afill(accent, 45))
    line(d, [(842, 1090), (862, 1118), (908, 1052)], fill=(*accent, 230), width=5)
    # stars
    for x, y in ((480, 1120), (1130, 1180), (520, 1520), (1100, 1500)):
        dot(d, (x, y), 6, fill=aline(accent, 170))


def net(d, cx, cy, accent, seed):
    # door frame
    rect(d, (480, 980, 1120, 1620), outline=GOLD, width=5, fill=afill(accent, 14))
    # net grid
    for x in range(500, 1120, 45):
        line(d, (x, 980, x, 1620), fill=(*accent, 80), width=1)
    for y in range(1000, 1620, 45):
        line(d, (480, y, 1120, y), fill=(*accent, 80), width=1)
    # knots
    for x in range(500, 1120, 90):
        for y in range(1000, 1620, 90):
            dot(d, (x, y), 3, fill=SOFT)
    # hands pressing from inside
    for x, y in ((620, 1200), (800, 1100), (980, 1280)):
        ellipse(d, (x - 35, y - 50, x + 35, y + 20), outline=GOLD, width=3, fill=afill(accent, 45))
        for dx in (-20, -5, 10, 25):
            line(d, (x + dx, y - 45, x + dx, y - 90), fill=GOLD, width=3)
    # lock
    rect(d, (760, 1440, 840, 1510), outline=GOLD, width=3, fill=afill(accent, 55))
    d.arc((770, 1390, 830, 1460), 180, 360, fill=GOLD, width=3)


def gavel(d, cx, cy, accent, seed):
    # block
    rect(d, (620, 1450, 980, 1540), outline=GOLD, width=4, fill=afill(accent, 40), radius=8)
    # gavel head
    rect(d, (700, 1170, 960, 1280), outline=GOLD, width=4, fill=afill(accent, 55), radius=14)
    # handle
    line(d, (830, 1280, 700, 1450), fill=GOLD, width=8)
    # motion arcs
    for r in (120, 150, 180):
        d.arc((800 - r, 1120 - r, 800 + r, 1120 + r), 200, 340, fill=(*accent, 70), width=2)
    # scales behind
    line(d, (800, 900, 800, 1080), fill=SOFT, width=2)
    line(d, (650, 960, 950, 960), fill=SOFT, width=2)
    for x in (650, 950):
        line(d, (x, 960, x, 1030), fill=SOFT, width=1)
        d.arc((x - 55, 1000, x + 55, 1080), 0, 180, fill=SOFT, width=2)


def window(d, cx, cy, accent, seed):
    # tall window
    rect(d, (600, 900, 1000, 1600), outline=GOLD, width=5, fill=afill(accent, 18))
    line(d, (800, 900, 800, 1600), fill=GOLD, width=3)
    line(d, (600, 1220, 1000, 1220), fill=GOLD, width=3)
    # rain
    random.seed(seed)
    for _ in range(55):
        x = random.randrange(620, 980)
        y = random.randrange(920, 1580)
        line(d, (x, y, x - 12, y + 38), fill=(*accent, random.randrange(30, 80)), width=1)
    # figure at window
    bust(d, 800, 1100, accent, 42, 102, 145)
    # sill
    line(d, (560, 1600, 1040, 1600), fill=GOLD, width=5)


def single_light(d, cx, cy, accent, seed):
    # dark hall with rows of chairs
    for row in range(4):
        for col in range(7):
            x = 360 + col * 130 + (row % 2) * 30
            y = 1360 + row * 65
            rect(d, (x, y, x + 70, y + 55), outline=FAINT, width=1, fill=afill(accent, 18))
    # one lamp
    line(d, (800, 900, 800, 1100), fill=SOFT, width=2)
    poly(d, [(740, 1100), (860, 1100), (830, 1020), (770, 1020)], outline=GOLD, width=3, fill=afill(accent, 80))
    # glow
    ellipse(d, (680, 1060, 920, 1320), outline=None, width=0, fill=(*accent, 18))
    # one seated figure
    bust(d, 800, 1215, accent, 30, 72, 95)
    # light pool
    ellipse(d, (600, 1480, 1000, 1580), outline=None, width=0, fill=(*accent, 30))


def mugshot(d, cx, cy, accent, seed):
    # height chart
    rect(d, (430, 980, 1170, 1600), outline=SOFT, width=2, fill=(13, 11, 9, 255))
    for i in range(7):
        y = 1020 + i * 80
        line(d, (450, y, 1150, y), fill=FAINT, width=1)
        line(d, (450, y, 520, y), fill=SOFT, width=2)
    # portrait frame
    rect(d, (600, 1080, 1000, 1520), outline=GOLD, width=4, fill=afill(accent, 25))
    # silhouette
    bust(d, 800, 1140, accent, 52, 118, 165)
    # number board
    rect(d, (650, 1490, 950, 1560), outline=GOLD, width=3, fill=afill(accent, 45))
    for i in range(6):
        line(d, (680 + i * 40, 1515, 710 + i * 40, 1515), fill=(232, 216, 180, 170), width=3)
    # flash glare
    line(d, (560, 1040, 620, 1100), fill=(232, 216, 180, 80), width=2)
    line(d, (620, 1040, 560, 1100), fill=(232, 216, 180, 80), width=2)


def fist(d, cx, cy, accent, seed):
    # rays
    for a in range(-60, 61, 20):
        ang = math.radians(a - 90)
        line(d, (800, 1080, 800 + 300 * math.cos(ang), 1080 + 300 * math.sin(ang)), fill=(*accent, 40), width=2)
    # forearm
    line(d, (800, 1660, 800, 1390), fill=GOLD, width=30)
    line(d, (778, 1660, 778, 1390), fill=SOFT, width=2)
    line(d, (822, 1660, 822, 1390), fill=SOFT, width=2)
    # palm
    rect(d, (700, 1170, 900, 1400), outline=GOLD, width=6, fill=afill(accent, 62), radius=45)
    # four folded fingers
    for x in (720, 765, 810, 855):
        rect(d, (x, 1080, x + 38, 1210), outline=GOLD, width=4, fill=afill(accent, 55), radius=18)
        line(d, (x + 19, 1100, x + 19, 1190), fill=SOFT, width=1)
    # thumb across the left side
    line(d, [(700, 1310), (650, 1245), (680, 1185)], fill=GOLD, width=20)
    line(d, (690, 1300, 665, 1245), fill=SOFT, width=2)
    # knuckle creases
    for x in (739, 784, 829, 874):
        d.arc((x - 18, 1150, x + 18, 1205), 180, 360, fill=SOFT, width=2)
    # blood
    random.seed(seed)
    for _ in range(26):
        x = random.randrange(600, 1000)
        y = random.randrange(1000, 1230)
        dot(d, (x, y), random.randrange(2, 6), fill=(*accent, random.randrange(60, 170)))


def golden_image(d, cx, cy, accent, seed):
    # frame
    rect(d, (520, 950, 1080, 1540), outline=GOLD, width=8, fill=afill(accent, 22))
    rect(d, (560, 990, 1040, 1500), outline=SOFT, width=2)
    # portrait silhouette
    bust(d, 800, 1070, accent, 46, 108, 155)
    # rays
    for a in range(0, 360, 20):
        ang = math.radians(a)
        x1 = 800 + 300 * math.cos(ang)
        y1 = 1240 + 300 * math.sin(ang)
        x2 = 800 + 360 * math.cos(ang)
        y2 = 1240 + 360 * math.sin(ang)
        line(d, (x1, y1, x2, y2), fill=(*accent, 55), width=2)
    # crowd
    random.seed(seed)
    for _ in range(50):
        x = random.randrange(330, 1270)
        y = random.randrange(1580, 1680)
        dot(d, (x, y), random.randrange(3, 6), fill=(*accent, random.randrange(35, 90)))


def yacht(d, cx, cy, accent, seed):
    # waves
    for i in range(4):
        y = 1480 + i * 45
        pts = []
        for x in range(300, 1300, 20):
            pts.append((x, y + 12 * math.sin((x + i * 40) / 45)))
        line(d, pts, fill=SOFT if i else GOLD, width=2)
    # hull
    poly(d, [(480, 1320), (1120, 1320), (1020, 1440), (580, 1440)], outline=GOLD, width=4, fill=afill(accent, 45))
    # cabin
    rect(d, (650, 1200, 930, 1320), outline=GOLD, width=3, fill=afill(accent, 35))
    for x in (680, 740, 800, 860):
        rect(d, (x, 1230, x + 40, 1280), outline=SOFT, width=1, fill=afill(accent, 60))
    # mast
    line(d, (800, 1200, 800, 980), fill=GOLD, width=3)
    line(d, (800, 1000, 980, 1120), fill=SOFT, width=2)
    # sword
    line(d, (1080, 900, 1180, 1200), fill=GOLD, width=4)
    line(d, (1050, 940, 1110, 900), fill=GOLD, width=4)
    line(d, (1150, 1160, 1210, 1200), fill=GOLD, width=3)


def lobby(d, cx, cy, accent, seed):
    # columns
    for x in (380, 520, 1080, 1220):
        rect(d, (x, 980, x + 55, 1640), outline=GOLD, width=3, fill=afill(accent, 28))
        line(d, (x + 12, 1000, x + 12, 1620), fill=SOFT, width=1)
    # golden wall
    rect(d, (620, 980, 980, 1500), outline=GOLD, width=4, fill=afill(accent, 35))
    for x in (660, 720, 780, 840, 900, 960):
        line(d, (x, 1000, x, 1480), fill=(*accent, 55), width=1)
    # long queue
    random.seed(seed)
    for i in range(12):
        x = 330 + i * 75
        y = 1450 + (i % 3) * 35
        dot(d, (x, y), 12, fill=aline(accent, 160))
        line(d, (x, y + 12, x, y + 80), fill=SOFT, width=2)
    # floor
    line(d, (300, 1640, 1300, 1640), fill=GOLD, width=4)
    line(d, (340, 1680, 1260, 1680), fill=SOFT, width=2)
