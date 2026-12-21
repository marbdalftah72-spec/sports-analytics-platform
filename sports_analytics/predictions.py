"""Poisson goal model and match prediction."""
from __future__ import annotations
import math
from .config import DEFAULT_CONFIG
from .validation import require_positive_number

def poisson_pmf(k: int, lam: float) -> float:
    if k < 0: return 0.0
    return math.exp(-lam) * lam**k / math.factorial(k)

def scoreline_matrix(home_xg, away_xg, max_goals=10):
    require_positive_number(home_xg,"home_xg"); require_positive_number(away_xg,"away_xg")
    return [[poisson_pmf(h,home_xg)*poisson_pmf(a,away_xg)
             for a in range(max_goals+1)] for h in range(max_goals+1)]

def predict_from_xg(home_xg, away_xg, config=DEFAULT_CONFIG):
    matrix=scoreline_matrix(home_xg,away_xg,config.max_goals_matrix)
    home_win=draw=away_win=btts=over25=0.0
    best=(0,0,0.0)
    for h,row in enumerate(matrix):
        for a,p in enumerate(row):
            if h>a: home_win+=p
            elif h==a: draw+=p
            else: away_win+=p
            if h>0 and a>0: btts+=p
            if h+a>2: over25+=p
            if p>best[2]: best=(h,a,p)
    total=home_win+draw+away_win
    return {"home_xg":round(home_xg,3),"away_xg":round(away_xg,3),
            "home_win":round(home_win/total,4),"draw":round(draw/total,4),
            "away_win":round(away_win/total,4),"btts":round(btts,4),
            "over_2_5":round(over25,4),"under_2_5":round(1-over25,4),
            "most_likely_score":f"{best[0]}-{best[1]}",
            "most_likely_probability":round(best[2],4)}

def attack_defence_strengths(team_ids, matches, config=DEFAULT_CONFIG):
    """Relative attack/defence vs league average (1.0 = average)."""
    played=[m for m in matches if m.played]
    if not played:
        return {tid:{"attack":1.0,"defence":1.0,"played":0} for tid in team_ids}
    avg=sum(m.total_goals for m in played)/(2*len(played)) or config.league_avg_goals
    stats={tid:{"gf":0,"ga":0,"played":0} for tid in team_ids}
    for m in played:
        if m.home_team_id in stats:
            s=stats[m.home_team_id]; s["gf"]+=m.home_goals; s["ga"]+=m.away_goals; s["played"]+=1
        if m.away_team_id in stats:
            s=stats[m.away_team_id]; s["gf"]+=m.away_goals; s["ga"]+=m.home_goals; s["played"]+=1
    out={}
    for tid,s in stats.items():
        if s["played"]==0:
            out[tid]={"attack":1.0,"defence":1.0,"played":0}
        else:
            out[tid]={"attack":round((s["gf"]/s["played"])/avg,4),
                      "defence":round((s["ga"]/s["played"])/avg,4),
                      "played":s["played"]}
    return out

def predict_match(home_id, away_id, team_ids, matches, config=DEFAULT_CONFIG,
                  home_factor=1.15):
    strengths=attack_defence_strengths(team_ids,matches,config)
    hs=strengths.get(home_id,{"attack":1.0,"defence":1.0})
    aw=strengths.get(away_id,{"attack":1.0,"defence":1.0})
    home_xg=max(0.05, hs["attack"]*aw["defence"]*config.league_avg_goals*home_factor)
    away_xg=max(0.05, aw["attack"]*hs["defence"]*config.league_avg_goals)
    result=predict_from_xg(home_xg,away_xg,config)
    result.update({"home_team_id":home_id,"away_team_id":away_id})
    return result
