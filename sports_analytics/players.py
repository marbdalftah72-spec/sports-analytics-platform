"""Player metrics: per-90, composite rating, leaderboards."""
from __future__ import annotations
from .config import DEFAULT_CONFIG

def per90(value, minutes):
    return round(value*90.0/minutes,4) if minutes else 0.0

def player_metrics(player):
    m=player.minutes
    return {"player_id":player.id,"name":player.name,"team_id":player.team_id,
            "position":player.position,"minutes":m,
            "goals":player.goals,"assists":player.assists,
            "goal_contributions":player.goal_contributions,
            "goals_per90":per90(player.goals,m),
            "assists_per90":per90(player.assists,m),
            "contributions_per90":per90(player.goal_contributions,m),
            "shots_per90":per90(player.shots,m),
            "shot_accuracy":round(player.shots_on_target/player.shots,4) if player.shots else 0.0,
            "conversion":round(player.goals/player.shots,4) if player.shots else 0.0,
            "pass_accuracy":round(player.passes_completed/player.passes,4) if player.passes else 0.0,
            "tackles_per90":per90(player.tackles,m),
            "cards":player.yellow_cards+2*player.red_cards}

def composite_rating(player):
    """0-10 heuristic rating from per-90 output, accuracy, discipline."""
    met=player_metrics(player)
    score=6.0
    score+=min(2.0, met["contributions_per90"]*1.2)
    score+=met["pass_accuracy"]*0.8
    score+=min(0.6, met["tackles_per90"]*0.15)
    score-=player.yellow_cards*0.05+player.red_cards*0.3
    if player.minutes==0: return 0.0
    return round(max(0.0,min(10.0,score)),3)

def leaderboard(players, metric="goals", limit=10, config=DEFAULT_CONFIG,
                min_minutes=None):
    threshold=config.min_minutes_leaderboard if min_minutes is None else min_minutes
    rows=[player_metrics(p) for p in players if p.minutes>=threshold]
    if rows and metric not in rows[0]:
        raise ValueError(f"unknown metric {metric}")
    rows.sort(key=lambda r:(-r[metric],r["name"]))
    return rows[:limit]

def team_player_summary(players):
    if not players:
        return {"players":0,"goals":0,"assists":0,"minutes":0,"avg_rating":0.0}
    return {"players":len(players),"goals":sum(p.goals for p in players),
            "assists":sum(p.assists for p in players),
            "minutes":sum(p.minutes for p in players),
            "avg_rating":round(sum(composite_rating(p) for p in players)/len(players),3),
            "top_scorer":max(players,key=lambda p:p.goals).name}
