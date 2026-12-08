"""Builds cards/stats.svg from live GitHub data. Run by .github/workflows/snake.yml every night."""
import json, html, os, urllib.request
from collections import Counter

USER = os.environ.get("GH_USER", "kamaLc73")
Q = """{user(login:"%s"){followers{totalCount} contributionsCollection{totalCommitContributions contributionCalendar{totalContributions}}
repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount
languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}""" % USER
req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": Q}).encode(),
                             headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(req))["data"]["user"]; r = d['repositories']
stars=sum(n['stargazerCount'] for n in r['nodes']); repos=r['totalCount']
cc=d['contributionsCollection']; commits=cc['totalCommitContributions']; contrib=cc['contributionCalendar']['totalContributions']
c=Counter()
for n in r['nodes']:
    for e in n['languages']['edges']: c[e['node']['name']]+=e['size']
top=c.most_common(5); tot=sum(v for _,v in top)
W,H=1200,300; MONO='ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace'
rows=[("public repos",repos),("stars earned",stars),("commits (1y)",commits),("contributions (1y)",contrib),("followers",d['followers']['totalCount'])]
left=""
for i,(k,v) in enumerate(rows):
    y=110+i*34; dl=0.3+i*0.15
    left+=f'<g class="in" style="animation-delay:{dl:.2f}s"><text x="48" y="{y}" class="k">{k}</text><text x="250" y="{y}" class="dots">{"." * 12}</text><text x="440" y="{y}" class="v" text-anchor="end">{v}</text></g>'
right=""; BX=640; CELL=12; GAP=3; NC=26
for i,(lang,v) in enumerate(top):
    y=96+i*34; pct=v/tot*100; n=max(1,round(pct/100*NC))
    cells="".join(f'<rect x="{BX+150+j*(CELL+GAP)}" y="{y-11}" width="{CELL}" height="{CELL}" class="{"on" if j<n else "off"}" style="animation-delay:{0.5+i*0.15+j*0.03:.2f}s"/>' for j in range(NC))
    right+=f'<text x="{BX}" y="{y}" class="k">{html.escape(lang)}</text>{cells}<text x="{W-40}" y="{y}" class="v" text-anchor="end">{pct:.0f}%</text>'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
text{{font-family:{MONO}}}
.k{{font-size:16px;fill:#c9d1d9}} .v{{font-size:16px;font-weight:700;fill:#7ee787}} .dots{{font-size:16px;fill:#30363d}}
.h{{font-size:15px;fill:#7d8590}} .g{{fill:#3fb950}}
.in{{opacity:0;animation:in .5s ease-out forwards}}
@keyframes in{{from{{opacity:0;transform:translateX(-10px)}}to{{opacity:1;transform:none}}}}
.on{{fill:#3fb950;opacity:0;animation:pop .3s steps(2) forwards}} .off{{fill:#161b22}}
@keyframes pop{{to{{opacity:1}}}}
.s{{fill:#c9d1d9;animation:tw 3s ease-in-out infinite}} @keyframes tw{{0%,100%{{opacity:.1}}50%{{opacity:.7}}}}
</style>
<defs><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#1f2937"/></pattern>
<clipPath id="f"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16"/></clipPath></defs>
<g clip-path="url(#f)">
<rect width="{W}" height="{H}" fill="#0a0d14"/><rect width="{W}" height="{H}" fill="url(#grid)" opacity=".5"/>
<rect width="{W}" height="40" fill="#161b22"/>
<circle cx="24" cy="20" r="6" fill="#ff5f57"/><circle cx="44" cy="20" r="6" fill="#febc2e"/><circle cx="64" cy="20" r="6" fill="#28c840"/>
<text x="{W/2}" y="25" text-anchor="middle" class="h"><tspan class="g">kamal@github</tspan>:~$ gh stats</text>
<text x="48" y="74" class="h"><tspan class="g">$</tspan> stats --me</text>
<text x="{BX}" y="62" class="h"><tspan class="g">$</tspan> languages --top 5</text>
<line x1="{BX-60}" y1="60" x2="{BX-60}" y2="{H-30}" stroke="#30363d" stroke-dasharray="4 6"/>
{left}{right}
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="none" stroke="#30363d" stroke-width="1.5"/>
</svg>'''
open(os.path.join(os.path.dirname(__file__), '..', 'cards', 'stats.svg'),'w',encoding='utf8',newline='\n').write(svg); print(len(svg)//1024,'KB')
