"""Command-line interface: python -m sports_analytics.cli <command>"""
from __future__ import annotations
import argparse, json, sys
from .api import SportsAnalyticsAPI
from .seed import build_demo_repository
from .reporting import standings_text, prediction_text
from .analytics import compute_standings

def _api(args):
    if getattr(args,"demo",False) or not getattr(args,"db",None):
        return SportsAnalyticsAPI(repository=build_demo_repository())
    return SportsAnalyticsAPI(db_path=args.db)

def build_parser():
    p=argparse.ArgumentParser(prog="sports-analytics",
                              description="Sports Analytics Platform CLI")
    p.add_argument("--db",help="JSON database path (omit for demo data)")
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("demo",help="print demo standings, summary, prediction")
    s=sub.add_parser("standings"); s.add_argument("--demo",action="store_true")
    s.add_argument("--format",choices=["text","json","csv","markdown"],default="text")
    sub.add_parser("summary")
    sub.add_parser("elo")
    sub.add_parser("power-rankings")
    pr=sub.add_parser("predict")
    pr.add_argument("--home",default="ARS"); pr.add_argument("--away",default="CHE")
    pr.add_argument("--home-attack",type=float,help="home xG (overrides teams)")
    pr.add_argument("--away-attack",type=float,help="away xG")
    t=sub.add_parser("team"); t.add_argument("team_id")
    lb=sub.add_parser("leaderboard"); lb.add_argument("--metric",default="goals")
    lb.add_argument("--limit",type=int,default=10)
    sub.add_parser("report")
    sub.add_parser("counts")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    api=_api(args)
    cmd=args.command
    if cmd=="demo":
        names={t["id"]:t["name"] for t in api.list_teams()}
        rows=compute_standings([t["id"] for t in api.list_teams()],
                               api.repo.list_matches())
        print(standings_text(rows,names)); print()
        print(json.dumps(api.summary(),indent=2)); print()
        print(prediction_text(api.predict_match("ARS","CHE")))
    elif cmd=="standings":
        if args.format=="json": print(json.dumps(api.standings(),indent=2))
        elif args.format=="csv": print(api.export_standings_csv(),end="")
        elif args.format=="markdown": print(api.report_markdown())
        else:
            names={t["id"]:t["name"] for t in api.list_teams()}
            print(standings_text(compute_standings(
                [t["id"] for t in api.list_teams()],api.repo.list_matches()),names))
    elif cmd=="summary": print(json.dumps(api.summary(),indent=2))
    elif cmd=="elo": print(json.dumps(api.elo_ratings(),indent=2))
    elif cmd=="power-rankings": print(json.dumps(api.power_rankings(),indent=2))
    elif cmd=="predict":
        if args.home_attack is not None and args.away_attack is not None:
            print(json.dumps(api.predict_from_xg(args.home_attack,args.away_attack),indent=2))
        else:
            pred=api.predict_match(args.home,args.away)
            print(prediction_text(pred)); print(json.dumps(pred,indent=2))
    elif cmd=="team": print(json.dumps(api.team_profile(args.team_id),indent=2,default=str))
    elif cmd=="leaderboard":
        print(json.dumps(api.player_leaderboard(args.metric,args.limit),indent=2))
    elif cmd=="report": print(api.report_markdown())
    elif cmd=="counts": print(json.dumps(api.counts(),indent=2))
    return 0

if __name__=="__main__":
    sys.exit(main())
