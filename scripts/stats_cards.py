"""Downloads the profile summary cards and recolors them to match the README (blue titles, dark background, outline)."""
import os, urllib.request

USER = os.environ.get("GH_USER", "kamaLc73")
BASE = "https://github-profile-summary-cards.vercel.app/api/cards/{}?username={}&theme=github_dark"
CARDS = {"stats": "stats-b2.svg", "repos-per-language": "langs-b2.svg"}
SWAP = {
    "#0366d6": "#4493f8",   # titles -> blue
    "#0d1117": "#0a0d14",   # background -> banner background
    "#2e343b": "#30363d",   # outline
}
out_dir = os.path.join(os.path.dirname(__file__), "..", "cards")
for kind, name in CARDS.items():
    req = urllib.request.Request(BASE.format(kind, USER), headers={"User-Agent": "profile-readme"})
    svg = urllib.request.urlopen(req, timeout=60).read().decode("utf8")
    for a, b in SWAP.items():
        svg = svg.replace(a, b)
    svg = svg.replace('rx="5" ry="5"', 'rx="10" ry="10"').replace('stroke-width="1" fill="#0a0d14"', 'stroke-width="1" fill="#0a0d14"')
    with open(os.path.join(out_dir, name), "w", encoding="utf8", newline="\n") as f:
        f.write(svg)
    print("wrote", name, len(svg))
