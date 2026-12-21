# Sports Analytics Platform

A runnable, standard-library-only Python platform for sports data:
teams, players, matches, events, standings, Elo ratings, Poisson
predictions, player per-90 metrics, power rankings, reporting, import /
export, JSON persistence, a CLI, and an API-like facade suitable for
embedding behind any web framework.

## Features

- **Domain models** — `Team`, `Player`, `Match`, `MatchEvent`, `Season`
  as validated dataclasses with dict round-tripping.
- **Validation** — strict field checks with typed exceptions.
- **Storage & repository** — in-memory store plus atomic JSON file
  persistence (write-temp-then-rename).
- **Analytics** — league standings (points, goal difference, goals for,
  head-to-head-ready ordering), recent form, home/away splits, streaks.
- **Ratings** — Elo with home advantage and margin-of-victory scaling;
  power rankings blending Elo, form and goal difference.
- **Predictions** — Poisson goal model: scoreline matrix, 1X2
  probabilities, over/under, both-teams-to-score.
- **Players** — per-90 rates, composite rating, leaderboards with
  minimum-minutes filters.
- **Statistics** — mean, median, variance, stdev, percentiles, z-scores,
  Pearson correlation, rolling averages, normalisation.
- **Events** — event stream aggregation: goals by minute bucket,
  cards, substitutions, momentum windows.
- **Reporting** — Markdown, plain-text and HTML reports.
- **Import / export** — CSV and JSON for teams, players and matches.
- **CLI** — `python -m sports_analytics.cli ...`
- **API facade** — `SportsAnalyticsAPI` with dict-in / dict-out methods
  mirroring REST resources (no server required).

## Quick start

```bash
cd project97-sports-analytics-platform
python -m sports_analytics.cli demo
python -m sports_analytics.cli standings --demo
python -m sports_analytics.cli predict --home-attack 1.8 --away-attack 1.2
python -m unittest discover -s tests -v
```

```python
from sports_analytics import SportsAnalyticsAPI
api = SportsAnalyticsAPI()
api.create_team({"id": "ARS", "name": "Arsenal", "league": "Premier League"})
api.create_team({"id": "CHE", "name": "Chelsea", "league": "Premier League"})
api.record_match({"id": "m1", "home_team_id": "ARS", "away_team_id": "CHE",
                  "home_goals": 2, "away_goals": 1, "date": "2026-08-15"})
print(api.standings())
print(api.predict_match("ARS", "CHE"))
```

## Layout

```
sports_analytics/   package (23 modules)
tests/              unittest suite (97 tests)
docs/               architecture, API, CLI, analytics, data model
examples/           runnable demo script
```

## Requirements

Python 3.10+. No third-party dependencies.

## License

MIT — see `LICENSE`.


---

## 🖼️ Project Snapshot

![Sports Analytics Platform cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Sports%20Analytics&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Sports Analytics Platform repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=sports-analytics-platform&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
