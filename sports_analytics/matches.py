"""Match-level analysis."""
from __future__ import annotations

def match_summary(match, home_name="", away_name=""):
    return {"match_id":match.id,"date":match.date,
            "home_team_id":match.home_team_id,"away_team_id":match.away_team_id,
            "home_name":home_name or match.home_team_id,
            "away_name":away_name or match.away_team_id,
            "score":f"{match.home_goals}-{match.away_goals}",
            "result":match.result,"total_goals":match.total_goals,
            "btts":match.home_goals>0 and match.away_goals>0,
            "over_2_5":match.total_goals>2,
            "clean_sheet_home":match.away_goals==0,
            "clean_sheet_away":match.home_goals==0,
            "home_shots":match.home_shots,"away_shots":match.away_shots,
            "home_possession":match.home_possession,
            "away_possession":round(100-match.home_possession,2),
            "shot_conversion_home":round(match.home_goals/match.home_shots,4) if match.home_shots else 0.0,
            "shot_conversion_away":round(match.away_goals/match.away_shots,4) if match.away_shots else 0.0}

def biggest_wins(matches, limit=5):
    played=[m for m in matches if m.played]
    return sorted(played,key=lambda m:(-abs(m.goal_difference_home),-m.total_goals))[:limit]

def highest_scoring(matches, limit=5):
    return sorted([m for m in matches if m.played],
                  key=lambda m:(-m.total_goals,m.date))[:limit]

def fixtures_by_date(matches):
    out={}
    for m in sorted(matches,key=lambda m:(m.date,m.id)):
        out.setdefault(m.date,[]).append(m.id)
    return out

def upcoming(matches, after_date=None):
    return [m for m in sorted(matches,key=lambda m:m.date)
            if not m.played and (after_date is None or m.date>=after_date)]
