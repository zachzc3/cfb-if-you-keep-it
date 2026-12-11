# College Football If You Keep It

What-if scenarios for college football: realignment, independence and new playoff formats, each simulated with real Elo ratings.

Open `index.html` in a browser. It has no build step and needs no server.

## Scenarios

- **Everyone's Independent** (live, `#independent`). All 68 power programs (the 2026 SEC, Big Ten, Big 12 and ACC, plus Notre Dame) are independent in football; their conferences keep every other sport. Every season is 12 games over 14 Saturdays (Week 0 to Week 13): one opener in Weeks 0-2, one home game against a Group of Six team and ten more games, with two byes and no FCS games.
  - **Scenario setup** (top of Overview, saved in the browser). Every change rebuilds the 2027 schedule in the page and re-simulates:
    - **Scheduling model:** *Swiss Weeks* (7 fixed games, protected rivals then nearby teams, plus 3 Swiss Weeks in November paired by record), *Strength + Swiss* (fixed games against teams of similar strength instead of neighbors), *Fixed regional* (all 10 fixed, no Swiss) or *Full Swiss* (only rivals fixed; every other game paired by record two weeks out).
    - **Bowl games:** in season (19 bowls in Weeks 1-2 by last season's ranking, NFL-stadium bowls on Labor Day weekend; everyone else plays an on-campus Challenge Game), a spring exhibition weekend that doesn't count, or off (playoff only). Fenway, Pinstripe and Rate are retired (baseball stadiums in September).
    - **Kickoff and special games:** Presidents Cup (#1 vs #2), Ireland Classic, Union Jack Classic (London) and Aflac Kickoff on by default; Vegas Kickoff Classic, Texas Kickoff and Duke's Mayo Classic optional.
    - **Playoff field:** any size from 2 to 64; when it isn't a power of two the top seeds get byes. Campus rounds first, quarterfinals at the Cotton, Orange, Fiesta and Peach, semifinals at the Rose and Sugar. The site warns when the title game runs past the Protect College Sports Act's January 8 target.
    - **Protect Army-Navy weekend:** keeps Saturday, Dec 11 free of playoff games (later rounds move back a week).
    - **Protected rivals:** up to 0-4 per team. The Rivals tab protects or unprotects any rivalry and adds your own; your picks go first, then each team's strongest defaults (75 pairs by default; every iconic rivalry is protected). The Game and the Iron Bowl are always pulled into rivalry week (Week 13).
  - **How schedules are built:** fixed games are filled cheapest-first (distance or strength) and repaired so every team gets exactly its count, then given weeks with an edge coloring (Misra-Gries) so no team plays twice in a week; Kempe-chain swaps pull the biggest rivalries into Week 13. Swiss games are paired during the simulation from the standings two weeks earlier.
  - **Rankings:** the Independent Power Rating is Elo that moves after every game. The Playoff Index averages a team's power-rating rank and its record rank.
  - Tabs: Overview, Season (week by week, Swiss pairings with the records they were paired on, spring bowls, final ranking), Bracket, Odds (1,000 seasons with the current settings), Schedules, Rivals, Teams.
- **Coming:** the 24-team Big Ten in pods, a no-divisions Big Ten with 0-3 protected rivals, an 80-team realignment in eight conferences, an NFL-style 80-team version, and a 2032 projection under the Protect College Sports Act.

## Data

Team names, colors, logos, home stadiums, 2026 conferences and Elo come from the [Cross-Era College Football Simulator](https://github.com/zachzc3/cfb-cross-era-sim) (CollegeFootballData.com). Build the scenario file from a local copy of that repo (needs PuLP: `pip install pulp`):

```
python scripts/build_independent.py ../cfb-cross-era-sim .
```

It writes `data/independent.js` (teams, default protected rivals, sites, bowls and the fitted game model) and copies the 68 teams' logos into `logos/`. Schedules are built in the browser.

## How the simulation works

- **Ratings:** each team starts 2027 at its end-of-2026 Elo pulled a third of the way back to 1500 (the Cross-Era Simulator's offseason regression).
- **Games:** the spread is (Elo gap + 50 for home field) / 13.5 points, and the result is drawn from a normal distribution around it with a spread of 16.6 points. Both numbers are fitted by the build script to 7,987 real home games from 2015-2025: the Elo-to-points slope from margins, the spread from who won (blowouts would otherwise make favorites lose too often).
- **Group of Six opponents** are rated (1333 Elo) so that power teams win those home games 87% of the time, as they did in 2015-2025.
- Elo updates after every simulated game (K = 30, with a margin-of-victory multiplier), so form carries through the season and into the Swiss pairings.

## Caveat

Scenarios are hypothetical. The 2026 playoff hasn't finished, so openers and bowls use end-of-2026 Elo order as a stand-in for the final ranking, and the Presidents Cup pairing is a placeholder for the real champion and runner-up.
