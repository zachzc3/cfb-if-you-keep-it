"""Build data/independent.js: the "Everyone's Independent" scenario's data.

Usage: python scripts/build_independent.py <cfb-cross-era-sim dir> [out_dir]

Reads team names, colors, home stadiums, 2026 conferences and end-of-2026 Elo from the
Cross-Era Simulator's data; picks the default protected rivals (real rivalries, up to three
per team); fits the game model to real 2015-2025 results; and lists the opening-week and bowl
sites. The site builds each season's schedule in the browser from the scenario settings.
Needs PuLP (pip install pulp).
"""
import sys, os, json, math, shutil, itertools, collections, datetime as dt
import pulp

SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEAR = 2027
HFA = 40                      # modern 2020s FBS home-field advantage (~3.0 pts)
REGRESS = 1 / 3               # offseason regression toward a 5-year program prior blended with 1500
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
# Rivalries with a Group of Six team: they only count when you add that team to the field
G6_RIVALRIES = [
    ("Oregon", "Oregon State", "Civil War", 10, 1), ("Washington", "Washington State", "Apple Cup", 10, 1), ("Army", "Navy", "Army-Navy", 10, 1),
    ("Colorado", "Colorado State", "Rocky Mountain Showdown", 8, 0), ("UCF", "South Florida", "War on I-4", 6, 0), ("Notre Dame", "Navy", "Notre Dame-Navy", 6, 0),
    ("Cincinnati", "Miami (OH)", "Victory Bell (Ohio)", 6, 0), ("Utah", "Utah State", "Battle of the Brothers", 4, 0), ("BYU", "Boise State", "BYU-Boise State", 4, 0),
    ("LSU", "Tulane", "Battle for the Rag", 4, 0), ("Ole Miss", "Memphis", "Ole Miss-Memphis", 4, 0), ("Notre Dame", "Army", "Notre Dame-Army", 4, 0),
    ("Houston", "Rice", "Bayou Bucket", 4, 0), ("West Virginia", "Marshall", "Friends of Coal", 4, 0), ("NC State", "East Carolina", "NC State-East Carolina", 4, 0),
    ("SMU", "North Texas", "Safeway Bowl", 2, 0), ("Boston College", "UConn", "BC-UConn", 2, 0),
]
# FCS schools for one-a-year local games: name -> (city, state, lat, lon). Rated as one average FCS opponent.
FCS = {
    "Abilene Christian": ("Abilene", "TX", 32.47, -99.71), "Alabama State": ("Montgomery", "AL", 32.36, -86.30), "Alcorn State": ("Lorman", "MS", 31.87, -91.13),
    "Arkansas-Pine Bluff": ("Pine Bluff", "AR", 34.23, -92.02), "Austin Peay": ("Clarksville", "TN", 36.53, -87.35), "Bethune-Cookman": ("Daytona Beach", "FL", 29.21, -81.03),
    "Bryant": ("Smithfield", "RI", 41.92, -71.54), "Bucknell": ("Lewisburg", "PA", 40.96, -76.88), "Cal Poly": ("San Luis Obispo", "CA", 35.30, -120.66),
    "Campbell": ("Buies Creek", "NC", 35.41, -78.74), "Central Arkansas": ("Conway", "AR", 35.08, -92.46), "Central Connecticut": ("New Britain", "CT", 41.69, -72.77),
    "Charleston Southern": ("North Charleston", "SC", 32.98, -80.07), "Chattanooga": ("Chattanooga", "TN", 35.05, -85.31), "Colgate": ("Hamilton", "NY", 42.82, -75.54),
    "Delaware State": ("Dover", "DE", 39.19, -75.54), "Duquesne": ("Pittsburgh", "PA", 40.44, -79.99), "East Tennessee State": ("Johnson City", "TN", 36.30, -82.37),
    "East Texas A&M": ("Commerce", "TX", 33.24, -95.90), "Eastern Illinois": ("Charleston", "IL", 39.48, -88.18), "Eastern Kentucky": ("Richmond", "KY", 37.74, -84.29),
    "Eastern Washington": ("Cheney", "WA", 47.49, -117.58), "Elon": ("Elon", "NC", 36.10, -79.50), "Florida A&M": ("Tallahassee", "FL", 30.42, -84.29),
    "Fordham": ("Bronx", "NY", 40.86, -73.89), "Furman": ("Greenville", "SC", 34.93, -82.44), "Gardner-Webb": ("Boiling Springs", "NC", 35.25, -81.67),
    "Grambling": ("Grambling", "LA", 32.53, -92.71), "Hampton": ("Hampton", "VA", 37.02, -76.34), "Holy Cross": ("Worcester", "MA", 42.24, -71.81),
    "Houston Christian": ("Houston", "TX", 29.69, -95.52), "Howard": ("Washington", "DC", 38.92, -77.02), "Idaho": ("Moscow", "ID", 46.73, -117.01),
    "Idaho State": ("Pocatello", "ID", 42.86, -112.43), "Illinois State": ("Normal", "IL", 40.51, -88.99), "Incarnate Word": ("San Antonio", "TX", 29.47, -98.47),
    "Indiana State": ("Terre Haute", "IN", 39.47, -87.41), "Jackson State": ("Jackson", "MS", 32.30, -90.21), "Lafayette": ("Easton", "PA", 40.70, -75.21),
    "Lamar": ("Beaumont", "TX", 30.04, -94.07), "Lehigh": ("Bethlehem", "PA", 40.61, -75.38), "Lindenwood": ("St. Charles", "MO", 38.79, -90.50),
    "Long Island University": ("Brookville", "NY", 40.81, -73.59), "Maine": ("Orono", "ME", 44.90, -68.67), "McNeese": ("Lake Charles", "LA", 30.18, -93.22),
    "Mercer": ("Macon", "GA", 32.83, -83.65), "Mercyhurst": ("Erie", "PA", 42.11, -80.05), "Merrimack": ("North Andover", "MA", 42.67, -71.12),
    "Mississippi Valley State": ("Itta Bena", "MS", 33.50, -90.33), "Monmouth": ("West Long Branch", "NJ", 40.28, -74.01), "Montana": ("Missoula", "MT", 46.86, -113.98),
    "Montana State": ("Bozeman", "MT", 45.67, -111.05), "Morgan State": ("Baltimore", "MD", 39.34, -76.58), "Murray State": ("Murray", "KY", 36.61, -88.31),
    "New Hampshire": ("Durham", "NH", 43.14, -70.93), "Nicholls": ("Thibodaux", "LA", 29.79, -90.80), "Norfolk State": ("Norfolk", "VA", 36.85, -76.26),
    "North Alabama": ("Florence", "AL", 34.81, -87.68), "North Carolina A&T": ("Greensboro", "NC", 36.07, -79.77), "North Carolina Central": ("Durham", "NC", 35.97, -78.90),
    "North Dakota": ("Grand Forks", "ND", 47.92, -97.07), "Northern Arizona": ("Flagstaff", "AZ", 35.18, -111.65), "Northern Colorado": ("Greeley", "CO", 40.40, -104.70),
    "Northern Iowa": ("Cedar Falls", "IA", 42.51, -92.46), "Northwestern State": ("Natchitoches", "LA", 31.75, -93.10), "Portland State": ("Portland", "OR", 45.51, -122.68),
    "Prairie View A&M": ("Prairie View", "TX", 30.09, -95.99), "Rhode Island": ("Kingston", "RI", 41.48, -71.53), "Richmond": ("Richmond", "VA", 37.57, -77.54),
    "Robert Morris": ("Moon Township", "PA", 40.52, -80.22), "SE Louisiana": ("Hammond", "LA", 30.51, -90.47), "Sacred Heart": ("Fairfield", "CT", 41.22, -73.24),
    "Samford": ("Birmingham", "AL", 33.46, -86.79), "South Dakota": ("Vermillion", "SD", 42.78, -96.93), "South Dakota State": ("Brookings", "SD", 44.31, -96.80),
    "Southeast Missouri State": ("Cape Girardeau", "MO", 37.31, -89.53), "Southern": ("Baton Rouge", "LA", 30.52, -91.19), "Southern Illinois": ("Carbondale", "IL", 37.71, -89.22),
    "Southern Utah": ("Cedar City", "UT", 37.68, -113.07), "Stephen F. Austin": ("Nacogdoches", "TX", 31.62, -94.65), "Stonehill": ("Easton", "MA", 42.06, -71.10),
    "Stony Brook": ("Stony Brook", "NY", 40.91, -73.12), "Tarleton State": ("Stephenville", "TX", 32.22, -98.21), "Tennessee State": ("Nashville", "TN", 36.17, -86.83),
    "Tennessee Tech": ("Cookeville", "TN", 36.18, -85.51), "Texas Southern": ("Houston", "TX", 29.72, -95.36), "The Citadel": ("Charleston", "SC", 32.80, -79.96),
    "Towson": ("Towson", "MD", 39.39, -76.61), "UAlbany": ("Albany", "NY", 42.69, -73.82), "UC Davis": ("Davis", "CA", 38.54, -121.76),
    "UT Martin": ("Martin", "TN", 36.34, -88.86), "UT Rio Grande Valley": ("Edinburg", "TX", 26.30, -98.17), "Utah Tech": ("St. George", "UT", 37.10, -113.57),
    "VMI": ("Lexington", "VA", 37.79, -79.44), "Villanova": ("Villanova", "PA", 40.04, -75.34), "Wagner": ("Staten Island", "NY", 40.61, -74.09),
    "Weber State": ("Ogden", "UT", 41.19, -111.94), "West Georgia": ("Carrollton", "GA", 33.57, -85.10), "Western Carolina": ("Cullowhee", "NC", 35.31, -83.18),
    "Western Illinois": ("Macomb", "IL", 40.47, -90.68), "William & Mary": ("Williamsburg", "VA", 37.27, -76.71), "Wofford": ("Spartanburg", "SC", 34.96, -81.93),
    "Youngstown State": ("Youngstown", "OH", 41.10, -80.65),
}
# Opening-week sites: key -> (event, stadium, city, lat, lon, NFL stadium?)
SITES = {
    "Presidents Cup": ("Presidents Cup", "Northwest Stadium", "Landover, MD", 38.9076, -76.8645, True),
    "Ireland Classic": ("Ireland Classic", "Aviva Stadium", "Dublin, Ireland", 53.3352, -6.2286, False),
    "Union Jack Classic": ("Union Jack Classic", "Tottenham Hotspur Stadium", "London, England", 51.6042, -0.0662, False),
    "Vegas Kickoff Classic": ("Vegas Kickoff Classic", "Allegiant Stadium", "Las Vegas, NV", 36.0909, -115.1833, True),
    "Texas Kickoff": ("Texas Kickoff", "NRG Stadium", "Houston, TX", 29.6847, -95.4107, True),
    "Duke's Mayo Classic": ("Duke's Mayo Classic", "Bank of America Stadium", "Charlotte, NC", 35.2258, -80.8528, True),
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
hist, elo, confs, ratings = load("history.json"), load("elo.json"), load("confs.json"), load("ratings.json")
elo_by_yr = collections.defaultdict(dict)
for r in ratings["rows"]:
    if r.get("e") is not None:
        elo_by_yr[r["id"]][r["y"]] = r["e"]


def prog_prior(i, e26):
    # 5-year (2022-2026) program Elo blended 50/50 with 1500 so established brands retain recruiting inertia
    recent = [elo_by_yr[i][y] for y in range(2022, 2027) if y in elo_by_yr[i]]
    avg5 = sum(recent) / len(recent) if recent else e26
    return 0.5 * avg5 + 0.5 * 1500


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
                  "stadium": v[0], "city": f"{v[1]}, {v[2]}", "state": v[2], "lat": v[3], "lon": v[4],
                  "elo26": round(e26), "elo": round(prog_prior(i, e26) + (e26 - prog_prior(i, e26)) * (1 - REGRESS))})
T = {t["id"]: t for t in TEAMS}
# Group of Six: the 2026 non-power FBS conferences plus UConn. They're opponents, or power teams if you add them to the field.
g6_conf = {i: c for c, ids in confs["2026"].items() if c not in P4 for i in ids}
g6_conf.update({k: "Independent (FBS)" for k, v in hist["teams"].items() if v[0] == "UConn"})
g6_venue = collections.defaultdict(collections.Counter)
for g in hist["games"]:
    if 2024 <= g[0] <= 2026 and g[2] in g6_conf and not g[9]:
        g6_venue[g[2]][g[8]] += 1 + (g[0] == 2026)
G6 = []
for i in sorted(g6_conf, key=lambda i: hist["teams"][i][0]):
    v = hist["venues"][g6_venue[i].most_common(1)[0][0]]
    e26 = last_elo(i)
    G6.append({"id": i, "name": hist["teams"][i][0].replace("\ufffd", "e"), "c1": hist["teams"][i][1], "c2": hist["teams"][i][2], "conf": g6_conf[i],
               "stadium": v[0], "city": f"{v[1]}, {v[2]}", "state": v[2], "lat": v[3], "lon": v[4], "elo26": round(e26), "raw": prog_prior(i, e26) + (e26 - prog_prior(i, e26)) * (1 - REGRESS)})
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


def shift_rate(sh):
    # average chance a power team beats a Group of Six team at home, every pairing weighted equally
    return sum(0.5 * (1 + math.erf(((t["elo"] - (g["raw"] + sh) + HFA) / PTS) / SD / math.sqrt(2))) for t in TEAMS for g in G6) / (len(TEAMS) * len(G6))


lo_, hi_ = -600.0, 600.0
for _ in range(60):
    mid = (lo_ + hi_) / 2
    lo_, hi_ = (mid, hi_) if shift_rate(mid) > G6RATE else (lo_, mid)
G6SHIFT = round((lo_ + hi_) / 2)   # Elo ratings run high across the power/G6 line; this sets them to the real 2015-2025 win rate
for g in G6:
    g["elo"] = round(g.pop("raw") + G6SHIFT)
# FCS opponents: one rating, set so power teams beat them at home as often as they really did in 2015-2025
fcsres = []
for yr in range(2015, 2026):
    p4y = {i for c, ids in confs[str(yr)].items() if c in P4 + ("Pac-12",) for i in ids} | {nd}
    fbsy = {i for ids in confs[str(yr)].values() for i in ids} | {nd} | set(g6_conf)
    for g in hist["games"]:
        if g[0] == yr and g[2] in p4y and g[3] not in fbsy and not g[9]:
            fcsres.append(g[4] > g[5])
FCSRATE = sum(fcsres) / len(fcsres)
lo_, hi_ = 600.0, 1600.0
for _ in range(60):
    mid = (lo_ + hi_) / 2
    lo_, hi_ = (mid, hi_) if g6_rate(mid) > FCSRATE else (lo_, mid)
FCSELO = round((lo_ + hi_) / 2)
fcs_id = {v[0]: k for k, v in hist["teams"].items()}
FCSL = [{"id": fcs_id.get(n, "fcs-" + n.lower().replace(" ", "-").replace("&", "")), "name": n, "city": f"{c}, {st}", "state": st, "lat": la, "lon": lo,
         "logo": os.path.exists(os.path.join(SRC, "logos", f"{fcs_id.get(n, 'x')}.png"))} for n, (c, st, la, lo) in FCS.items()]
D = {(a, b): miles(T[a]["lat"], T[a]["lon"], T[b]["lat"], T[b]["lon"]) for a in IDS for b in IDS}
key = lambda a, b: frozenset((a, b))
# ---------- rivalries: fan intensity from KnowRivalry, names and series from the Cross-Era Simulator ----------
# Intensity = rivalry points both fan bases give each other in the KnowRivalry survey (each fan splits 100 points
# among their rivals), so 0-200. The hand list above adds names and dormant rivalries the survey may not cover.
ALLBY = {**BYNAME, **{g["name"]: g["id"] for g in G6}}
ALL = set(IDS) | {g["id"] for g in G6}
kr, rvj = load("knowrivalry.json"), load("rivalries.json")
INT = {}
for t, lst in kr["t"].items():
    for o, x, y, tot in lst:
        if t in ALL and o in ALL and t != o: INT[key(t, o)] = max(INT.get(key(t, o), 0), tot)
NAMES = {}
for a, b, n, *_ in RIVALRIES + G6_RIVALRIES:
    assert a in ALLBY and b in ALLBY, (a, b)
    NAMES[key(ALLBY[a], ALLBY[b])] = n
for n, a, b in rvj["rivalries"]:
    if a in ALL and b in ALL: NAMES[key(a, b)] = n.replace("–", "-")   # the simulator's hand-picked names win
PAIRS = set(NAMES) | {k for k, v in INT.items() if v >= 10}
SER = collections.defaultdict(lambda: [0, 0, 0, None, None])   # per sorted pair: wins of first team, wins of second, ties, first met, last met
for g in hist["games"]:
    k = key(g[2], g[3])
    if k not in PAIRS: continue
    lo_id = min(g[2], g[3]); x = SER[k]
    if g[4] == g[5]: x[2] += 1
    elif (g[4] > g[5]) == (g[2] == lo_id): x[0] += 1
    else: x[1] += 1
    x[3] = g[0] if x[3] is None else min(x[3], g[0]); x[4] = g[0] if x[4] is None else max(x[4], g[0])

# ---------- 1. default protected rivals: the most intense rivalries, up to 3 per power team ----------
cand = [tuple(sorted(k)) for k in PAIRS if k <= set(IDS) and INT.get(k, 0) >= 20]
m = pulp.LpProblem("prot", pulp.LpMaximize)
z = {e: pulp.LpVariable(f"z{k}", cat="Binary") for k, e in enumerate(cand)}
for t in IDS: m += pulp.lpSum(z[e] for e in cand if t in e) <= 3
m += pulp.lpSum(INT[key(*e)] ** 2 * z[e] for e in cand)
solve(m, "protected")
PROT = [e for e in cand if z[e].value() > 0.5]
NPROT = {t: sum(1 for e in PROT if t in e) for t in IDS}
PK = {key(*e) for e in PROT}
army_navy = key(ALLBY["Army"], ALLBY["Navy"])
RIVOUT = []
for k in sorted(PAIRS, key=lambda k: (-INT.get(k, 0), NAMES.get(k, ""))):
    a, b = sorted(k); x = SER[k]
    g6 = not k <= set(IDS)
    RIVOUT.append({"a": a, "b": b, "name": NAMES.get(k) or f"{(T.get(a) or next(g for g in G6 if g['id'] == a))['name']}-{(T.get(b) or next(g for g in G6 if g['id'] == b))['name']}",
                   "w": round(INT.get(k, 0)), "kr": k in INT, "cur": int(x[4] == 2026), "ser": x[:3], "first": x[3], "last": x[4],
                   "protected": (k in PK) if not g6 else (INT.get(k, 0) >= 100 or k == army_navy), **({"g6": True} if g6 else {})})

# ---------- write data/independent.js and copy logos ----------
out = {
    "year": YEAR, "built": dt.date.today().isoformat(), "hfa": HFA, "g6elo": G6ELO, "regress": REGRESS,
    "pts": round(PTS, 2), "sd": round(SD, 2), "calib": {"games": NCAL, "g6games": len(gaps)},
    "teams": TEAMS,
    "rank26": {t: r + 1 for r, t in enumerate(sorted(IDS + [g["id"] for g in G6], key=lambda t: -(T[t]["elo26"] if t in T else next(g["elo26"] + G6SHIFT for g in G6 if g["id"] == t))))},
    "g6": G6, "fcs": FCSL, "fcsElo": FCSELO, "g6shift": G6SHIFT, "rates": {"g6": round(G6RATE, 3), "fcs": round(FCSRATE, 3), "fcsGames": len(fcsres)},
    "rivalries": RIVOUT, "krSrc": "KnowRivalry fan survey (knowrivalry.com), via the Cross-Era Simulator",
    "bowls": BOWLS,
    # every 2026 meeting between two of the 68, for the no-rematch rule on bowls and kickoff games ("a|b", same order as the site's pairKey)
    "played26": sorted({"|".join(sorted((g[2], g[3]))) for g in hist["games"] if g[0] == 2026 and (g[2] in conf_of or g[2] in g6_conf) and (g[3] in conf_of or g[3] in g6_conf)}),
    "sites": {k: {"name": v[0], "stadium": v[1], "city": v[2], "lat": v[3], "lon": v[4], "nfl": v[5]} for k, v in SITES.items()},
    "bowlsRetired": ["Fenway (Fenway Park is mid-baseball-season)", "Pinstripe (Yankee Stadium is mid-baseball-season)", "Rate (Chase Field is a baseball stadium)"],
}
os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
with open(os.path.join(OUT, "data", "independent.js"), "w", encoding="utf-8") as f:
    f.write("// Built by scripts/build_independent.py from the Cross-Era Simulator's data. Do not edit by hand.\n")
    f.write("window.IND = " + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n")
# stamp the data file's hash into index.html's script tag, so browsers don't pair a new page with a cached old data file
import hashlib, re
with open(os.path.join(OUT, "data", "independent.js"), "rb") as f: VER = hashlib.sha1(f.read()).hexdigest()[:10]
idx = os.path.join(OUT, "index.html")
if os.path.exists(idx):
    with open(idx, encoding="utf-8") as f: page = f.read()
    page = re.sub(r'src="data/independent\.js(\?v=[0-9a-f]*)?"', f'src="data/independent.js?v={VER}"', page)
    with open(idx, "w", encoding="utf-8", newline="") as f: f.write(page)
os.makedirs(os.path.join(OUT, "logos"), exist_ok=True)
for t in IDS + [g["id"] for g in G6] + [f["id"] for f in FCSL if f["logo"]]:
    srcl = os.path.join(SRC, "logos", f"{t}.png")
    if os.path.exists(srcl): shutil.copyfile(srcl, os.path.join(OUT, "logos", f"{t}.png"))
lost = [r["name"] for r in RIVOUT if r["w"] >= 100 and not r["protected"] and "g6" not in r]
print(f"teams {len(IDS)} | protected {len(PROT)} {dict(collections.Counter(NPROT.values()))} | iconic unprotected {lost} | G6 Elo {G6ELO}")
print(f"calibration: {PTS:.1f} Elo per point, result spread {SD:.1f} pts, from {NCAL} home games ({len(gaps)} power vs G6)")
print(f"G6: {len(G6)} teams, shift {G6SHIFT} | FCS: {len(FCSL)} schools, rating {FCSELO} (power teams won {FCSRATE:.1%} of {len(fcsres)} home games)")
print("top 6 by end-2026 Elo:", [(t["name"], t["elo26"]) for t in sorted(TEAMS, key=lambda t: -t["elo26"])[:6]])
