# Data model

| Entity | Key fields |
|---|---|
| Team | id, name, league, country, founded, stadium |
| Player | id, name, team_id, position (GK/DF/MF/FW), age, minutes, goals, assists, shots, shots_on_target, passes, passes_completed, tackles, yellow_cards, red_cards |
| Match | id, home_team_id, away_team_id, home_goals, away_goals, date (ISO), league, season, played, home_shots, away_shots, home_possession |
| MatchEvent | id, match_id, team_id, type, minute (0-130), player_id, detail |
| Season | id, name, league, start_date, end_date, team_ids |

Validation rules: non-empty ids/names; non-negative counting stats;
`passes_completed <= passes`; `shots_on_target <= shots`; home != away;
possession in [0,100]; ISO dates; season end >= start. Referential
integrity is enforced by the repository. Persistence is a single JSON
document `{teams:[...], players:[...], matches:[...], events:[...],
seasons:[...]}` written atomically.
