"""Activity record: GitHub stats drawn as a drafting sheet, regenerated daily by CI.

Contribution calendar with hatching for intensity, a weekly plot on graph paper,
a table of figures and a language bar. Only numbers any token sees the same way
are used (the calendar includes private counts when the profile shows them).

Usage: GITHUB_TOKEN=... python scripts/stats.py
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.parse
import urllib.request

from lib import esc, svg, write

LOGIN = "pranavk-2003"
PAPER, INK, FAINT, MID = "#f6f1e4", "#1d2433", "#cfc7b2", "#6b6656"
W, H = 850, 300
BUILD_FILES = {"Makefile", "CMake", "Shell", "PowerShell", "Batchfile", "Dockerfile"}

QUERY = """query($l:String!){user(login:$l){
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
  repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){totalCount
    nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""


def api(url: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-activity-record",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def search_count(q: str) -> int:
    return api("https://api.github.com/search/issues?per_page=1&q=" + urllib.parse.quote(q, safe=":+"))["total_count"]


def fetch() -> dict:
    user = api("https://api.github.com/graphql", {"query": QUERY, "variables": {"l": LOGIN}})["data"]["user"]
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]]
    langs: dict[str, int] = {}
    for n in user["repositories"]["nodes"]:
        for e in n["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {
        "weeks": weeks,
        "total": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "repos": user["repositories"]["totalCount"],
        "langs": langs,
        "prs": search_count(f"author:{LOGIN} type:pr is:public"),
        "merged": search_count(f"author:{LOGIN} type:pr is:public is:merged"),
    }


def streaks(counts: list[int]) -> tuple[int, int]:
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    i = len(counts) - 1
    if counts and counts[i] == 0:  # today not counted yet
        i -= 1
    current = 0
    while i >= 0 and counts[i]:
        current, i = current + 1, i - 1
    return current, best


PATTERNS = (
    '<defs>'
    f'<pattern id="h1" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="{INK}" stroke-width=".7"/></pattern>'
    f'<pattern id="h2" width="2.4" height="2.4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V2.4" stroke="{INK}" stroke-width=".8"/></pattern>'
    f'<pattern id="h3" width="2.4" height="2.4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V2.4M0 0H2.4" stroke="{INK}" stroke-width=".8"/></pattern>'
    '</defs>'
)
FILL = ["none", "url(#h1)", "url(#h2)", "url(#h3)", INK]

CSS = (
    ".a{animation:ann .5s ease-out both}@keyframes ann{from{opacity:0}}"
    ".ln{stroke-dasharray:1;animation:ln 2.6s cubic-bezier(.45,0,.25,1) .8s both}@keyframes ln{from{stroke-dashoffset:1}}"
    "@media (prefers-reduced-motion:reduce){.a,.ln{animation:none!important}}"
)


def render(d: dict, today: dt.date) -> str:
    weeks = d["weeks"]
    counts = [c for w in weeks for _, c in w]
    nonzero = sorted(c for c in counts if c)
    q = [nonzero[int(len(nonzero) * f)] for f in (0.25, 0.5, 0.75)] if nonzero else [1, 2, 3]

    def level(c: int) -> int:
        return 0 if c == 0 else 1 + sum(c > t for t in q)

    b = [
        f'<rect width="{W}" height="{H}" rx="8" fill="{PAPER}"/>',
        f'<rect x="12.5" y="12.5" width="{W - 25}" height="{H - 25}" stroke="{INK}" stroke-width="1.4"/>',
        f'<rect x="20.5" y="20.5" width="{W - 41}" height="{H - 41}" stroke="{INK}" stroke-width=".6"/>',
        PATTERNS,
    ]
    x0, y0, pitch, cell = 50.0, 62.0, 10.6, 8.6
    right = x0 + len(weeks) * pitch

    # calendar: one column per week, hatching for intensity; columns fade in left to right
    b.append(f'<text x="32" y="42" class="mb" font-size="9" fill="{INK}" letter-spacing="1">CONTRIBUTION CALENDAR · 52 WEEKS TO {today.isoformat()}</text>')
    last_month = None
    for i, w in enumerate(weeks):
        x = x0 + i * pitch
        month = w[0][0][:7]
        if month != last_month and w[0][0][8:] <= "07":
            b.append(f'<text x="{x:.1f}" y="{y0 - 5}" class="m" font-size="7" fill="{MID}">{dt.date.fromisoformat(w[0][0]).strftime("%b").upper()}</text>')
            last_month = month
        cells = []
        for date, c in w:
            wd = (dt.date.fromisoformat(date).weekday() + 1) % 7  # Sunday first, as GitHub draws it
            lv = level(c)
            stroke = INK if lv else FAINT
            cells.append(f'<rect x="{x:.1f}" y="{y0 + wd * pitch:.1f}" width="{cell}" height="{cell}" fill="{FILL[lv]}" stroke="{stroke}" stroke-width=".6"/>')
        b.append(f'<g class="a" style="animation-delay:{0.2 + i * 0.012:.3f}s">{"".join(cells)}</g>')
    for wd, name in ((1, "M"), (3, "W"), (5, "F")):
        b.append(f'<text x="38" y="{y0 + wd * pitch + 7:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="middle">{name}</text>')
    lx = right - 5 * 12 - 30
    legend = [f'<text x="{lx - 6:.1f}" y="{y0 + 7 * pitch + 12:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="end">LESS</text>']
    for k in range(5):
        legend.append(f'<rect x="{lx + k * 12:.1f}" y="{y0 + 7 * pitch + 5:.1f}" width="{cell}" height="{cell}" fill="{FILL[k]}" stroke="{INK if k else FAINT}" stroke-width=".6"/>')
    legend.append(f'<text x="{lx + 5 * 12 + 2:.1f}" y="{y0 + 7 * pitch + 12:.1f}" class="m" font-size="7" fill="{MID}">MORE</text>')
    b.append("".join(legend))

    # weekly totals on graph paper, drawn in by the pen
    py0, ph = 170.0, 78.0
    totals = [sum(c for _, c in w) for w in weeks]
    top = max(10, -(-max(totals) // 10) * 10)
    grid = "".join(f"M{x0:.1f} {py0 + ph * k / 4:.1f}H{right - pitch + cell:.1f}" for k in range(5))
    grid += "".join(f"M{x0 + i * pitch + cell / 2:.1f} {py0:.1f}V{py0 + ph:.1f}" for i in range(0, len(weeks), 4))
    b.append(f'<text x="32" y="{py0 - 10}" class="mb" font-size="9" fill="{INK}" letter-spacing="1">WEEKLY CONTRIBUTIONS</text>')
    b.append(f'<path d="{grid}" stroke="{FAINT}" stroke-width=".6"/>')
    for k in (0, 2, 4):
        b.append(f'<text x="{x0 - 5:.1f}" y="{py0 + ph - ph * k / 4 + 2.5:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="end">{top * k // 4}</text>')
    pts = [(x0 + i * pitch + cell / 2, py0 + ph - ph * t / top) for i, t in enumerate(totals)]
    b.append(f'<path class="ln" pathLength="1" d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round" fill="none"/>')
    peak = max(range(len(totals)), key=totals.__getitem__)
    px, py = pts[peak]
    tx = px + 16 if px < right - 120 else px - 16
    anchor = "start" if px < right - 120 else "end"
    b.append(f'<g class="a" style="animation-delay:3.2s"><circle cx="{px:.1f}" cy="{py:.1f}" r="2.2" fill="{PAPER}" stroke="{INK}" stroke-width=".9"/>'
             f'<path d="M{px + (2 if anchor == "start" else -2):.1f} {py - 1:.1f}L{tx:.1f} {py - 9:.1f}" stroke="{INK}" stroke-width=".6"/>'
             f'<text x="{tx + (2 if anchor == "start" else -2):.1f}" y="{py - 7:.1f}" class="m" font-size="7" fill="{INK}" text-anchor="{anchor}">PEAK {totals[peak]} · WEEK OF {weeks[peak][0][0]}</text></g>')

    # figures
    current, best = streaks(counts)
    rows = [
        ("CONTRIBUTIONS · 52 WK", f"{d['total']:,}"),
        ("ACTIVE DAYS", f"{sum(1 for c in counts if c)}"),
        ("LONGEST STREAK", f"{best} d"),
        ("CURRENT STREAK", f"{current} d"),
        ("PUBLIC PULL REQUESTS", f"{d['prs']}"),
        ("MERGED", f"{d['merged']}"),
        ("PUBLIC REPOSITORIES", f"{d['repos']}"),
    ]
    fx, fy, fw, rh = 630.5, 30.5, 199.0, 18.0
    b.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{rh * len(rows)}" stroke="{INK}" stroke-width="1"/>')
    for k, (key, val) in enumerate(rows):
        y = fy + k * rh
        if k:
            b.append(f'<path d="M{fx} {y}H{fx + fw}" stroke="{INK}" stroke-width=".5"/>')
        b.append(f'<text x="{fx + 7}" y="{y + 12.5}" class="m" font-size="7" fill="{MID}" letter-spacing=".6">{key}</text>'
                 f'<text x="{fx + fw - 7}" y="{y + 13.5}" class="mb" font-size="10" fill="{INK}" text-anchor="end">{esc(val)}</text>')

    # languages, build files left out
    code = {k: v for k, v in d["langs"].items() if k not in BUILD_FILES}
    total = sum(code.values()) or 1
    top_langs = sorted(code.items(), key=lambda kv: -kv[1])[:4]
    other = total - sum(v for _, v in top_langs)
    parts = top_langs + ([("Other", other)] if other > 0 else [])
    ly = fy + rh * len(rows) + 22
    b.append(f'<text x="{fx}" y="{ly - 6}" class="mb" font-size="8" fill="{INK}" letter-spacing=".8">LANGUAGES (EXCL. BUILD FILES)</text>')
    x = fx
    for k, (_, v) in enumerate(parts):
        w = fw * v / total
        b.append(f'<rect x="{x:.1f}" y="{ly}" width="{w:.1f}" height="9" fill="{FILL[min(4, 4 - k)] if k < 4 else "none"}" stroke="{INK}" stroke-width=".6"/>')
        x += w
    for k, (name, v) in enumerate(parts):
        cx = fx + (k % 3) * 68
        cy = ly + 22 + (k // 3) * 12
        b.append(f'<rect x="{cx}" y="{cy - 6.5}" width="7" height="7" fill="{FILL[min(4, 4 - k)] if k < 4 else "none"}" stroke="{INK}" stroke-width=".6"/>'
                 f'<text x="{cx + 10}" y="{cy}" class="m" font-size="7.5" fill="{INK}">{esc(name)} {v * 100 / total:.0f}%</text>')

    # title strip
    sy = H - 20.5 - 26
    b.append(f'<path d="M20.5 {sy}H{W - 20.5}M{W - 20.5 - 150} {sy}V{H - 20.5}M{W - 20.5 - 290} {sy}V{H - 20.5}" stroke="{INK}" stroke-width=".8"/>')
    b.append(f'<text x="30" y="{sy + 17}" class="mb" font-size="11" fill="{INK}" letter-spacing="1.5">PRANAV KOLEKAR · ACTIVITY RECORD</text>'
             f'<text x="{W - 20.5 - 282}" y="{sy + 17}" class="m" font-size="8" fill="{MID}">SOURCE  GITHUB API · DAILY</text>'
             f'<text x="{W - 20.5 - 142}" y="{sy + 17}" class="m" font-size="8" fill="{MID}">UPDATED  {today.isoformat()}</text>')
    return svg(W, H, "".join(b), CSS, f"Activity record for {LOGIN}: {d['total']:,} contributions in the last 52 weeks, contribution calendar, weekly plot, pull requests and languages.")


if __name__ == "__main__":
    write("stats.svg", render(fetch(), dt.datetime.now(dt.timezone.utc).date()))
