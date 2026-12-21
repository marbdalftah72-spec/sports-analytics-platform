# Analytics methods

## Standings
3 points for a win, 1 for a draw (configurable). Ordering: points, goal
difference, goals for, then team id (deterministic).

## Elo
Start 1500, K=32, +60 home advantage in the expectation only. K scales
with margin of victory: `K * (1 + 0.25 * max(0, margin-1))`. Ratings are
zero-sum per match and replayed chronologically.

## Power rankings
`score = (elo-1500)/10 + 1.5 * form_points_last5 + 0.5 * goal_difference`.

## Poisson prediction
Attack/defence strengths are goals-for/against per match relative to the
league average. Expected goals:
`home_xg = home_attack * away_defence * league_avg * 1.15`,
`away_xg = away_attack * home_defence * league_avg`.
The full scoreline matrix (0..10 each) yields 1X2, BTTS, over/under 2.5
and the most likely score. Probabilities are renormalised over the matrix.

## Player metrics
Per-90 rates, shot accuracy, conversion, pass accuracy, and a 0-10
composite rating blending contributions/90, pass accuracy, tackles/90
and discipline. Leaderboards filter by minimum minutes (default 450).

## Events
Goals by 15-minute bucket, discipline points (yellow=1, red=3),
momentum windows, late goals (after 75').
