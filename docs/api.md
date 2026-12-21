# API facade

```python
from sports_analytics import SportsAnalyticsAPI
api = SportsAnalyticsAPI()                 # in-memory
api = SportsAnalyticsAPI(db_path="data.json")  # JSON persistence
```

CRUD: `create_team`, `get_team`, `list_teams`, `delete_team`,
`create_player`, `get_player` (includes metrics + rating), `list_players`,
`record_match`, `get_match`, `list_matches`, `record_event`, `create_season`.

Analytics: `standings()` (position, form included), `summary()`,
`elo_ratings()`, `power_rankings()`, `predict_match(home, away)`,
`predict_from_xg(h, a)`, `team_profile(id)`, `head_to_head(a, b)`,
`player_leaderboard(metric, limit, min_minutes)`, `event_analysis(match_id)`.

IO: `report_markdown()`, `report_html()`, `export_standings_csv()`,
`export_teams_csv()`, `import_teams_csv(text)`, `import_matches_csv(text)`,
`import_players_csv(text)`, `save()`, `counts()`.

REST-style dispatcher (returns `(status, body)`; 201 create, 400 validation,
404 missing/unknown route, 409 duplicate):

```python
api.handle("POST", "/teams", {"id": "ARS", "name": "Arsenal"})
api.handle("GET", "/standings")
api.handle("POST", "/predict", {"home_team_id": "ARS", "away_team_id": "CHE"})
api.handle("GET", "/teams/ARS/profile")
```
