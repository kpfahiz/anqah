"""Shared timeline for the TapIn scroll story: used by make_textures.py (system Python) and scene.py (Blender).

240 frames, one continuous camera move:
  1-24    the TapIn mark floating outside the building at dawn; the camera flies through its signal arcs
  25-55   up to the glass entrance; the doors slide open
  56-112  the lobby time-lapse: the morning rush taps in (card, phone, fingerprint, face), late ones in amber
  113-124 the camera dives into the terminal screen
  125-160 inside the data: every punch streams in as light and the month's attendance bars rise
  161-196 back out of the screen at sunset: people tap out, worked hours add up
  197-222 to the laptop on the reception desk: the monthly report builds itself
  223-240 the camera pulls back out of the building at night, through the arcs again
"""

FRAMES = 240

# minutes after midnight -> 'HH:MM'
def hhmm(m):
    m = int(round(m))
    return f'{m // 60:02d}:{m % 60:02d}'


MORNING = (56, 112, 7 * 60 + 40, 9 * 60 + 20)    # frames 56..112 run the clock 07:40 -> 09:20
EVENING = (161, 196, 17 * 60 + 20, 18 * 60 + 10)
SCHEDULE_START = 9 * 60                          # anyone in after 09:00 is late


def clock(f):
    """Clock shown on the terminal at frame f (None when off the time-lapse)."""
    for a, b, ma, mb in (MORNING, EVENING):
        if a <= f <= b:
            return ma + (f - a) / (b - a) * (mb - ma)
    if f < MORNING[0]:
        return MORNING[2] - (MORNING[0] - f) * 0.4
    if f < EVENING[0]:
        return MORNING[3]
    return EVENING[3] + (f - EVENING[1]) * 0.5


# (tap frame, method, staff id, department, IN or OUT)
PUNCHES = [
    (60, 'card', '0142', 'Sales', 'IN'),
    (67, 'phone', '0217', 'Accounts', 'IN'),
    (74, 'finger', '0388', 'Operations', 'IN'),
    (81, 'card', '0156', 'Sales', 'IN'),
    (88, 'face', '0309', 'Operations', 'IN'),
    (95, 'phone', '0261', 'Accounts', 'IN'),
    (102, 'card', '0174', 'Warehouse', 'IN'),
    (108, 'finger', '0401', 'Warehouse', 'IN'),
    (171, 'card', '0142', 'Sales', 'OUT'),
    (180, 'phone', '0217', 'Accounts', 'OUT'),
    (189, 'finger', '0388', 'Operations', 'OUT'),
]
SHOW = 5          # frames a punch result stays on screen
PORTAL = ((116, 124), (161, 165))   # frames the terminal shows the 'sync' screen around the dive in and out


def punch_name(p):
    return f'punch_{p[0]:03d}'


def screen_for(f):
    """Texture name for the terminal screen at frame f."""
    for a, b in PORTAL:
        if a <= f <= b:
            return 'sync'
    for p in PUNCHES:
        if p[0] <= f < p[0] + SHOW:
            return punch_name(p)
    return 'idle_' + hhmm(clock(f)).replace(':', '')


REPORT = (200, 218)     # rows of the monthly report appear over these frames
REPORT_ROWS = 10


def report_for(f):
    k = 0 if f < REPORT[0] else min(REPORT_ROWS, 1 + (f - REPORT[0]) * REPORT_ROWS // (REPORT[1] - REPORT[0]))
    return f'report_{k:02d}'
