"""Elo ratings and power rankings."""
from __future__ import annotations
import math
from .config import DEFAULT_CONFIG
from .analytics import compute_standings, team_form, form_points

def expected_score(rating_a, rating_b):
    return 1.0/(1.0+10**((rating_b-rating_a)/400.0))

def elo_update(home_rating, away_rating, home_goals, away_goals, config=DEFAULT_CONFIG):
    """Return (new_home, new_away); margin-of-victory scaled K."""
    exp_home=expected_score(home_rating+config.home_advantage_elo, away_rating)
    actual=1.0 if home_goals>away_goals else 0.5 if home_goals==away_goals else 0.0
    margin=abs(home_goals-away_goals)
    k=config.elo_k*(1.0+0.25*max(0,margin-1))  # bigger wins move more
    delta=k*(actual-exp_home)
    return home_rating+delta, away_rating-delta

def compute_elo(team_ids, matches, config=DEFAULT_CONFIG):
    ratings={tid: config.elo_start for tid in team_ids}
    history={tid: [config.elo_start] for tid in team_ids}
    for m in sorted([m for m in matches if m.played], key=lambda m:(m.date,m.id)):
        if m.home_team_id not in ratings or m.away_team_id not in ratings: continue
        nh,na=elo_update(ratings[m.home_team_id],ratings[m.away_team_id],
                         m.home_goals,m.away_goals,config)
        ratings[m.home_team_id],ratings[m.away_team_id]=nh,na
        history[m.home_team_id].append(nh); history[m.away_team_id].append(na)
    return ratings, history

def power_rankings(team_ids, matches, config=DEFAULT_CONFIG):
    ratings,_=compute_elo(team_ids,matches,config)
    rows={r.team_id:r for r in compute_standings(team_ids,matches,config)}
    out=[]
    for tid in team_ids:
        form=form_points(team_form(tid,matches,5),config)
        gd=rows[tid].goal_difference if tid in rows else 0
        score=(ratings[tid]-config.elo_start)/10.0 + form*1.5 + gd*0.5
        out.append({"team_id":tid,"elo":round(ratings[tid],2),
                    "form_points_last5":form,"goal_difference":gd,
                    "power_score":round(score,3)})
    out.sort(key=lambda d:-d["power_score"])
    for i,row in enumerate(out,1): row["rank"]=i
    return out
