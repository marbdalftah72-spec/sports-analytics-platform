"""Team profiles combining standings, form, Elo, players."""
from __future__ import annotations
from .analytics import compute_standings, team_form, home_away_split, clean_sheets, current_streak, unbeaten_run
from .rankings import compute_elo
from .players import team_player_summary
from .predictions import attack_defence_strengths
from .config import DEFAULT_CONFIG

def team_profile(team, all_team_ids, matches, players=(), config=DEFAULT_CONFIG):
    rows=compute_standings(all_team_ids,matches,config)
    position=next((i for i,r in enumerate(rows,1) if r.team_id==team.id),None)
    row=next((r for r in rows if r.team_id==team.id),None)
    ratings,_=compute_elo(all_team_ids,matches,config)
    strengths=attack_defence_strengths(all_team_ids,matches,config)
    streak_type,streak_count=current_streak(team.id,matches)
    return {"team_id":team.id,"name":team.name,"league":team.league,
            "position":position,
            "standing":row.to_dict() if row else None,
            "form_last5":team_form(team.id,matches,5),
            "home_away":home_away_split(team.id,matches,config),
            "clean_sheets":clean_sheets(team.id,matches),
            "streak":{"type":streak_type,"count":streak_count},
            "unbeaten_run":unbeaten_run(team.id,matches),
            "elo":round(ratings.get(team.id,config.elo_start),2),
            "strengths":strengths.get(team.id),
            "squad":team_player_summary(list(players))}

def head_to_head(team_a, team_b, matches):
    games=[m for m in matches if m.played and
           {m.home_team_id,m.away_team_id}=={team_a,team_b}]
    a_wins=b_wins=draws=a_goals=b_goals=0
    for m in games:
        ag=m.home_goals if m.home_team_id==team_a else m.away_goals
        bg=m.away_goals if m.home_team_id==team_a else m.home_goals
        a_goals+=ag; b_goals+=bg
        if ag>bg: a_wins+=1
        elif bg>ag: b_wins+=1
        else: draws+=1
    return {"team_a":team_a,"team_b":team_b,"matches":len(games),
            "a_wins":a_wins,"b_wins":b_wins,"draws":draws,
            "a_goals":a_goals,"b_goals":b_goals}
