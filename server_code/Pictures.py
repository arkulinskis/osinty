"""Verify the picture: drills on pictures this file draws itself, so the right answer can be proven. No photos of real
people, homes or places; the towns, signs and weather logs are invented.

A picture is a pure function of its seed: "<kind>-<text>". The browser gets the drawing and the question; the answer is
worked out again here when it comes back. Three kinds:
    shadow   a two-metre post on a square with one-metre tiles. The sun's height and direction come from the usual formula
             (declination, latitude, hour angle), in local solar time, so length and direction fit one hour only.
    signs    which invented region? The reference card lists four traits; the picture shows three that fit one region.
    weather  which day? A five-day station log; wind, ground and light in the picture fit one line of it.
"""
import datetime as dt
import math
import random
import re

import anvil.server

from . import common as C
from . import Agents
from . import Cases

KINDS = ("shadow", "signs", "weather")
SEED = re.compile(r"^(shadow|signs|weather)-[a-z0-9-]{1,24}$")
DAILY_XP = 10
W, H = 720, 460
POST = 2.0
COMPASS = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]
TOWNS = ["Port Alder", "Kelsey Bay", "Larkport", "Oakfield", "Brightmoor", "Senna Lake"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


# ------------------------------------------------------------------------------------------- the sun
def sun(lat, day, hour):
    """(height in degrees, direction in degrees clockwise from north) at a local solar time. Cooper's declination formula."""
    dec = math.radians(23.45 * math.sin(math.radians(360.0 * (284 + day) / 365.0)))
    la, ha = math.radians(lat), math.radians(15.0 * (hour - 12))
    up = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha))
    az = math.atan2(-math.cos(dec) * math.sin(ha), math.sin(dec) * math.cos(la) - math.cos(dec) * math.sin(la) * math.cos(ha))
    return math.degrees(up), math.degrees(az) % 360


def shadow_tip(up, az, height=POST):
    """Where the shadow of a post ends: metres east and north of its foot."""
    n = height / math.tan(math.radians(up))
    back = math.radians(az + 180)
    return n * math.sin(back), n * math.cos(back)


def _side(deg):
    return COMPASS[int((deg % 360) / 45.0 + 0.5) % 8]


# ------------------------------------------------------------------------------------------- the camera (looks north)
class View:
    """x = metres east, y = metres north of the post, z = metres up. The camera stands south of the square, above eye level."""

    def __init__(self, back=9.5, high=4.6, focal=620.0, look=0.37, mid=258):
        self.back, self.high, self.focal, self.mid, self.cos, self.sin = back, high, focal, mid, math.cos(look), math.sin(look)

    def at(self, x, y, z=0.0):
        d, u = y + self.back, z - self.high
        depth = max(0.35, d * self.cos - u * self.sin)
        up = d * self.sin + u * self.cos
        return W / 2 + self.focal * x / depth, self.mid - self.focal * up / depth

    def poly(self, pts, style):
        return '<polygon points="%s" %s/>' % (" ".join("%.1f,%.1f" % self.at(*p) for p in pts), style)

    def line(self, a, b, style):
        (x1, y1), (x2, y2) = self.at(*a), self.at(*b)
        return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" %s/>' % (x1, y1, x2, y2, style)


def _box(v, x, y, w, d, h, front, side, windows):
    """A house: its south wall, the wall that faces the square, and a row of windows."""
    out = []
    near = x + w if x < 0 else x
    out.append(v.poly([(near, y, 0), (near, y + d, 0), (near, y + d, h), (near, y, h)], 'fill="%s"' % side))
    out.append(v.poly([(x, y, 0), (x + w, y, 0), (x + w, y, h), (x, y, h)], 'fill="%s"' % front))
    for r in range(windows):
        z = 0.9 + r * 1.9
        for i in range(int(w / 1.3)):
            a = x + 0.45 + i * 1.3
            if a + 0.6 < x + w and z + 1.1 < h:
                out.append(v.poly([(a, y, z), (a + 0.6, y, z), (a + 0.6, y, z + 1.1), (a, y, z + 1.1)], 'fill="#2b3440" stroke="#e9dcc0" stroke-width="1"'))
    return "".join(out)


def _frame(inside, sky, label):
    return ('<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="%s">'
            '<defs><linearGradient id="osnsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
            '<rect width="%d" height="%d" fill="url(#osnsky)"/>%s</svg>') % (W, H, label, sky[0], sky[1], W, H, inside)


def _houses(v, rng, base=7.5):
    tones = [("#b98a62", "#94694a"), ("#a7a08c", "#827c6b"), ("#c2a878", "#9d855b"), ("#8f9aa0", "#6f797f"), ("#b5725c", "#8f5644")]
    rng.shuffle(tones)
    out, x = [], -13.0
    for i in range(5):
        w = 4.2 + rng.random() * 1.6
        out.append((abs(x + w / 2), _box(v, x, base + rng.random(), w, 3, 3.4 + rng.random() * 2.6, tones[i][0], tones[i][1], 2)))
        x += w + 0.25
    return "".join(s for _d, s in sorted(out, key=lambda t: -t[0]))


def _square(v, ground, grout, tiles=True):
    out = [v.poly([(-22, -5, 0), (22, -5, 0), (22, 7.6, 0), (-22, 7.6, 0)], 'fill="%s"' % ground)]
    if tiles:
        for i in range(-9, 10):
            out.append(v.line((i, -5, 0), (i, 7, 0), 'stroke="%s" stroke-width="1"' % grout))
        for j in range(-5, 8):
            out.append(v.line((-9, j, 0), (9, j, 0), 'stroke="%s" stroke-width="1"' % grout))
    return "".join(out)


def _post(v, top="#8f1d21"):
    x, y = v.at(0, 0, 0)
    _x, y2 = v.at(0, 0, POST)
    return ('<ellipse cx="%.1f" cy="%.1f" rx="13" ry="5" fill="#2b2521"/><rect x="%.1f" y="%.1f" width="10" height="%.1f" fill="#3a332d"/>'
            '<rect x="%.1f" y="%.1f" width="3" height="%.1f" fill="#6a5f54"/><circle cx="%.1f" cy="%.1f" r="8" fill="%s"/>'
            ) % (x, y, x - 5, y2, y - y2, x - 4, y2, y - y2, x, y2, top)


def _shadow(v, tip, style='fill="#1d1a17" fill-opacity="0.55"'):
    dx, dy = tip
    n = math.hypot(dx, dy) or 1
    px, py = -dy / n * 0.09, dx / n * 0.09
    return v.poly([(px, py, 0), (dx + px, dy + py, 0), (dx - px, dy - py, 0), (-px, -py, 0)], style)


def _rose(v):
    """North, painted on the ground: it points to the far side of the square."""
    x, y = v.at(-3.4, -2.2, 0)
    return '<g transform="translate(%.1f %.1f)"><path d="M0 -13 L7 7 L0 2 L-7 7 Z" fill="#8f1d21"/><text y="22" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="#1d1a17">N</text></g>' % (x, y)


# ------------------------------------------------------------------------------------------- the three kinds
def _make_shadow(rng):
    town = rng.choice(TOWNS)
    for _ in range(500):
        lat, day = rng.choice([38, 42, 45, 48, 51, 54]), rng.randrange(60, 300)
        hours = [h for h in range(7, 18) if sun(lat, day, h)[0] > 14 and abs(shadow_tip(*sun(lat, day, h))[0]) > 0.7]
        if len(hours) < 5:
            continue
        pick = sorted(rng.sample(hours, 4))
        tips = [shadow_tip(*sun(lat, day, h)) for h in pick]
        apart = all(math.dist(a, b) >= 1.0 for i, a in enumerate(tips) for b in tips[:i])
        if apart and all(abs(a[0]) < 6.4 and -4.4 < a[1] < 6 for a in tips):
            break
    right = rng.choice(pick)
    claimed = rng.choice([h for h in pick if h != right])
    date = dt.date(2025, 1, 1) + dt.timedelta(days=day - 1)
    when = "%d %s" % (date.day, MONTHS[date.month - 1])
    table = [{"hour": h, "length": round(math.hypot(*shadow_tip(*sun(lat, day, h))), 1), "to": _side(sun(lat, day, h)[1] + 180),
              "deg": int(round((sun(lat, day, h)[1] + 180) % 360)), "sun": _side(sun(lat, day, h)[1])} for h in hours]
    v = View()
    tip = shadow_tip(*sun(lat, day, right))

    def draw(extra=""):
        return _frame(_houses(v, random.Random(day * lat)) + _square(v, "#cdbd9c", "#b3a27f") + _rose(v) + _shadow(v, tip) + extra + _post(v),
                      ("#8fb0c4", "#e8dcc0"), "A drawn square with one-metre tiles, a two-metre post and its shadow. North is at the far side.")
    row = next(r for r in table if r["hour"] == right)
    bad = next(r for r in table if r["hour"] == claimed)
    proof = _shadow(v, shadow_tip(*sun(lat, day, claimed)), 'fill="none" stroke="#c0262d" stroke-width="2.5" stroke-dasharray="6 5"')
    return {"title": "What time is it?", "claim": "\"%s, market square, %s, %02d:00.\"" % (town, when, claimed),
            "ask": "The post is two metres tall and every tile is one metre. When was this picture made?",
            "clue": "Count the tiles the shadow covers and see which way it falls, then find the line that fits. North is at the far side of the square. Times are solar time: the sun stands highest at 12:00.",
            "table": {"head": ["Time", "Shadow length", "Shadow falls to the"], "rows": [["%02d:00" % r["hour"], "%.1f m" % r["length"], "%s (%d°)" % (r["to"], r["deg"])] for r in table]},
            "sun": [[r["hour"], r["length"], r["deg"]] for r in table], "options": ["%02d:00" % h for h in pick], "right": pick.index(right),
            "claimed": pick.index(claimed), "svg": draw, "proof": lambda: draw(proof),
            "why": "The shadow is %.1f m long and falls to the %s (%d°). On %s at latitude %d° north that happens at %02d:00. At %02d:00, the time in the caption, it would be %.1f m to the %s (%d°): the red outline."
                   % (row["length"], row["to"], row["deg"], when, lat, right, claimed, bad["length"], bad["to"], bad["deg"])}


TRAITS = {"plate": ("Number plates", ["yellow", "white", "blue"]), "line": ("Middle of the road", ["white dashes", "yellow double line"]),
          "pole": ("Street poles", ["striped", "plain wood"]), "sign": ("Warning signs", ["triangle", "diamond"])}
REGIONS = ["North Senna", "Alderland", "The Kelsey Coast", "Upper Brightmoor"]


def _make_signs(rng):
    names = list(TRAITS)
    for _ in range(2000):
        card = [{k: rng.choice(TRAITS[k][1]) for k in names} for _r in REGIONS]
        right, shown = rng.randrange(4), rng.sample(names, 3)
        fits = [i for i, r in enumerate(card) if all(r[k] == card[right][k] for k in shown)]
        near = [i for i in range(4) if i != right and sum(card[i][k] == card[right][k] for k in shown) == 2]
        if fits == [right] and near and not any(card[i] == card[j] for i in range(4) for j in range(i)):
            break
    claimed, look = rng.choice(near), card[right]
    odd = next(k for k in shown if card[claimed][k] != look[k])
    hidden = next(k for k in names if k not in shown)
    houses = rng.randrange(10 ** 6)

    def draw(mark=""):
        v = View(back=8.0, high=2.6, focal=560.0, look=0.16, mid=205)
        out = [_houses(v, random.Random(houses), 9.0), v.poly([(-22, -6, 0), (22, -6, 0), (22, 9, 0), (-22, 9, 0)], 'fill="#a99c80"'),
               v.poly([(-2.6, -6, 0), (2.6, -6, 0), (2.6, 9, 0), (-2.6, 9, 0)], 'fill="#4a4743"')]
        if "line" in shown:
            if look["line"] == "white dashes":
                out += [v.poly([(-0.09, y, 0), (0.09, y, 0), (0.09, y + 0.9, 0), (-0.09, y + 0.9, 0)], 'fill="#f2ead8"') for y in range(-5, 9, 2)]
            else:
                out += [v.poly([(x, -6, 0), (x + 0.08, -6, 0), (x + 0.08, 9, 0), (x, 9, 0)], 'fill="#e2b13c"') for x in (-0.16, 0.08)]
        else:
            out.append(v.poly([(-2.6, -6, 0), (2.6, -6, 0), (2.6, 9, 0), (-2.6, 9, 0)], 'fill="#d9d2c0"'))
            out.append(v.poly([(-1.1, -6, 0), (-0.8, -6, 0), (-0.8, 9, 0), (-1.1, 9, 0)], 'fill="#b5ac98"'))
        for y in (5.5, 1.0):
            (x, y0), (_x, y1) = v.at(-4.0, y, 0), v.at(-4.0, y, 3.4)
            w = 260.0 / (y + 8)
            if "pole" in shown:
                if look["pole"] == "striped":
                    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#f2ead8"/>' % (x - w / 12, y1, w / 6, y0 - y1))
                    out += ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#8f1d21"/>' % (x - w / 12, y1 + (y0 - y1) * i / 8, w / 6, (y0 - y1) / 16) for i in range(8)]
                else:
                    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#6d5138"/>' % (x - w / 12, y1, w / 6, y0 - y1))
        if "sign" in shown:
            (x, y0), (_x, y1) = v.at(3.7, 1.0, 0), v.at(3.7, 1.0, 2.5)
            shape = "0,-30 28,20 -28,20" if look["sign"] == "triangle" else "0,-30 30,0 0,30 -30,0"
            out.append('<rect x="%.1f" y="%.1f" width="6" height="%.1f" fill="#3a332d"/><g transform="translate(%.1f %.1f)"><polygon points="%s" fill="#e2b13c" stroke="#1d1a17" stroke-width="4" stroke-linejoin="round"/><path d="M0 -10 V6 M0 11 V14" stroke="#1d1a17" stroke-width="5" stroke-linecap="round"/></g>'
                       % (x - 3, y1, y0 - y1, x, y1, shape))
        x, y = v.at(1.35, -2.0, 0)
        colour = {"yellow": "#e2b13c", "white": "#f6f1e4", "blue": "#2d5a86"}[look["plate"]]
        plate = '<rect x="-24" y="-46" width="48" height="15" rx="2" fill="%s" stroke="#1d1a17"/>' % colour if "plate" in shown else '<rect x="-26" y="-48" width="52" height="19" rx="6" fill="#6b5a48"/>'
        out.append('<g transform="translate(%.1f %.1f)"><ellipse cx="0" cy="0" rx="92" ry="9" fill="#1d1a17" fill-opacity=".4"/><rect x="-80" y="-24" width="24" height="26" rx="5" fill="#16130f"/><rect x="56" y="-24" width="24" height="26" rx="5" fill="#16130f"/>'
                   '<path d="M-60 -88 Q-54 -122 -38 -122 H38 Q54 -122 60 -88 Z" fill="#31505a"/><path d="M-48 -90 Q-44 -114 -34 -114 H34 Q44 -114 48 -90 Z" fill="#b9cdd2"/><rect x="-86" y="-90" width="172" height="72" rx="13" fill="#3c6470"/>'
                   '<rect x="-78" y="-78" width="24" height="15" rx="4" fill="#c0262d"/><rect x="54" y="-78" width="24" height="15" rx="4" fill="#c0262d"/>%s</g>' % (x, y, plate))
        return _frame("".join(out) + mark, ("#a9bfcb", "#eadfc6"), "A drawn street with a parked car, seen along the road.")

    def proof():
        ring = {"plate": (0, 0), "line": (0, 0), "pole": (0, 0), "sign": (0, 0)}
        v = View(back=8.0, high=2.6, focal=560.0, look=0.16, mid=205)
        px, py = v.at(1.35, -2.0, 0)
        ring = {"plate": (px, py - 38, 40), "line": (*v.at(0, -3.4, 0), 42), "pole": (*v.at(-4.0, 1.0, 1.8), 46), "sign": (*v.at(3.7, 1.0, 2.5), 48)}[odd]
        return draw('<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="#c0262d" stroke-width="5"/>' % ring)
    return {"title": "Which region is this?", "claim": "\"My street in %s this morning.\"" % REGIONS[claimed],
            "ask": "Compare what you see with the reference card. Where was this picture made?",
            "clue": "One detail is never enough: several regions share it. Go through the card trait by trait. One of the four can't be seen here.",
            "table": {"head": ["Region"] + [TRAITS[k][0] for k in names], "rows": [[REGIONS[i]] + [card[i][k] for k in names] for i in range(4)]},
            "options": list(REGIONS), "right": right, "claimed": claimed, "svg": draw, "proof": proof,
            "why": "%s. Only %s has all three. In %s the %s would be %s: see the red circle. The %s can't be judged from this picture."
                   % ("; ".join("%s: %s" % (TRAITS[k][0], look[k]) for k in shown), REGIONS[right], REGIONS[claimed], TRAITS[odd][0].lower(), card[claimed][odd], TRAITS[hidden][0].lower())}


def _make_weather(rng):
    grounds, winds = ["dry", "wet", "snow"], ["west", "east", "calm"]
    says = {"dry": "none", "wet": "rain, 6 mm", "snow": "snow, 4 cm on the ground"}
    for _ in range(2000):
        log = [(rng.choice(grounds), rng.choice(winds), rng.choice(["sun", "cloud"])) for _d in range(5)]
        right = rng.randrange(5)
        near = [i for i in range(5) if i != right and sum(a == b for a, b in zip(log[i], log[right])) == 2]
        if len(set(log)) == 5 and near:
            break
    claimed, look, town, houses = rng.choice(near), log[right], rng.choice(TOWNS), rng.randrange(10 ** 6)
    first = rng.randrange(1, 24)
    month = rng.choice(["January", "February", "March", "November", "December"])
    days = ["%d %s" % (first + i, month) for i in range(5)]
    names = ["ground", "wind", "light"]
    odd = next(i for i in range(3) if log[claimed][i] != look[i])

    def draw(mark=""):
        v = View()
        ground, grout = {"dry": ("#cdbd9c", "#b3a27f"), "wet": ("#77756c", "#66645c"), "snow": ("#eef1f2", "#d9dfe2")}[look[0]]
        out = [_houses(v, random.Random(houses)), _square(v, ground, grout)]
        if look[0] == "wet":
            out += ['<ellipse cx="%.1f" cy="%.1f" rx="%d" ry="%d" fill="#a9c0cc" fill-opacity=".75"/>' % (*v.at(x, y, 0), r, r // 4) for x, y, r in ((-3.2, 0.5, 62), (2.6, -1.6, 88), (4.4, 2.8, 46), (-1.4, 3.6, 40))]
        if look[2] == "sun":
            out.append(_shadow(v, (-3.6, 6.2)))
        out.append(_rose(v))
        (x, y0), (_x, y1) = v.at(0, 0, 0), v.at(0, 0, 3.6)
        out.append('<ellipse cx="%.1f" cy="%.1f" rx="12" ry="5" fill="#2b2521"/><rect x="%.1f" y="%.1f" width="7" height="%.1f" fill="#4b443c"/>' % (x, y0, x - 3.5, y1, y0 - y1))
        side = {"west": 1, "east": -1, "calm": 0}[look[1]]  # a west wind comes from the west: the flag points east, right in a view to the north
        flag = 'M0 4 L%d 14 Q%d 26 %d 38 L0 46 Z' % (78 * side, 60 * side, 84 * side) if side else 'M0 4 Q14 30 6 66 L-1 70 Z'
        out.append('<path transform="translate(%.1f %.1f)" d="%s" fill="#8f1d21"/>' % (x + (3 if side >= 0 else -3), y1, flag))
        if look[0] == "snow":
            out += ['<ellipse cx="%.1f" cy="%.1f" rx="70" ry="12" fill="#ffffff"/>' % v.at(px, 6.6, 0) for px in (-7, -3.6, 3.4, 7)]
        sky = ("#6fa0c0", "#e6e0c8") if look[2] == "sun" else ("#9aa2a6", "#cfcdc4")
        return _frame("".join(out) + mark, sky, "A drawn square with a flag on a pole. North is at the far side.")

    def proof():
        v = View()
        spot = [(*v.at(2.6, -1.6, 0), 60), (*v.at(0, 0, 3.0), 74), (*v.at(-1.6, 2.7, 0), 62)][odd]
        return draw('<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="#c0262d" stroke-width="5"/>' % spot)
    seen = [{"dry": "The ground is dry", "wet": "The ground is wet", "snow": "Snow lies on the ground"}[look[0]],
            {"west": "the flag points east, so the wind comes from the west", "east": "the flag points west, so the wind comes from the east", "calm": "the flag hangs down"}[look[1]],
            {"sun": "the pole throws a shadow", "cloud": "nothing throws a shadow"}[look[2]]]
    return {"title": "Which day was it?", "claim": "\"%s, the square at 10:00 on %s.\"" % (town, days[claimed]),
            "ask": "The weather station keeps a log. On which day was this picture made?",
            "clue": "Look at the ground, the flag and the light. Wind is named after where it comes from. North is at the far side of the square.",
            "table": {"head": ["Day, 10:00", "Rain or snow", "Wind", "Sky"], "rows": [[days[i], says[g], w if w == "calm" else "from the " + w, "clear" if s == "sun" else "overcast"] for i, (g, w, s) in enumerate(log)]},
            "options": days, "right": right, "claimed": claimed, "svg": draw, "proof": proof,
            "why": "%s, %s, and %s. Only %s fits all three. On %s, the day in the caption, the %s was different: see the red circle." % (*seen, days[right], days[claimed], names[odd])}


MAKERS = {"shadow": _make_shadow, "signs": _make_signs, "weather": _make_weather}


def picture(seed):
    return MAKERS[seed.split("-")[0]](random.Random("osinty-" + seed))


def _public(seed):
    p = picture(seed)
    out = {k: p[k] for k in ("title", "claim", "ask", "clue", "table", "options")}
    out.update(seed=seed, kind=seed.split("-")[0], svg=p["svg"](), sun=p.get("sun"))
    return out


def _today():
    return C.now().date().isoformat()


def daily_seeds(day):
    return ["%s-%s" % (k, day) for k in KINDS]


@anvil.server.callable
def pictures_today():
    """Today's three pictures (the same for everybody), and which of them this person has answered."""
    day = _today()
    me = C.me()
    w = Cases._work(me, "pics-" + day) if me is not None else None
    return C.ok(day=day, pictures=[_public(s) for s in daily_seeds(day)], done=dict((w["report"] if w else None) or {}).get("picks") or {}, xp=DAILY_XP)


@anvil.server.callable
def pictures_more(kind=None):
    """A fresh picture to practise on."""
    if C.rate_limited("pictures_more", 120, 3600):
        return C.fail("Rest your eyes for a bit, then ask for more.")
    kind = kind if kind in KINDS else random.choice(KINDS)
    return C.ok(picture=_public("%s-p%d" % (kind, random.randrange(10 ** 9))))


@anvil.server.callable
def pictures_answer(seed, choice):
    """The verdict with the proof drawn into the picture. The daily three: a signed-in person's first answer counts,
    and the third one earns the day's XP."""
    if not isinstance(seed, str) or not SEED.match(seed):
        return C.fail("That picture doesn't exist.")
    p = picture(seed)
    if not isinstance(choice, int) or isinstance(choice, bool) or not 0 <= choice < len(p["options"]):
        return C.fail("Pick an answer first.")
    out = C.ok(correct=choice == p["right"], right=p["right"], why=p["why"], svg=p["proof"](), trusted=choice == p["claimed"], xp_gained=0)
    me, day = C.me(), _today()
    if me is not None and seed in daily_seeds(day):
        w = Cases._work(me, "pics-" + day, create=True)
        if w is not None:
            rep = dict(w["report"] or {})
            picks = dict(rep.get("picks") or {})
            if seed not in picks:
                picks[seed] = {"choice": choice, "correct": out["correct"]}
                gained = DAILY_XP if len(picks) == len(KINDS) and not rep.get("xp") else 0
                before = Agents.snapshot(me)
                w.update(report={"picks": picks, "xp": rep.get("xp") or gained}, updated=C.now())
                Agents.award(me, gained)
                out.update(xp_gained=gained, **Agents.changes(me, before))
            out["done"] = picks
    return out
