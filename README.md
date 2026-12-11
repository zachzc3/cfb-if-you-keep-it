# College Football If You Keep It

What-if scenarios for college football: realignment, independence and new playoff formats, each simulated with real Elo ratings.

Open `index.html` in a browser. It has no build step and needs no server.

## Scenarios

- **Everyone's Independent** (live, `#independent`). All 68 power programs (the 2026 SEC, Big Ten, Big 12 and ACC, plus Notre Dame) are independent in football; their conferences keep every other sport.
  - 12 games over 14 Saturdays (Week 0 to Week 13): one opener, one home game against a Group of Six team, seven fixed games and three Swiss Weeks. No FCS games.
  - **Opener (Weeks 0-2):** matched by last season's ranking. #1 vs #2 in the Presidents Cup (DC area), then the Ireland Classic, a London game and the Aflac Kickoff, then 19 bowls in order of prestige, with NFL-stadium bowls on Labor Day weekend before the NFL starts. Teams ranked 47-68 play on-campus Challenge Games. Fenway, Pinstripe and Rate are retired (baseball stadiums in September).
  - **Fixed games (Weeks 3-9 and 13):** up to three protected heritage rivals, real rivalries only (75 pairs; every iconic rivalry is protected), then regional games against nearby teams of similar strength. Week 13 is rivalry week, with The Game and the Iron Bowl locked there.
  - **Swiss Weeks (10-12):** each team's home or away slot is set before the season; opponents are paired two weeks out from the standings (same record, then closest rating, then shortest trip, never a rematch) with a min-cost assignment.
  - **Rankings:** the Independent Power Rating is Elo that moves after every game. The Playoff Index averages a team's power-rating rank and its record rank.
  - **Playoff: 24 teams,** no automatic bids. Seeds 1-8 get byes. First round Dec 4 on campus (9 vs 24 ... 16 vs 17), second round Dec 11 at seeds 1-8, quarterfinals Dec 18 at the Cotton, Orange, Fiesta and Peach, semifinals Jan 1 at the Rose and Sugar, title Jan 8 (the Protect College Sports Act's end date).
  - Tabs: Overview, Season (week by week, Swiss pairings with the records they were paired on, final ranking), Bracket, Odds (1,000 seasons), Schedules, Rivals, Teams.
- **Coming:** the 24-team Big Ten in pods, a no-divisions Big Ten with 0-3 protected rivals, an 80-team realignment in eight conferences, an NFL-style 80-team version, and a 2032 projection under the Protect College Sports Act.

## Data

Team names, colors, logos, home stadiums, 2026 conferences and Elo come from the [Cross-Era College Football Simulator](https://github.com/zachzc3/cfb-cross-era-sim) (CollegeFootballData.com). Build the scenario file from a local copy of that repo (needs PuLP: `pip install pulp`):

```
python scripts/build_independent.py ../cfb-cross-era-sim .
```

It writes `data/independent.js` and copies the 68 teams' logos into `logos/`.

## How the simulation works

- **Ratings:** each team starts 2027 at its end-of-2026 Elo pulled a third of the way back to 1500 (the Cross-Era Simulator's offseason regression).
- **Games:** the spread is (Elo gap + 50 for home field) / 13.5 points, and the result is drawn from a normal distribution around it with a spread of 16.6 points. Both numbers are fitted by the build script to 7,987 real home games from 2015-2025: the Elo-to-points slope from margins, the spread from who won (blowouts would otherwise make favorites lose too often).
- **Group of Six opponents** are rated (1333 Elo) so that power teams win those home games 87% of the time, as they did in 2015-2025.
- Elo updates after every simulated game (K = 30, with a margin-of-victory multiplier), so form carries through the season and into the Swiss pairings.

## Caveat

Scenarios are hypothetical. The 2026 playoff hasn't finished, so openers use end-of-2026 Elo order as a stand-in for the final ranking, and the Presidents Cup pairing is a placeholder for the real champion and runner-up.
