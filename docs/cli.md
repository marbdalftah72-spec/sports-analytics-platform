# CLI

Without `--db`, commands run against the built-in demo dataset.

```bash
python -m sports_analytics.cli demo
python -m sports_analytics.cli standings --format text|json|csv|markdown
python -m sports_analytics.cli summary
python -m sports_analytics.cli elo
python -m sports_analytics.cli power-rankings
python -m sports_analytics.cli predict --home ARS --away CHE
python -m sports_analytics.cli predict --home-attack 1.8 --away-attack 1.2
python -m sports_analytics.cli team ARS
python -m sports_analytics.cli leaderboard --metric goals_per90 --limit 5
python -m sports_analytics.cli report
python -m sports_analytics.cli counts
python -m sports_analytics.cli --db data.json standings
```

Installed as a package, the entry point is `sports-analytics`.
