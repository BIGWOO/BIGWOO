"""從 GitHub 公開的貢獻日曆與五個作品的語言統計產生首頁插圖。"""
import json
import random
import subprocess
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

PROJECTS = {
    "creator-ip-studio": "Creator IP Studio",
    "comfyui-minimax-h3-provider": "MiniMax H3 · ComfyUI",
    "skyrig-builder": "SkyRig Builder",
    "linkou-sim": "Linkou Sim",
    "codex-reviewer": "Codex Reviewer",
}


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.days = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            self.cells[a["id"]] = (date.fromisoformat(a["data-date"]), int(a["data-level"]))
        if tag == "tool-tip":
            self.tooltip = a.get("for")

    def handle_data(self, data):
        if self.tooltip in self.cells and "contribution" in data:
            day, level = self.cells[self.tooltip]
            n = data.strip().split()[0].replace(",", "")
            self.days[day] = (level, 0 if n == "No" else int(n))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tooltip = None


def contributions():
    parser = Calendar()
    with urlopen("https://github.com/users/BIGWOO/contributions", timeout=30) as response:
        parser.feed(response.read().decode())
    days = parser.days
    if not (364 <= len(days) <= 371 and len(days) == len(parser.cells)
            and max(days) - min(days) == timedelta(days=len(days) - 1)):
        raise ValueError("GitHub 貢獻日曆不完整，保留上次的圖")
    return days


def svg(height, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 1000 {height}" width="1000" height="{height}" '
            'font-family="Consolas, monospace" fill="#ecf8ff">',
            f'<title>{title}</title>']


def wordmark():
    letters = {
        "B": "11110 10001 10001 11110 10001 10001 11110",
        "I": "111 010 010 010 010 010 111",
        "G": "01111 10000 10000 10111 10001 10001 01111",
        "W": "10001 10001 10001 10001 10101 10101 01010",
        "O": "01110 10001 10001 10001 10001 10001 01110",
    }
    path = ""
    x = 0
    for letter in "BIGWOO":
        for y, row in enumerate(letters[letter].split()):
            for i, bit in enumerate(row):
                if bit == "1":
                    path += f"M{x+i*10} {y*10}h10v10h-10Z"
        x += (len(row) + 1) * 10
    return path


def city(days):
    total = sum(count for level, count in days.values())
    a = svg(405, f"BIGWOO · {min(days)} 至 {max(days)}，共 {total:,} 次貢獻")
    a.append(f"""<defs>
<linearGradient id="sky" x2="0" y2="1">
<stop stop-color="#0b1029"/><stop offset=".36" stop-color="#292664"/>
<stop offset=".59" stop-color="#bc547b"/><stop offset="1" stop-color="#111632"/>
</linearGradient>
<linearGradient id="sun" x2="0" y2="1">
<stop stop-color="#ffec9a"/><stop offset="1" stop-color="#ff7272"/>
</linearGradient>
<clipPath id="disc"><circle cx="769" cy="143" r="91"/></clipPath>
<path id="name" d="{wordmark()}"/>
<path id="star" d="M-1 -5h2v4h4v2h-4v4h-2v-4h-4v-2h4Z"/>
</defs>
<rect width="1000" height="405" fill="url(#sky)"/>""")
    rng = random.Random(101)
    for _ in range(86):
        x, y = rng.randrange(12, 996), rng.randrange(8, 178)
        if x < 460 and y < 155:
            continue
        a.append(f'<path fill="#a4b7ec" d="M{x} {y}h2v2h-2Z"/>')
    for x, y in [(465, 74), (611, 38), (924, 63), (543, 125), (882, 26)]:
        a.append(f'<use xlink:href="#star" x="{x}" y="{y}" fill="#fff8d9"/>')
    a.append("""<circle cx="769" cy="143" r="114" fill="#ff8a81" opacity=".08"/>
<circle cx="769" cy="143" r="102" fill="#ff8a81" opacity=".11"/>
<path clip-path="url(#disc)" fill="url(#sun)" d="M670 51h200v69H670Z M670 124h200v11H670Z M670 140h200v10H670Z M670 156h200v9H670Z M670 173h200v7H670Z M670 188h200v6H670Z"/>
<path fill="#fe9392" opacity=".66" d="M543 101h40v-5h38v5h17v4h-95Z M852 94h38v-5h35v5h28v4H852Z M486 149h36v-5h33v5h58v3H486Z"/>
<path fill="#543d85" d="M0 190l180 -24 92 30 178 -21 78 8 112 -41 94 31 81 -16 80 15 105 -49v167H0Z"/>
<path fill="#36316e" d="M0 157l85 34 108 -14 140 19 212 -42 110 40 177 -51 66 19 102 -8v147H0Z"/>""")
    for x in range(0, 1000, 13):
        y = rng.randrange(164, 216)
        a.append(f'<path fill="#212556" d="M{x} 270V{y}h14V270Z"/>')
        if x % 3:
            a.append(f'<path stroke="#7770ac" stroke-dasharray="3 5" d="M{x+4} {y+5}v32"/>')
    # 台北 101 的八段塔身。
    a.append('<path fill="#12193d" d="M742 243h54l-11 -63h-32Z M765 70h8V48h-8Z M768 48h2V20h-2Z"/>')
    for i in range(8):
        y = 66 + 15*i
        a.append(f'<path fill="#12193d" d="M750 {y}h38l-3 15h-32Z"/>'
                 f'<path stroke="#4da5b8" d="M752 {y+2}h16m2 0h15M755 {y+6}h10"/>')
    a.append("""<circle cx="769" cy="20" r="2.6" fill="#ff795e"/>
<use xlink:href="#name" x="44" y="47" fill="#645fbd"/>
<use xlink:href="#name" x="40" y="41" fill="#fff4d5"/>
<text x="40" y="149" font-size="19">Translator of Ambiguous Requirements</text>
<path fill="#101934" d="M0 247H1000V405H0Z"/>""")
    colors = [
        ("#27375a", "#162343", "#1e2c4d"),
        ("#46c2cc", "#195276", "#24688b"),
        ("#48f1c4", "#137576", "#1c9489"),
        ("#acfb7f", "#267e6c", "#64be75"),
        ("#fff196", "#bc6759", "#ed9964"),
    ]
    a.append("<defs>")
    for level, (top, side, front) in enumerate(colors):
        h = [3, 17, 37, 64, 103][level]
        windows = "".join(f"M2 {y}h3m2 0h3m2 0h2" for y in range(5, h-1, 7))
        a.append(f'<g id="b{level}" transform="translate(0 {-h})">'
                 f'<path fill="{side}" d="M16 0l10 -8v{h}l-10 8Z"/>'
                 f'<path fill="{front}" d="M0 0h16v{h}H0Z"/>'
                 f'<path fill="{top}" d="M0 0l10 -8h16L16 0Z"/>')
        if windows:
            a.append(f'<path stroke="{top}" stroke-width="2" opacity=".8" d="{windows}"/>')
        a.append('</g>')
    a.append("</defs>")
    for day in sorted(days, key=lambda d: ((d.weekday()+1) % 7, d)):
        row = (day.weekday()+1) % 7
        week = (day-min(days)).days // 7
        x = 84 + week * 17 - row * 11
        a.append(f'<use xlink:href="#b{days[day][0]}" x="{x}" y="{239+row*9}"/>')
    a.append("""<path stroke="#31446a" d="M0 307H1000M0 343H1000"/>
<style>
@keyframes glide {from {transform: translateX(-400px)} to {transform: translateX(775px)}}
#snake {animation: glide 13s linear -4.5s infinite}
@media (prefers-reduced-motion: reduce) {#snake {animation: none}}
</style>
""")
    weeks = {}
    for day, (_, count) in days.items():
        week = (day-min(days)).days // 7
        weeks[week] = weeks.get(week, 0) + count
    for week, count in weeks.items():
        size = 10 if count >= 100 else 6 if count else 3
        color = "#ffb580" if count >= 100 else "#b2c9f7" if count else "#53618a"
        a.append(f'<rect x="{52+week*17-size//2}" y="{325-size//2}" width="{size}" height="{size}" fill="{color}"/>')
    a.append("""
<g id="snake">
<path stroke="#101934" stroke-width="14" d="M-780 325H399"/>
<path stroke="#7dfbd0" stroke-width="12" stroke-dasharray="12 3" d="M275 325h105"/>
<path fill="#d5ff86" d="M380 316h18v18h-18Z"/>
<path fill="#121837" d="M391 318h4v4h-4Zm0 10h4v4h-4Z"/>
</g>""")
    a.append(f'<text x="32" y="382" font-size="22" font-weight="bold" fill="#9dfede">{total:,} CONTRIBUTIONS</text>'
             f'<text x="970" y="382" text-anchor="end" font-size="19">{min(days):%Y.%m.%d} / {max(days):%Y.%m.%d}</text>')
    return "\n".join(a + ["</svg>\n"])


def languages():
    colors = {"Python": "#71bdff", "HTML": "#ff9072", "JavaScript": "#ffe275",
              "PowerShell": "#c3a0ff", "Shell": "#62ebc7"}
    a = svg(328, "五個公開專案的程式語言位元組占比")
    a.append('<rect width="1000" height="328" rx="15" fill="#101934"/>')
    for i, (repo, label) in enumerate(PROJECTS.items()):
        result = subprocess.check_output(["gh", "api", f"repos/BIGWOO/{repo}/languages"])
        stats = json.loads(result)
        total = sum(stats.values())
        if not total:
            raise ValueError(f"{repo} 沒有語言資料")
        major = max(stats, key=stats.get)
        y = 35 + i*52
        a.append(f'<text x="26" y="{y+6}" font-size="21">{label}</text>')
        x = 308
        for language, size in sorted(stats.items(), key=lambda pair: -pair[1]):
            width = size / total * 435
            color = colors.get(language, "#c5ccde")
            a.append(f'<rect x="{x:.2f}" y="{y-8}" width="{width:.2f}" height="16" fill="{color}"/>')
            x += width
        a.append(f'<text x="973" y="{y+6}" font-size="21" text-anchor="end">{major} {stats[major]/total:.1%}</text>')
    for x, (label, color) in zip([27, 182, 313, 516, 723, 864], [*colors.items(), ("Other", "#c5ccde")]):
        a.append(f'<rect x="{x}" y="285" width="14" height="14" fill="{color}"/>'
                 f'<text x="{x+23}" y="299" font-size="18">{label}</text>')
    return "\n".join(a + ["</svg>\n"])


if __name__ == "__main__":
    for name, data in [("city", city(contributions())), ("languages", languages())]:
        ElementTree.fromstring(data)
        Path(f"{name}.svg").write_text(data, encoding="utf-8", newline="\n")
