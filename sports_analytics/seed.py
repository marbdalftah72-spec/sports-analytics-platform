"""Deterministic demo dataset (fictionalised round-robin results)."""
from __future__ import annotations
from .models import Team, Player, Match, MatchEvent
from .repository import Repository

TEAMS=[("ARS","Arsenal"),("CHE","Chelsea"),("LIV","Liverpool"),
       ("MCI","Man City"),("NEW","Newcastle"),("TOT","Tottenham")]
# (home, away, hg, ag) single round robin, 15 matches
RESULTS=[("ARS","CHE",2,1),("LIV","MCI",1,1),("NEW","TOT",0,2),
         ("ARS","LIV",3,1),("CHE","NEW",2,0),("MCI","TOT",4,1),
         ("ARS","MCI",1,2),("CHE","TOT",1,1),("LIV","NEW",3,0),
         ("ARS","NEW",2,0),("CHE","MCI",0,3),("LIV","TOT",2,2),
         ("ARS","TOT",3,2),("CHE","LIV",1,2),("MCI","NEW",2,1)]

def build_demo_repository() -> Repository:
    repo=Repository()
    for tid,name in TEAMS:
        repo.add_team(Team(id=tid,name=name,league="Premier League",country="England"))
    for i,(h,a,hg,ag) in enumerate(RESULTS,1):
        repo.add_match(Match(id=f"m{i}",home_team_id=h,away_team_id=a,
                             home_goals=hg,away_goals=ag,
                             date=f"2026-08-{min(i,28):02d}",
                             league="Premier League",season="2026-27",
                             home_shots=8+hg*2,away_shots=6+ag*2,
                             home_possession=45+((i*7)%20)))
    players=[("p1","Bukayo Saka","ARS","FW",810,6,4),("p2","Cole Palmer","CHE","MF",900,5,5),
             ("p3","Mohamed Salah","LIV","FW",900,7,3),("p4","Erling Haaland","MCI","FW",855,9,1),
             ("p5","Alexander Isak","NEW","FW",720,4,2),("p6","Son Heung-min","TOT","FW",840,5,3),
             ("p7","Declan Rice","ARS","MF",900,1,2),("p8","Rodri","MCI","MF",630,1,1)]
    for pid,name,tid,pos,mins,g,a in players:
        repo.add_player(Player(id=pid,name=name,team_id=tid,position=pos,minutes=mins,
                               goals=g,assists=a,shots=g*3+5,shots_on_target=g+3,
                               passes=400,passes_completed=340,tackles=12))
    repo.add_event(MatchEvent(id="e1",match_id="m1",team_id="ARS",type="goal",minute=23,player_id="p1"))
    repo.add_event(MatchEvent(id="e2",match_id="m1",team_id="CHE",type="goal",minute=67,player_id="p2"))
    repo.add_event(MatchEvent(id="e3",match_id="m1",team_id="ARS",type="goal",minute=88,player_id="p1"))
    repo.add_event(MatchEvent(id="e4",match_id="m1",team_id="CHE",type="yellow_card",minute=54))
    return repo
