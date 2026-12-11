"""Build data/prestige.js: a long-run program prestige score for every power and Group of Six team.

Usage: python -I scripts/build_prestige.py ../cfb-cross-era-sim .

Prestige comes from the Cross-Era Simulator's AP poll history (polls.json: per team and season,
[weeks ranked, polls that season, preseason, final, high, low, average]) and national titles (titles.json):
  each season adds the share of that season's polls the team was ranked in, plus (26 - final rank) / 25
  when it finished ranked; each national title adds 2. Seasons count fully from 2000, 0.6 from 1980,
  0.35 from 1950, and not before. Used by Mega Conferences to deal blue bloods out evenly across pods.
"""
import json
import os
import sys

sim, site = sys.argv[1], sys.argv[2]
polls = json.load(open(os.path.join(sim, "polls.json"), encoding="utf-8"))
titles = json.load(open(os.path.join(sim, "titles.json"), encoding="utf-8"))
src = open(os.path.join(site, "data", "independent.js"), encoding="utf-8").read()
data = json.loads(src[src.index("{"):src.rindex("}") + 1])


def weight(y):
    return 1 if y >= 2000 else 0.6 if y >= 1980 else 0.35 if y >= 1950 else 0


def prestige(i):
    score = 0.0
    for y, v in polls.get(i, {}).items():
        if v[1]:
            score += weight(int(y)) * (v[0] / v[1] + (max(0, 26 - v[3]) / 25 if v[3] else 0))
    score += sum(2 * weight(y) for y in titles.get(i, {}).get("n", []))
    return round(score, 1)


out = {t["id"]: prestige(t["id"]) for t in data["teams"] + data["g6"]}
with open(os.path.join(site, "data", "prestige.js"), "w", encoding="utf-8", newline="\n") as f:
    f.write("// Program prestige from AP poll history and national titles (scripts/build_prestige.py)\n")
    f.write("window.PRESTIGE = " + json.dumps(out, separators=(",", ":")) + ";\n")
top = sorted(out, key=lambda i: -out[i])[:5]
print(len(out), "teams; top:", ", ".join(f"{next(t['name'] for t in data['teams'] + data['g6'] if t['id'] == i)} {out[i]}" for i in top))
