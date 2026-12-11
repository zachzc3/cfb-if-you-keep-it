"""Build data/independent.js: the "Everyone's Independent" scenario.

Usage: python scripts/build_independent.py <cfb-cross-era-sim dir> [out_dir]

Reads team names, colors, home stadiums, 2026 conferences and end-of-2026 Elo from the
Cross-Era Simulator's data, then designs a 2027 football schedule in which all 68 power
programs are independent: openers, a Group of Six game, up to three protected rivals,
regional games and three Swiss Weeks whose opponents the site pairs during the simulation.
Needs PuLP (pip install pulp).
"""
import sys, os, json, math, shutil, itertools, collections, datetime as dt
import pulp

SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEAR = 2027
HFA = 50                      # Elo points of home field, as in the Cross-Era Simulator
REGRESS = 1 / 3               # offseason regression to 1500, as in the Cross-Era Simulator
P4 = ("SEC", "Big Ten", "Big 12", "ACC")

# Rivalries: (team, team, name, weight, played every year in 2025?). Weight: 10 iconic, 8 major,
# 6 trophy or strong, 4 historic or regional, 2 minor.
RIVALRIES = [
    ("Michigan", "Ohio State", "The Game", 10, 1), ("Alabama", "Auburn", "Iron Bowl", 10, 1), ("USC", "Notre Dame", "Jeweled Shillelagh", 10, 1),
    ("Oklahoma", "Texas", "Red River Rivalry", 10, 1), ("Georgia", "Florida", "World's Largest Outdoor Cocktail Party", 10, 1),
    ("Florida", "Florida State", "Sunshine Showdown", 10, 1), ("Clemson", "South Carolina", "Palmetto Bowl", 10, 1),
    ("Georgia", "Georgia Tech", "Clean, Old-Fashioned Hate", 10, 1), ("Oregon", "Washington", "Oregon-Washington", 10, 1),
    ("California", "Stanford", "Big Game", 10, 1), ("USC", "UCLA", "Victory Bell", 10, 1), ("Texas", "Texas A&M", "Lone Star Showdown", 10, 1),
    ("Ole Miss", "Mississippi State", "Egg Bowl", 10, 1), ("Utah", "BYU", "Holy War", 10, 1), ("Arizona", "Arizona State", "Territorial Cup", 10, 1),
    ("Iowa", "Iowa State", "Cy-Hawk", 10, 1), ("Kentucky", "Louisville", "Governor's Cup", 10, 1), ("Pittsburgh", "West Virginia", "Backyard Brawl", 10, 0),
    ("Kansas", "Missouri", "Border War", 10, 0), ("Nebraska", "Oklahoma", "Nebraska-Oklahoma", 10, 0), ("Michigan", "Michigan State", "Paul Bunyan Trophy", 10, 1),
    ("Indiana", "Purdue", "Old Oaken Bucket", 10, 1), ("Minnesota", "Wisconsin", "Paul Bunyan's Axe", 10, 1), ("Virginia", "Virginia Tech", "Commonwealth Cup", 10, 1),
    ("Alabama", "Tennessee", "Third Saturday in October", 10, 1), ("Auburn", "Georgia", "Deep South's Oldest Rivalry", 10, 1),
    ("Florida State", "Miami", "FSU-Miami", 10, 1), ("Oklahoma", "Oklahoma State", "Bedlam", 10, 0), ("Penn State", "Pittsburgh", "Keystone Classic", 8, 0),
    ("LSU", "Alabama", "LSU-Alabama", 8, 1), ("Kansas", "Kansas State", "Sunflower Showdown", 8, 1), ("Duke", "North Carolina", "Victory Bell (Tobacco Road)", 8, 1),
    ("North Carolina", "NC State", "UNC-NC State", 8, 1), ("Iowa", "Minnesota", "Floyd of Rosedale", 8, 1), ("Illinois", "Northwestern", "Land of Lincoln Trophy", 8, 1),
    ("UCF", "Florida State", "UCF-Florida State", 2, 0), ("Florida", "Tennessee", "Florida-Tennessee", 6, 1), ("Florida", "Miami", "Florida-Miami", 6, 0),
    ("Texas", "Arkansas", "Texas-Arkansas", 6, 1), ("Arkansas", "LSU", "Battle for the Golden Boot", 6, 1), ("LSU", "Texas A&M", "LSU-Texas A&M", 6, 1),
    ("LSU", "Ole Miss", "Magnolia Bowl", 6, 1), ("Baylor", "TCU", "Revivalry", 6, 1), ("SMU", "TCU", "Iron Skillet", 6, 1), ("Colorado", "Nebraska", "Colorado-Nebraska", 6, 0),
    ("Notre Dame", "Michigan", "Notre Dame-Michigan", 6, 0), ("Notre Dame", "Purdue", "Shillelagh Trophy", 6, 0), ("Notre Dame", "Stanford", "Legends Trophy", 6, 1),
    ("Miami", "Notre Dame", "Catholics vs. Convicts", 6, 0), ("Syracuse", "Boston College", "Syracuse-Boston College", 6, 1),
    ("Virginia Tech", "West Virginia", "Black Diamond Trophy", 6, 0), ("Louisville", "Cincinnati", "Keg of Nails", 6, 0), ("Kentucky", "Tennessee", "Beer Barrel", 6, 1),
    ("Vanderbilt", "Tennessee", "Vanderbilt-Tennessee", 6, 1), ("Iowa", "Wisconsin", "Heartland Trophy", 6, 1), ("Michigan", "Minnesota", "Little Brown Jug", 6, 0),
    ("Ohio State", "Penn State", "Ohio State-Penn State", 6, 1), ("North Carolina", "Virginia", "South's Oldest Rivalry", 6, 1),
    ("Texas", "Texas Tech", "Texas-Texas Tech", 4, 0), ("Texas", "Baylor", "Texas-Baylor", 4, 0), ("Texas A&M", "Baylor", "Battle of the Brazos", 4, 0),
    ("Texas A&M", "Texas Tech", "Texas A&M-Texas Tech", 4, 0), ("Texas Tech", "TCU", "West Texas Championship", 4, 1), ("Arkansas", "Texas A&M", "Southwest Classic", 4, 1),
    ("Missouri", "Arkansas", "Battle Line Rivalry", 4, 1), ("Missouri", "Nebraska", "Missouri-Nebraska Victory Bell", 4, 0), ("Missouri", "Illinois", "Arch Rivalry", 4, 0),
    ("Iowa", "Nebraska", "Heroes Trophy", 4, 1), ("Iowa State", "Kansas State", "Farmageddon", 4, 1), ("Iowa State", "Nebraska", "Iowa State-Nebraska", 4, 0),
    ("Colorado", "Utah", "Rumble in the Rockies", 4, 0), ("Notre Dame", "Boston College", "Holy War (Catholic)", 4, 0), ("Notre Dame", "Michigan State", "Megaphone Trophy", 4, 0),
    ("Syracuse", "Penn State", "Syracuse-Penn State", 4, 0), ("Syracuse", "Pittsburgh", "Syracuse-Pitt", 4, 1), ("Penn State", "West Virginia", "Penn State-West Virginia", 4, 0),
    ("Maryland", "Virginia", "Maryland-Virginia", 4, 0), ("Maryland", "West Virginia", "Maryland-West Virginia", 4, 0), ("Maryland", "Rutgers", "Maryland-Rutgers", 4, 1),
    ("NC State", "Wake Forest", "NC State-Wake Forest", 4, 1), ("Duke", "Wake Forest", "Duke-Wake Forest", 4, 1), ("North Carolina", "South Carolina", "UNC-South Carolina", 4, 0),
    ("Clemson", "Georgia Tech", "Clemson-Georgia Tech", 4, 0), ("Clemson", "NC State", "Textile Bowl", 4, 1), ("Clemson", "Florida State", "Clemson-Florida State", 4, 1),
    ("Duke", "NC State", "Duke-NC State", 4, 0), ("Illinois", "Purdue", "Purdue Cannon", 4, 1), ("Illinois", "Ohio State", "Illibuck", 4, 0),
    ("Indiana", "Michigan State", "Old Brass Spittoon", 4, 0), ("Michigan State", "Penn State", "Land Grant Trophy", 4, 1), ("Georgia", "South Carolina", "Georgia-South Carolina", 4, 1),
    ("Georgia", "Tennessee", "Georgia-Tennessee", 4, 1), ("Alabama", "Mississippi State", "Alabama-Mississippi State", 4, 1), ("Auburn", "LSU", "Tiger Bowl", 4, 1),
    ("Florida", "LSU", "Florida-LSU", 4, 0), ("Florida", "Auburn", "Florida-Auburn", 4, 0), ("Arkansas", "Ole Miss", "Arkansas-Ole Miss", 4, 1),
    ("Houston", "Texas", "Houston-Texas", 2, 0), ("Houston", "Baylor", "Houston-Baylor", 2, 0), ("Houston", "SMU", "Houston-SMU", 2, 0), ("USC", "Stanford", "USC-Stanford", 4, 0),
    ("UCLA", "California", "UCLA-Cal", 4, 0), ("Utah", "Arizona State", "Utah-Arizona State", 2, 1), ("Cincinnati", "West Virginia", "Cincinnati-West Virginia", 2, 1),
    ("Cincinnati", "Pittsburgh", "River City Rivalry", 2, 0), ("UCF", "Miami", "UCF-Miami", 2, 0), ("Vanderbilt", "Kentucky", "Vanderbilt-Kentucky", 2, 1),
    ("Rutgers", "Penn State", "Rutgers-Penn State", 2, 1),
]
# Opening-week sites: key -> (event, stadium, city, lat, lon, NFL stadium?)
SITES = {
    "Presidents Cup": ("Presidents Cup", "Northwest Stadium", "Landover, MD", 38.9076, -76.8645, True),
    "Ireland Classic": ("Ireland Classic", "Aviva Stadium", "Dublin, Ireland", 53.3352, -6.2286, False),
    "London Game": ("London Game", "Tottenham Hotspur Stadium", "London, England", 51.6042, -0.0662, False),
    "Aflac Kickoff": ("Aflac Kickoff", "Mercedes-Benz Stadium", "Atlanta, GA", 33.7554, -84.4008, True),
    "Citrus": ("Citrus Bowl", "Camping World Stadium", "Orlando, FL", 28.5392, -81.4029, False),
    "ReliaQuest": ("ReliaQuest Bowl", "Raymond James Stadium", "Tampa, FL", 27.9759, -82.5033, True),
    "Alamo": ("Alamo Bowl", "Alamodome", "San Antonio, TX", 29.4170, -98.4789, False),
    "Holiday": ("Holiday Bowl", "Snapdragon Stadium", "San Diego, CA", 32.7835, -117.1197, False),
    "Gator": ("Gator Bowl", "EverBank Stadium", "Jacksonville, FL", 30.3239, -81.6373, True),
    "Pop-Tarts": ("Pop-Tarts Bowl", "Camping World Stadium", "Orlando, FL", 28.5392, -81.4029, False),
    "Las Vegas": ("Las Vegas Bowl", "Allegiant Stadium", "Las Vegas, NV", 36.0909, -115.1833, True),
    "Texas": ("Texas Bowl", "NRG Stadium", "Houston, TX", 29.6847, -95.4107, True),
    "Sun": ("Sun Bowl", "Sun Bowl Stadium", "El Paso, TX", 31.7731, -106.5085, False),
    "Music City": ("Music City Bowl", "Nissan Stadium", "Nashville, TN", 36.1665, -86.7713, True),
    "Duke's Mayo": ("Duke's Mayo Bowl", "Bank of America Stadium", "Charlotte, NC", 35.2258, -80.8528, True),
    "Liberty": ("Liberty Bowl", "Simmons Bank Liberty Stadium", "Memphis, TN", 35.1213, -89.9773, False),
    "New Orleans": ("New Orleans Bowl", "Caesars Superdome", "New Orleans, LA", 29.9511, -90.0812, True),
    "Armed Forces": ("Armed Forces Bowl", "Amon G. Carter Stadium", "Fort Worth, TX", 32.7097, -97.3681, False),
    "GameAbove Sports": ("GameAbove Sports Bowl", "Ford Field", "Detroit, MI", 42.3400, -83.0456, True),
    "LA Bowl": ("LA Bowl", "SoFi Stadium", "Inglewood, CA", 33.9535, -118.3392, True),
    "Military": ("Military Bowl", "Navy-Marine Corps Memorial Stadium", "Annapolis, MD", 38.9849, -76.5065, False),
    "First Responder": ("First Responder Bowl", "Gerald J. Ford Stadium", "Dallas, TX", 32.8371, -96.7828, False),
    "Birmingham": ("Birmingham Bowl", "Protective Stadium", "Birmingham, AL", 33.5276, -86.8079, False),
    "Cotton": ("Cotton Bowl", "AT&T Stadium", "Arlington, TX", 32.7473, -97.0945, True),
    "Orange": ("Orange Bowl", "Hard Rock Stadium", "Miami Gardens, FL", 25.9580, -80.2389, True),
    "Fiesta": ("Fiesta Bowl", "State Farm Stadium", "Glendale, AZ", 33.5276, -112.2626, True),
    "Peach": ("Peach Bowl", "Mercedes-Benz Stadium", "Atlanta, GA", 33.7554, -84.4008, True),
    "Rose": ("Rose Bowl", "Rose Bowl", "Pasadena, CA", 34.1613, -118.1676, False),
    "Sugar": ("Sugar Bowl", "Caesars Superdome", "New Orleans, LA", 29.9511, -90.0812, True),
    "Championship": ("National Championship", "Rotating NFL stadium", "TBD", 0, 0, True),
}
BOWLS = ["Citrus", "ReliaQuest", "Alamo", "Holiday", "Gator", "Pop-Tarts", "Las Vegas", "Texas", "Sun", "Music City", "Duke's Mayo", "Liberty",
         "New Orleans", "Armed Forces", "GameAbove Sports", "LA Bowl", "Military", "First Responder", "Birmingham"]


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return json.load(f)


def miles(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    return 3958.8 * math.acos(min(1, math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(math.radians(lo2 - lo1))))


def solve(m, name):
    m.solve(pulp.PULP_CBC_CMD(msg=0, timeLimit=300))
    assert pulp.LpStatus[m.status] == "Optimal", (name, pulp.LpStatus[m.status])


# ---------- teams from the Cross-Era Simulator ----------
hist, elo, confs = load("history.json"), load("elo.json"), load("confs.json")
conf_of = {}
for c in P4:
    for i in confs["2026"][c]: conf_of[i] = c
nd = next(k for k, v in hist["teams"].items() if v[0] == "Notre Dame")
conf_of[nd] = "Independent"
IDS = sorted(conf_of, key=lambda i: hist["teams"][i][0])
assert len(IDS) == 68, len(IDS)
NAME = {i: hist["teams"][i][0] for i in IDS}
BYNAME = {v: k for k, v in NAME.items()}


def last_elo(i):
    return elo["h"][i][-1][1]


# home stadium = the venue a team used most for 2026 home games
venue_count = collections.defaultdict(collections.Counter)
for g in hist["games"]:
    if g[0] == 2026 and g[2] in conf_of and not g[9]:
        venue_count[g[2]][g[8]] += 1
TEAMS = []
for i in IDS:
    v = hist["venues"][venue_count[i].most_common(1)[0][0]]
    e26 = last_elo(i)
    TEAMS.append({"id": i, "name": NAME[i], "c1": hist["teams"][i][1], "c2": hist["teams"][i][2], "conf": conf_of[i],
                  "stadium": v[0], "city": f"{v[1]}, {v[2]}", "lat": v[3], "lon": v[4],
                  "elo26": round(e26), "elo": round(1500 + (e26 - 1500) * (1 - REGRESS))})
T = {t["id"]: t for t in TEAMS}
# Calibration from real home games, 2015-2025: Elo points per point of margin, home edge and the spread of results;
# plus how far below its power-conference host the average visiting Group of Six team rated.
import bisect
H = elo["h"]
DAYS = {t: [x[0] for x in v] for t, v in H.items()}


def elo_before(t, day):
    k = bisect.bisect_left(DAYS[t], day) - 1 if t in H else -1
    return H[t][k][1] if k >= 0 else None


xs, ys, gaps = [], [], []
for yr in range(2015, 2026):
    p4y = {i for c, ids in confs[str(yr)].items() if c in P4 + ("Pac-12",) for i in ids} | {nd}
    g6y = {i for c, ids in confs[str(yr)].items() if c not in P4 + ("Pac-12",) for i in ids}
    lo, hi = 365.25 * (yr - 2005) + 180, 365.25 * (yr - 2005) + 400
    for t, rows in H.items():
        for r in rows:
            if len(r) < 6 or not (lo < r[0] < hi) or r[5] != "h": continue
            a, b = elo_before(t, r[0]), elo_before(r[2], r[0])
            if a is None or b is None: continue
            xs.append(a - b); ys.append(r[3] - r[4])
            if t in p4y and r[2] in g6y: gaps.append(a - b)
NCAL = len(xs); mx, my = sum(xs) / NCAL, sum(ys) / NCAL
SLOPE = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
PTS = 1 / SLOPE
EDGE = my - SLOPE * mx            # home edge in points


def loglik(sd):
    tot = 0.0
    for x, y in zip(xs, ys):
        if y == 0: continue
        p = 0.5 * (1 + math.erf((EDGE + x / PTS) / sd / math.sqrt(2)))
        tot += math.log(max(1e-12, p if y > 0 else 1 - p))
    return tot


# The spread of results is fitted to who won, not to margins: blowouts inflate the margin spread
# and would make favorites lose too often.
SD = max((s / 10 for s in range(80, 260, 2)), key=loglik)
# Group of Six opponents: rated so power teams beat them at home as often as they really did in 2015-2025
g6res = []
for yr in range(2015, 2026):
    p4y = {i for c, ids in confs[str(yr)].items() if c in P4 + ("Pac-12",) for i in ids} | {nd}
    g6y = {i for c, ids in confs[str(yr)].items() if c not in P4 + ("Pac-12",) for i in ids}
    lo, hi = 365.25 * (yr - 2005) + 180, 365.25 * (yr - 2005) + 400
    for t in p4y & set(H):
        g6res += [r[3] > r[4] for r in H[t] if len(r) >= 6 and lo < r[0] < hi and r[5] == "h" and r[2] in g6y]
G6RATE = sum(g6res) / len(g6res)


def g6_rate(g):
    # same formula the site uses: spread = (Elo gap + home field) / PTS, win chance = Phi(spread / SD)
    return sum(0.5 * (1 + math.erf(((t["elo"] - g + HFA) / PTS) / SD / math.sqrt(2))) for t in TEAMS) / len(TEAMS)


lo_, hi_ = 1000.0, 1800.0
for _ in range(60):
    mid = (lo_ + hi_) / 2
    lo_, hi_ = (mid, hi_) if g6_rate(mid) > G6RATE else (lo_, mid)
G6ELO = round((lo_ + hi_) / 2)
D = {(a, b): miles(T[a]["lat"], T[a]["lon"], T[b]["lat"], T[b]["lon"]) for a in IDS for b in IDS}
key = lambda a, b: frozenset((a, b))
RIV = {}
for a, b, n, w, cur in RIVALRIES:
    assert a in BYNAME and b in BYNAME, (a, b)
    RIV[key(BYNAME[a], BYNAME[b])] = (w, n, cur)

# ---------- 1. protected heritage rivals: real rivalries, up to 3 per team ----------
cand = [tuple(sorted(k)) for k, (w, n, cur) in RIV.items() if w >= 4]
m = pulp.LpProblem("prot", pulp.LpMaximize)
z = {e: pulp.LpVariable(f"z{k}", cat="Binary") for k, e in enumerate(cand)}
for t in IDS: m += pulp.lpSum(z[e] for e in cand if t in e) <= 3
m += pulp.lpSum(RIV[key(*e)][0] ** 2 * z[e] for e in cand)
solve(m, "protected")
PROT = [e for e in cand if z[e].value() > 0.5]
NPROT = {t: sum(1 for e in PROT if t in e) for t in IDS}

# ---------- 2. regional games: fill to 7 fixed games with near, similar-strength opponents ----------
PK = {key(*e) for e in PROT}
E = [e for e in itertools.combinations(IDS, 2) if key(*e) not in PK]
m = pulp.LpProblem("regional", pulp.LpMinimize)
x = {e: pulp.LpVariable(f"r{k}", cat="Binary") for k, e in enumerate(E)}
for t in IDS: m += pulp.lpSum(x[e] for e in E if t in e) == 7 - NPROT[t]
m += pulp.lpSum((D[e] + 1.2 * abs(T[e[0]]["elo"] - T[e[1]]["elo"]) - 150 * RIV.get(key(*e), (0,))[0]) * x[e] for e in E)
solve(m, "regional")
FIXED = [(a, b, "Protected rival") for a, b in PROT] + [(a, b, "Regional") for a, b in E if x[(a, b)].value() > 0.5]

# ---------- 3. home sites: 3-4 home among the fixed games; Swiss home slots bring every team to 5 home in Weeks 3-13 ----------
m = pulp.LpProblem("home", pulp.LpMinimize)
h = {(a, b): pulp.LpVariable(f"h{k}", cat="Binary") for k, (a, b, _) in enumerate(FIXED)}
FH = {t: pulp.lpSum(h[(a, b)] if a == t else 1 - h[(a, b)] for a, b, _ in FIXED if t in (a, b)) for t in IDS}
SW = [10, 11, 12]
s = {(t, w): pulp.LpVariable(f"s{t}_{w}", cat="Binary") for t in IDS for w in SW}
for t in IDS:
    m += FH[t] >= 3; m += FH[t] <= 4
    m += pulp.lpSum(s[t, w] for w in SW) == 5 - FH[t]
for w in SW: m += pulp.lpSum(s[t, w] for t in IDS) == len(IDS) // 2
m += 0
solve(m, "home")
GAMES = [((a, b) if h[(a, b)].value() > 0.5 else (b, a)) + (ty,) for a, b, ty in FIXED]   # (home, away, type)
SWISSHOME = {t: [w for w in SW if s[t, w].value() > 0.5] for t in IDS}

# ---------- 4. Week 13 pairs every team, biggest rivalries first; then Weeks 3-9 ----------
m = pulp.LpProblem("rivalryweek", pulp.LpMaximize)
v = {g: pulp.LpVariable(f"v{k}", cat="Binary") for k, g in enumerate(GAMES)}
for t in IDS: m += pulp.lpSum(v[g] for g in GAMES if t in g[:2]) == 1
m += pulp.lpSum(RIV.get(key(g[0], g[1]), (0,))[0] ** 3 * v[g] for g in GAMES)
for a, b in [("Michigan", "Ohio State"), ("Alabama", "Auburn")]:
    m += pulp.lpSum(v[g] for g in GAMES if set(g[:2]) == {BYNAME[a], BYNAME[b]}) == 1
solve(m, "rivalry week")
WEEK = {g: 13 for g in GAMES if v[g].value() > 0.5}
rest = [g for g in GAMES if g not in WEEK]
WK = list(range(3, 10))
m = pulp.LpProblem("weeks", pulp.LpMinimize)
y = {(k, w): pulp.LpVariable(f"y{k}_{w}", cat="Binary") for k in range(len(rest)) for w in WK}
bye = {(t, w): pulp.LpVariable(f"b{t}_{w}", cat="Binary") for t in IDS for w in WK}
for k in range(len(rest)): m += pulp.lpSum(y[k, w] for w in WK) == 1
gi = {t: [k for k, g in enumerate(rest) if t in g[:2]] for t in IDS}
for t in IDS:
    for w in WK: m += pulp.lpSum(y[k, w] for k in gi[t]) + bye[t, w] == 1
    m += pulp.lpSum(bye[t, w] for w in range(5, 10)) == 1
    for w in range(3, 8):
        m += pulp.lpSum(y[k, u] for k in gi[t] if rest[k][1] == t for u in (w, w + 1, w + 2)) <= 2
        m += pulp.lpSum(y[k, u] for k in gi[t] if rest[k][0] == t for u in (w, w + 1, w + 2)) <= 2
for w in range(5, 10): m += pulp.lpSum(bye[t, w] for t in IDS) <= 16
m += pulp.lpSum((0.3 * w if g[2] == "Regional" else 0.5 * (13 - w)) * y[k, w] for k, g in enumerate(rest) for w in WK)
solve(m, "weeks")
for k, g in enumerate(rest): WEEK[g] = next(w for w in WK if y[k, w].value() > 0.5)
BYE = {t: next(w for w in WK if bye[t, w].value() > 0.5) for t in IDS}

# ---------- 5. openers, matched by end-of-2026 Elo (stand-in for the final 2026 ranking) ----------
RANK = {t: r + 1 for r, t in enumerate(sorted(IDS, key=lambda t: -T[t]["elo26"]))}
plays = {key(g[0], g[1]) for g in GAMES}


def pairup(pool):
    E = [(a, b) for a, b in itertools.combinations(sorted(pool), 2) if key(a, b) not in plays]
    m = pulp.LpProblem("open", pulp.LpMinimize)
    x = {e: pulp.LpVariable(f"o{k}", cat="Binary") for k, e in enumerate(E)}
    for t in pool: m += pulp.lpSum(x[e] for e in E if t in e) == 1
    m += pulp.lpSum((5 * abs(RANK[a] - RANK[b]) + D[(a, b)] / 2000) * x[(a, b)] for a, b in E)
    solve(m, "openers")
    return sorted((e for e in E if x[e].value() > 0.5), key=lambda e: RANK[e[0]] + RANK[e[1]])


def sdist(t, site):
    return miles(T[t]["lat"], T[t]["lon"], SITES[site][3], SITES[site][4])


order = sorted(IDS, key=lambda t: RANK[t])
neutral, campus = pairup(order[:46]), pairup(order[46:])
OPEN = []
for (site, ty, wk, day), (a, b) in zip([("Presidents Cup", "Presidents Cup", 0, "2027-08-28"), ("Ireland Classic", "International", 0, "2027-08-28"),
                                        ("London Game", "International", 0, "2027-08-28"), ("Aflac Kickoff", "Kickoff classic", 1, "2027-09-04")], neutral[:4]):
    OPEN.append({"wk": wk, "date": day, "site": site, "type": ty, "a": a, "b": b})
bowled = neutral[4:]; assign = []
for k in range(0, len(bowled), 4):
    chunk = bowled[k:k + 4]
    best = min(itertools.permutations(BOWLS[k:k + len(chunk)]), key=lambda perm: sum(sdist(a, bw) + sdist(b, bw) for (a, b), bw in zip(chunk, perm)))
    assign += list(zip(chunk, best))
days = ["2027-09-04", "2027-09-04", "2027-09-04", "2027-09-03", "2027-09-05", "2027-09-02", "2027-09-06", "2027-09-04", "2027-09-03", "2027-09-05", "2027-09-04", "2027-09-04"]
w1 = sorted([p for p in assign if SITES[p[1]][5] or p[1] == "Pop-Tarts"], key=lambda p: BOWLS.index(p[1]))
for k, ((a, b), bw) in enumerate(w1): OPEN.append({"wk": 1, "date": days[k % len(days)], "site": bw, "type": "Bowl", "a": a, "b": b})
for (a, b), bw in sorted([p for p in assign if p not in w1], key=lambda p: BOWLS.index(p[1])):
    OPEN.append({"wk": 2, "date": "2027-09-11", "site": bw, "type": "Bowl", "a": a, "b": b})
for k, (a, b) in enumerate(campus):
    home, away = sorted((a, b), key=lambda t: RANK[t]); wk = 1 + k % 2
    OPEN.append({"wk": wk, "date": "2027-09-04" if wk == 1 else "2027-09-11", "site": "campus", "type": "Challenge Game", "a": home, "b": away})
EARLY = {t: {} for t in IDS}
for o in OPEN: EARLY[o["a"]][o["wk"]] = EARLY[o["b"]][o["wk"]] = "open"
G6WK = {}
for t in IDS:
    free = [w for w in (0, 1, 2) if w not in EARLY[t]]
    G6WK[t] = 0 if 0 in free else free[-1]
assert all(sum(1 for o in OPEN if t in (o["a"], o["b"])) == 1 for t in IDS)

# ---------- write data/independent.js and copy logos ----------
out = {
    "year": YEAR, "built": dt.date.today().isoformat(), "hfa": HFA, "g6elo": G6ELO, "regress": REGRESS,
    "pts": round(PTS, 2), "sd": round(SD, 2), "calib": {"games": NCAL, "g6games": len(gaps)},
    "teams": TEAMS,
    "rank26": {t: RANK[t] for t in IDS},
    "rivalries": [{"a": BYNAME[a], "b": BYNAME[b], "name": n, "w": w, "cur": cur,
                   "protected": key(BYNAME[a], BYNAME[b]) in PK} for a, b, n, w, cur in RIVALRIES],
    "games": [{"wk": WEEK[g], "home": g[0], "away": g[1], "type": g[2]} for g in sorted(GAMES, key=lambda g: (WEEK[g], NAME[g[0]]))],
    "openers": OPEN, "g6wk": G6WK, "bye": BYE, "swissHome": SWISSHOME,
    "sites": {k: {"name": v[0], "stadium": v[1], "city": v[2], "lat": v[3], "lon": v[4], "nfl": v[5]} for k, v in SITES.items()},
    "bowlsRetired": ["Fenway (Fenway Park is mid-baseball-season)", "Pinstripe (Yankee Stadium is mid-baseball-season)", "Rate (Chase Field is a baseball stadium)"],
    "bowlsUnused": [b for b in BOWLS if b not in {bw for _, bw in assign}],
}
os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
with open(os.path.join(OUT, "data", "independent.js"), "w", encoding="utf-8") as f:
    f.write("// Built by scripts/build_independent.py from the Cross-Era Simulator's data. Do not edit by hand.\n")
    f.write("window.IND = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n")
os.makedirs(os.path.join(OUT, "logos"), exist_ok=True)
for t in IDS:
    srcl = os.path.join(SRC, "logos", f"{t}.png")
    if os.path.exists(srcl): shutil.copyfile(srcl, os.path.join(OUT, "logos", f"{t}.png"))
lost = [n for a, b, n, w, cur in RIVALRIES if w == 10 and key(BYNAME[a], BYNAME[b]) not in PK]
print(f"teams {len(IDS)} | protected {len(PROT)} {dict(collections.Counter(NPROT.values()))} | iconic unprotected {lost} | G6 Elo {G6ELO}")
print(f"calibration: {PTS:.1f} Elo per point, result spread {SD:.1f} pts, from {NCAL} home games ({len(gaps)} power vs G6)")
print("top 6 by end-2026 Elo:", [(NAME[t], T[t]["elo26"]) for t in order[:6]])
print("openers:", [(o["site"], NAME[o["a"]], NAME[o["b"]]) for o in OPEN[:4]], "| unused bowls:", out["bowlsUnused"])
