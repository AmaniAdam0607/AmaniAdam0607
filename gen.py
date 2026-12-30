#!/usr/bin/env python3
"""Draws profile.svg for the GitHub profile README, in amaniadam.org's "Journal" look:
the name, Isaiah 41:14, four numbers and every day of the last year.

Runs nightly in GitHub Actions with the workflow's own GITHUB_TOKEN. The numbers come
from the public contribution calendar, which counts private work because "Include
private contributions on my profile" is on; no private repository is read or named.
"""
import base64, datetime, json, os, urllib.request

LOGIN = os.environ.get("LOGIN", "AmaniAdam0607")
NAME = "Amani Fransis Adam"
VERSE = ["“Jacob, although you feel like a grub worm, have no fear!",
         "O men of Israel, I am here to help you! I am your",
         "Kinsman‑Redeemer, the Holy One of Israel!”"]
HERE = os.path.dirname(os.path.abspath(__file__))

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
  restrictedContributionsCount
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
                                 headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"],
                                          "User-Agent": "profile-card"})
    return json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]


def font(name):
    with open(os.path.join(HERE, "fonts", name), "rb") as f:
        return base64.b64encode(f.read()).decode()


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    c = fetch()
    cal = c["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    active = sum(1 for _, n in days if n)
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    total, private = cal["totalContributions"], c["restrictedContributionsCount"]

    W, H, BG, INK, INK2, DIM, ACC = 900, 580, "#111010", "#ece6dc", "#b8afa2", "#8c857a", "#d9a066"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         "<style>",
         f'@font-face{{font-family:IS;src:url(data:font/ttf;base64,{font("InstrumentSerif-Regular.ttf")}) format("truetype")}}',
         f'@font-face{{font-family:IS;font-style:italic;src:url(data:font/ttf;base64,{font("InstrumentSerif-Italic.ttf")}) format("truetype")}}',
         f".s{{font-family:IS,Georgia,serif}} .k{{font:500 10.5px system-ui,-apple-system,'Segoe UI',sans-serif;letter-spacing:.2em;fill:{DIM}}}",
         "</style>",
         f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>',
         f'<g class="a"><text x="{W/2}" y="70" text-anchor="middle" font-size="22" fill="{ACC}" class="s">❦</text>',
         f'<text x="{W/2}" y="136" text-anchor="middle" font-size="62" fill="{INK}" class="s">{NAME}</text></g>',
         f'<g class="a" style="animation-delay:.15s" font-style="italic" font-size="23" fill="{INK2}" text-anchor="middle">']
    for i, line in enumerate(VERSE):
        s.append(f'<text x="{W/2}" y="{196 + i * 30}" class="s">{esc(line)}</text>')
    s.append(f'</g><text x="{W/2}" y="{196 + 3 * 30 + 4}" text-anchor="middle" class="k a" style="animation-delay:.2s">'
             f'<tspan fill="{ACC}">ISAIAH 41:14</tspan>  ·  TPT</text>')

    stats = [(total, "CONTRIBUTIONS"), (private, "PRIVATE"), (active, "ACTIVE DAYS"), (best, "BEST STREAK")]
    col = 150
    x0 = W / 2 - col * 1.5
    s.append('<g class="a" style="animation-delay:.3s">')
    for i, (n, k) in enumerate(stats):
        x = x0 + i * col
        s.append(f'<text x="{x}" y="380" text-anchor="middle" font-size="44" fill="{INK}" class="s">{n}</text>'
                 f'<text x="{x}" y="402" text-anchor="middle" class="k">{k}</text>')
    s.append("</g>")

    cell, gap = 11, 3
    gw = len(weeks) * (cell + gap) - gap
    gx, gy = (W - gw) / 2, 432
    top = max([n for _, n in days] + [1])
    s.append('<g class="a" style="animation-delay:.4s">')
    for x, w in enumerate(weeks):
        off = 7 - len(w) if x == 0 else 0
        for y, (d, n) in enumerate(w):
            if n == 0:
                fill, op = "#211e1b", 1
            else:
                fill, op = ACC, round(0.3 + 0.7 * min(1, n / max(4, top * 0.6)), 2)
            s.append(f'<rect x="{gx + x * (cell + gap)}" y="{gy + (y + off) * (cell + gap)}" width="{cell}" height="{cell}" '
                     f'rx="2" fill="{fill}" fill-opacity="{op}"><title>{d}: {n}</title></rect>')
    s.append("</g>")
    when = f"{datetime.date.today():%d %b %Y}".upper()
    s.append(f'<text x="{W/2}" y="{H - 14}" text-anchor="middle" class="k" style="font-size:9px;letter-spacing:.16em">'
             f'LAST 12 MONTHS · UPDATED {when}</text>')
    s.append("</svg>")
    with open(os.path.join(HERE, "profile.svg"), "w") as f:
        f.write("\n".join(s))


if __name__ == "__main__":
    main()
