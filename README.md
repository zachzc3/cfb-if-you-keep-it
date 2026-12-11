# College Football If You Keep It

What-if scenarios for college football: realignment, independence and new playoff formats, each simulated with real Elo ratings.

Open `index.html` in a browser. It has no build step and needs no server.

## Scenarios

- **Everyone's Independent** (live, `#independent`). All 68 power programs (the 2026 SEC, Big Ten, Big 12 and ACC, plus Notre Dame) are independent in football; their conferences keep every other sport. By default every season is 12 games over 14 Saturdays (Week 0 to Week 13): one opener in Weeks 0-2, one home game against a Group of Six team and ten more power games, with two byes and no FCS games.
  - **Scenario setup** (top of Overview, saved in the browser). Every change rebuilds the 2027 schedule in the page and re-simulates:
    - **Games per team** (11-14), **power opponents** (how many of them must be power teams) and **FCS games** (eliminated, or one per team). The rest are Group of Six games (up to 3). Group of Six and FCS games are home games against the closest school, in-state first (Ohio State hosts Ohio and Youngstown State; Oregon hosts Oregon State and Portland State), and each school visits only a couple of power teams. A 14-game season adds Aug 21 as Week 0 so everyone keeps a bye.
    - **Scheduling model:** *Swiss Weeks* (7 fixed games, protected rivals then nearby teams, plus 3 Swiss Weeks in November paired by record), *Strength + Swiss* (fixed games against teams of similar strength instead of neighbors), *Fixed regional* (all 10 fixed, no Swiss) or *Full Swiss* (only rivals fixed; every other game paired by record two weeks out).
    - **Bowl games:** in season (19 bowls in Weeks 1-2 by last season's ranking, NFL-stadium bowls on Labor Day weekend; everyone else plays an on-campus Challenge Game), a spring exhibition weekend that doesn't count, or off (playoff only). Fenway, Pinstripe and Rate are retired (baseball stadiums in September).
    - **Kickoff and special games:** Presidents Cup (last season's champion vs runner-up; it opens the season on its own on the Thursday before the first Saturday, like a Community Shield), Ireland Classic, Union Jack Classic (London) and Aflac Kickoff on by default; Vegas Kickoff Classic, Texas Kickoff and Duke's Mayo Classic optional.
    - **Playoff field:** any size from 2 to 64; when it isn't a power of two the top seeds get byes. Campus rounds first, quarterfinals at the Cotton, Orange, Fiesta and Peach, semifinals at the Rose and Sugar. The site warns when the title game runs past the Protect College Sports Act's January 8 target.
    - **Protect Army-Navy weekend:** keeps Saturday, Dec 11 free of playoff games (later rounds move back a week).
    - **Protected rivals:** up to 0-4 per team. The Rivals tab protects or unprotects any rivalry and adds your own; your picks go first, then each team's most intense rivalries. Intensity is the KnowRivalry fan survey's rivalry points (0-200, as on the Cross-Era Simulator's Rivalries page); the default 70 pairs maximize it with up to 3 per team, and every rivalry with 100+ points is protected. The tab also shows each rivalry's all-time series from the simulator's game data. *Pick by team* looks up one team, shows its protected slots and every rivalry it has, and says when a pick bumps another rivalry or can't fit (the other team's slots are all your picks, or the schedule has no room). The Game and the Iron Bowl are always pulled into rivalry week (Week 13).
  - **How schedules are built:** fixed games are filled cheapest-first (distance or strength) and repaired so every team gets exactly its count, then given weeks with an edge coloring (Misra-Gries) so no team plays twice in a week; Kempe-chain swaps pull the biggest rivalries into Week 13. Swiss games are paired during the simulation from the standings two weeks earlier.
  - **Rankings:** the Independent Power Rating is Elo that moves after every game. The Playoff Index averages a team's power-rating rank and its record rank.
  - **Teams tab:** drop power teams (they become Group of Six opponents) or add Group of Six teams to the field. The field must be even and at least as big as the playoff. Rivalries like the Civil War, Apple Cup and Army-Navy come back when both teams are in.
  - Tabs: Overview, Teams, Season (week by week, Swiss pairings with the records they were paired on, spring bowls, final ranking), Bracket, Bowls, Odds (1,000 seasons with the current settings), Schedules, Rivals.
- **Mega Conferences** (live, `#mega`). The 68 power programs in two to eight conferences you build on a board of team marbles (the Cross-Era Simulator's realignment-lab look). "Start over" grows the biggest 2026 conferences into 2, 3 (the default: 23, 23 and 22 teams) or 4 conferences, nearest teams first; then drag marbles between conferences and divisions, or tap one and tap "Move here". Conferences, divisions and pods can be renamed (tap the name; a pencil marks it), and conferences added and removed (their teams go to the nearest one). Custom names show on the map, standings and schedules. Saved in the browser.
  - **Divisions:** none, 2 divisions (east and west) or 4 geographic pods (quadrants), drawn by geography and editable by dragging. You play everyone in your division or pod when it fits in the conference schedule; otherwise division games rotate.
  - **Conference games** (8 up to the full season, 12 or 13), **games per team** (12 or 13), **FCS** (none or one local). **Non-conference power games** can be turned off: no non-conference rivals or challenges, just conference games plus Group of Six (and FCS) games in the open dates.
  - **Pod bracket:** with 4 pods, the four pod winners can play a title-game bracket: semifinals at the higher seed Dec 4, the final Dec 11 at a neutral site (the playoff's opening rounds shift a week for 24 and 32 teams). Semifinals are seeded 1 vs 4 and 2 vs 3 by conference record, or fixed pod pairings so the same pods meet every year. Standings show each conference's mini bracket. **No champion** turns off title games and conference champions altogether (no automatic bids).
  - **Conference brackets:** each conference gets an equal share of the playoff and plays itself down to one before meeting the others. Two conferences split the bracket in half (like AFC vs NFC); four get a quarter each; three get a quarter each plus an at-large quarter of the best teams left, with the strongest quarter meeting the weakest in the semifinals.
  - **Bracket:** the playoff draws as a classic two-sided bracket like Everyone's Independent, with a By round list as the other view. Open dates are home games against the nearest Group of Six (and FCS) schools.
  - **Protected rivals:** 0-3 per team from other divisions or pods (or anywhere in the conference with no divisions), plus 0-2 non-conference rivals per team (Georgia-Georgia Tech, Clemson-South Carolina, Iowa-Iowa State when they're split up). Picked by KnowRivalry intensity; the Rivals tab protects or drops any rivalry and adds your own. A non-conference rival with no open date sits out (with a warning).
  - **Agreements:** conference challenges, each its own Saturday or two: every team in one conference plays one from the other, paired by last season's finish, by distance or by random draw.
  - **Season:** 14 Saturdays from Aug 28. Challenge Saturdays and rivalry week (Nov 27, each team's biggest scheduled rivalry) are fixed; the rest is edge-colored so nobody plays twice in a week, non-conference-heavy weeks first. Title games Dec 4 (division or pod winners, top two, or none), then a 4-32-team playoff with optional automatic bids for conference champions (seeded by ranking or champions first).
  - **Field:** drag a marble into the trash to drop a team (a dropped power team becomes a Group of Six-style opponent), or drag one in from the side list (dropped power teams and every Group of Six team, by 2026 conference). The field can't go below 16. When every Group of Six school is busy in a week, an FCS school fills in.
  - **Map:** every team on a US map, colored by conference and division or pod (each pod turns the conference's color), with each group's area outlined. The map is `data/usmap.js`, the lower 48 pre-projected (Albers) from the Cross-Era Simulator's `states.json` by `scripts/build_usmap.py`, and loads only when the Conferences tab opens.
  - Tabs: Overview, Conferences, Rivals, Agreements, Season, Standings, Bracket, Schedules.
- **Coming:** a no-divisions Big Ten with 0-3 protected rivals, an 80-team realignment in eight conferences, an NFL-style 80-team version, and a 2032 projection under the Protect College Sports Act.

## Data

Team names, colors, logos, home stadiums, 2026 conferences and Elo come from the [Cross-Era College Football Simulator](https://github.com/zachzc3/cfb-cross-era-sim) (CollegeFootballData.com). Build the scenario file from a local copy of that repo (needs PuLP: `pip install pulp`):

```
python scripts/build_independent.py ../cfb-cross-era-sim .
```

It writes `data/independent.js` (teams, default protected rivals, sites, bowls and the fitted game model) plus the Group of Six teams and FCS schools, and copies their logos into `logos/`. Schedules are built in the browser.

## How the simulation works

- **Ratings:** each team starts 2027 at its end-of-2026 Elo pulled a third of the way back to 1500 (the Cross-Era Simulator's offseason regression).
- **Games:** the spread is (Elo gap + 50 for home field) / 13.5 points, and the result is drawn from a normal distribution around it with a spread of 16.6 points. Both numbers are fitted by the build script to 7,987 real home games from 2015-2025: the Elo-to-points slope from margins, the spread from who won (blowouts would otherwise make favorites lose too often).
- **Group of Six teams** keep their own end-of-2026 Elo (regressed), lowered by one amount so power teams win those home games 87% of the time, as they did in 2015-2025. **FCS opponents** share one rating set the same way (power teams won 95.6% of 528 such home games).
- Elo updates after every simulated game (K = 30, with a margin-of-victory multiplier), so form carries through the season and into the Swiss pairings.

## Caveat

Scenarios are hypothetical. The 2026 playoff hasn't finished, so openers and bowls use end-of-2026 Elo order as a stand-in for the final ranking, and the Presidents Cup pairing is a placeholder for the real champion and runner-up.
