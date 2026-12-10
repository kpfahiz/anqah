"""Textures for the TapIn Blender scroll story (PIL). Run: python make_textures.py OUT_DIR

Writes terminal screens (idle at every clock time the story shows, one per punch, the 'sync' portal screen),
staff ID cards, the phone screen, the NFC mask and the monthly report sheets for the laptop.
Report columns follow a real TapIn monthly export; the people in it are made-up staff IDs.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import story  # noqa: E402

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
F = 'C:/Windows/Fonts/'
NAVY, INK, AMBER, WHITE, MUTED, GREEN, RED = (17, 24, 39), (10, 14, 24), (245, 158, 11), (255, 255, 255), (148, 163, 184), (34, 197, 94), (239, 68, 68)
DATE = 'Thu, 10 Dec 2026'


def font(size, w='r'):
    return ImageFont.truetype(F + {'r': 'segoeui.ttf', 'b': 'segoeuib.ttf', 's': 'seguisb.ttf', 'l': 'segoeuil.ttf'}[w], size)


def logo(d, x, y, s, tile=True):
    """TapIn mark: rounded navy tile, white T, amber waves (from tapin_icon_rounded.svg, 100-unit box)."""
    k = s / 100
    if tile:
        d.rounded_rectangle([x, y, x + s, y + s], radius=22 * k, fill=NAVY)
    d.rounded_rectangle([x + 20 * k, y + 28 * k, x + 62 * k, y + 39 * k], radius=5.5 * k, fill=WHITE)
    d.rounded_rectangle([x + 35.5 * k, y + 28 * k, x + 46.5 * k, y + 76 * k], radius=5.5 * k, fill=WHITE)
    w = max(2, int(6 * k))
    d.arc([x + 58 * k, y + 25 * k, x + 76 * k, y + 42 * k], -70, 70, fill=AMBER, width=w)
    d.arc([x + 62 * k, y + 17 * k, x + 90 * k, y + 50 * k], -70, 70, fill=AMBER, width=w)


def waves(d, cx, cy, r, col, width, n=3):
    for i in range(n):
        rr = r * (0.45 + i * 0.32)
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], -55, 55, fill=col, width=width)


def centered(d, y, text, f, fill, W):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def base(W=1200, H=800, bar=True):
    im = Image.new('RGB', (W, H), INK)
    glow = Image.new('RGB', (W, H), INK)
    ImageDraw.Draw(glow).ellipse([-200, -300, W + 200, H + 100], fill=(22, 30, 48))
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120)), 1)
    d = ImageDraw.Draw(im)
    if bar:
        logo(d, 48, 36, 64)
        d.text((128, 40), 'TapIn', font=font(44, 'b'), fill=WHITE)
        d.text((W - 48 - d.textlength(DATE, font=font(30)), 52), DATE, font=font(30), fill=MUTED)
        d.line([48, 128, W - 48, 128], fill=(40, 50, 70), width=2)
    return im, d


def idle(t):
    im, d = base()
    W = im.width
    centered(d, 150, t, font(230, 'l'), WHITE, W)
    cx, cy = W / 2 - 250, 600
    waves(d, cx + 10, cy, 100, AMBER, 12)
    d.rounded_rectangle([cx - 110, cy - 60, cx - 10, cy + 60], radius=14, outline=WHITE, width=8)
    d.text((cx + 170, cy - 58), 'Tap your card', font=font(52, 's'), fill=WHITE)
    d.text((cx + 170, cy + 6), 'or phone to punch in', font=font(40), fill=MUTED)
    im.save(OUT / f'screen_idle_{t.replace(":", "")}.png')


def icon(d, cx, cy, method, col):
    if method == 'face':
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            x0, y0 = cx + sx * 75, cy + sy * 75
            d.line([x0, y0, x0 - sx * 40, y0], fill=WHITE, width=10)
            d.line([x0, y0, x0, y0 - sy * 40], fill=WHITE, width=10)
        d.ellipse([cx - 38, cy - 52, cx + 38, cy + 24], outline=WHITE, width=8)
        d.arc([cx - 60, cy + 20, cx + 60, cy + 110], 200, 340, fill=WHITE, width=8)
    elif method == 'finger':
        for i, r in enumerate((16, 34, 52, 70)):
            d.arc([cx - r, cy - r * 1.25, cx + r, cy + r * 1.25], 200 - i * 4, 340 + i * 4, fill=WHITE, width=8)
            d.arc([cx - r, cy - r * 1.25, cx + r, cy + r * 1.25], 20, 60 - i * 6, fill=WHITE, width=8)
    else:
        d.line([cx - 62, cy + 4, cx - 18, cy + 50, cx + 70, cy - 52], fill=col, width=22, joint='curve')


METHOD = {'card': 'ID card', 'phone': 'Phone tap', 'finger': 'Fingerprint', 'face': 'Face'}
IN_TIME = {}


def punch(p):
    f, method, sid, dept, kind = p
    m = story.clock(f)
    t = story.hhmm(m)
    if kind == 'IN':
        IN_TIME[sid] = m
        late = m - story.SCHEDULE_START
        title = {'face': 'Face verified', 'finger': 'Fingerprint verified'}.get(method, 'Good morning')
        chip, col = (f'Late · {int(late)} min', AMBER) if late > 0 else ('On time', GREEN)
    else:
        w = m - IN_TIME[sid]
        title, chip, col = 'See you tomorrow', f'Worked {int(w // 60)} h {int(w % 60):02d} m', GREEN
    im, d = base()
    cx, cy = 230, 420
    d.ellipse([cx - 140, cy - 140, cx + 140, cy + 140], outline=col, width=14)
    icon(d, cx, cy, method, col)
    x = 440
    d.text((x, 175), title, font=font(54, 's'), fill=WHITE)
    d.text((x, 245), f'Staff {sid} · {dept}', font=font(36), fill=MUTED)
    d.text((x, 300), kind, font=font(60, 'b'), fill=AMBER if kind == 'OUT' else col)
    d.text((x, 345), t, font=font(170, 'l'), fill=WHITE)
    cw = d.textlength(chip, font=font(36, 's')) + 56
    d.rounded_rectangle([x, 560, x + cw, 624], radius=32, fill=tuple(int(c * 0.25) for c in col), outline=col, width=3)
    d.text((x + 28, 566), chip, font=font(36, 's'), fill=col)
    d.text((x, 655), f'{METHOD[method]} · Main entrance', font=font(34), fill=MUTED)
    im.save(OUT / f'screen_{story.punch_name(p)}.png')


def sync():
    """Portal screen: the camera dives into this one and comes out of an identical plane in the data room."""
    im, d = base(bar=False)
    W, H = im.size
    logo(d, W / 2 - 150, H / 2 - 190, 300, tile=False)
    centered(d, H / 2 + 150, 'Syncing punches', font(44, 's'), MUTED, W)
    im.save(OUT / 'screen_sync.png')


def card(sid, dept):
    W, H = 1012, 638  # CR80 ratio
    im = Image.new('RGB', (W, H), (246, 247, 249))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=NAVY)
    d.polygon([(W - 320, 0), (W, 0), (W, 150), (W - 380, 150)], fill=(30, 41, 59))
    logo(d, 40, 30, 90)
    d.text((150, 36), 'TapIn', font=font(58, 'b'), fill=WHITE)
    d.text((W - 300, 52), 'STAFF ID', font=font(40, 's'), fill=AMBER)
    d.rounded_rectangle([48, 200, 288, 500], radius=18, fill=(214, 220, 229))
    d.ellipse([118, 250, 218, 350], fill=(148, 163, 184))
    d.pieslice([78, 360, 258, 540], 180, 360, fill=(148, 163, 184))
    d.text((330, 210), f'Staff {sid}', font=font(64, 'b'), fill=NAVY)
    d.text((330, 290), f'{dept} department', font=font(42), fill=(71, 85, 105))
    d.text((330, 370), f'ID  {sid}', font=font(40, 's'), fill=(71, 85, 105))
    waves(d, W - 150, 440, 80, AMBER, 12)
    d.rectangle([0, H - 40, W, H], fill=AMBER)
    im.save(OUT / f'card_{sid}.png')


def phone():
    W, H = 720, 1520
    im = Image.new('RGB', (W, H), INK)
    d = ImageDraw.Draw(im)
    logo(d, W / 2 - 90, 300, 180)
    centered(d, 520, 'TapIn', font(80, 'b'), WHITE, W)
    centered(d, 620, 'My staff pass', font(38), MUTED, W)
    cx, cy = W / 2, 980
    for i, a in enumerate((60, 110, 160)):
        d.ellipse([cx - a, cy - a, cx + a, cy + a], outline=tuple(int(c * (1 - i * 0.28)) for c in AMBER), width=10)
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=AMBER)
    centered(d, 1200, 'Hold near the reader', font(46, 's'), WHITE, W)
    im.save(OUT / 'phone.png')


def nfc_zone():
    """Printed tap target under the glass: emission mask (white on black)."""
    S = 800
    im = Image.new('RGB', (S, S), (0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([200, 260, 420, 540], radius=26, outline=(255, 255, 255), width=22)
    waves(d, 450, 400, 330, (255, 255, 255), 26)
    im.save(OUT / 'nfc.png')


# made-up staff for the report; columns as in TapIn's monthly export
ROWS = [
    ('0142', 'Staff 0142', 'Sales', 22, 1, 0, 14, 184.5, 0), ('0156', 'Staff 0156', 'Sales', 21, 0, 1, 0, 176.0, 0),
    ('0174', 'Staff 0174', 'Warehouse', 22, 4, 0, 52, 181.2, 1), ('0217', 'Staff 0217', 'Accounts', 22, 0, 0, 0, 186.9, 0),
    ('0233', 'Staff 0233', 'Accounts', 20, 2, 2, 23, 162.4, 0), ('0261', 'Staff 0261', 'Accounts', 22, 1, 0, 6, 183.0, 0),
    ('0309', 'Staff 0309', 'Operations', 22, 0, 0, 0, 190.3, 0), ('0388', 'Staff 0388', 'Operations', 21, 3, 1, 41, 174.8, 1),
    ('0401', 'Staff 0401', 'Warehouse', 22, 5, 0, 77, 179.6, 0), ('0420', 'Staff 0420', 'Operations', 22, 0, 0, 0, 188.1, 0),
]
SCHED = 22


def report(k):
    W, H = 1600, 1000
    im = Image.new('RGB', (W, H), (246, 247, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 96], fill=NAVY)
    logo(d, 32, 18, 60)
    d.text((108, 22), 'TapIn', font=font(40, 'b'), fill=WHITE)
    d.text((260, 32), 'Monthly report  ·  December 2026  ·  All departments', font=font(30), fill=MUTED)
    for i, (lbl, col) in enumerate((('Excel', (22, 163, 74)), ('PDF', RED))):
        x = W - 32 - (i + 1) * 150 - i * 12
        d.rounded_rectangle([x, 24, x + 150, 72], radius=10, fill=col)
        centered_x = x + (150 - d.textlength(lbl, font=font(28, 's'))) / 2
        d.text((centered_x, 30), lbl, font=font(28, 's'), fill=WHITE)
    rows = ROWS[:k]
    present = sum(r[3] for r in rows)
    late = sum(r[4] for r in rows)
    absent = sum(r[5] for r in rows)
    pct = round(100 * present / (SCHED * len(rows))) if rows else 0
    worked = sum(r[7] for r in rows)
    cards = [('Present days', str(present), GREEN), ('Late', str(late), AMBER), ('Absent', str(absent), (100, 116, 139)),
             ('Attendance', f'{pct}%', NAVY), ('Worked', f'{worked:,.0f} h', NAVY)]
    cw = (W - 64 - 4 * 20) / 5
    for i, (lbl, v, col) in enumerate(cards):
        x = 32 + i * (cw + 20)
        d.rounded_rectangle([x, 124, x + cw, 254], radius=16, fill=WHITE, outline=(226, 232, 240), width=2)
        d.rectangle([x, 140, x + 6, 238], fill=col)
        d.text((x + 28, 138), lbl, font=font(28), fill=(100, 116, 139))
        d.text((x + 28, 172), v, font=font(56, 'b'), fill=col if col != NAVY else (15, 23, 42))
    cols = [('ID', 32), ('Name', 120), ('Department', 330), ('Present', 560), ('Late', 690), ('Absent', 790),
            ('Attendance %', 920), ('Late (min)', 1150), ('Worked (h)', 1300), ('No OUT', 1455)]
    y0 = 290
    d.rectangle([32, y0, W - 32, y0 + 56], fill=(226, 232, 240))
    for name, x in cols:
        d.text((x + 8, y0 + 12), name, font=font(26, 's'), fill=(51, 65, 85))
    for j, r in enumerate(rows):
        y = y0 + 56 + j * 62
        if j % 2:
            d.rectangle([32, y, W - 32, y + 62], fill=(241, 245, 249))
        p = round(100 * r[3] / SCHED)
        vals = [r[0], r[1], r[2], str(r[3]), str(r[4]), str(r[5]), f'{p}%', str(r[6]), f'{r[7]:.1f}', str(r[8])]
        for (name, x), v in zip(cols, vals):
            col = (15, 23, 42)
            if name == 'Late' and r[4]:
                col = (180, 100, 0)
            if name == 'No OUT' and r[8]:
                col = RED
            d.text((x + 8, y + 14), v, font=font(28, 'b' if name == 'Name' else 'r'), fill=col)
        # attendance bar
        bx = 920 + 100
        d.rounded_rectangle([bx, y + 26, bx + 80, y + 38], radius=6, fill=(226, 232, 240))
        d.rounded_rectangle([bx, y + 26, bx + 80 * p / 100, y + 38], radius=6, fill=GREEN if p >= 95 else AMBER)
    im.save(OUT / f'report_{k:02d}.png')


times = sorted({story.hhmm(story.clock(f)) for f in range(1, story.FRAMES + 1)})
for t in times:
    idle(t)
for p in story.PUNCHES:
    punch(p)
for p in story.PUNCHES:
    if p[1] == 'card':
        card(p[2], p[3])
sync()
phone()
nfc_zone()
for k in range(story.REPORT_ROWS + 1):
    report(k)
print('ok', len(times), 'idle screens')
