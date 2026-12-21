import unittest, io, json
from contextlib import redirect_stdout
from sports_analytics.models import Player, MatchEvent
from sports_analytics.players import per90, player_metrics, composite_rating, leaderboard, team_player_summary
from sports_analytics.events import bucket_for, event_counts, goals_by_bucket, discipline, momentum_windows, late_goals
from sports_analytics.matches import match_summary, biggest_wins, highest_scoring, fixtures_by_date, upcoming
from sports_analytics.seed import build_demo_repository
from sports_analytics.reporting import standings_markdown, standings_text, prediction_text
from sports_analytics.analytics import compute_standings
from sports_analytics.exporters import rows_to_csv, to_json
from sports_analytics.importers import import_players_csv
from sports_analytics.cli import main

def mkplayer(**kw):
    base=dict(id="p",name="Pro",team_id="A",minutes=900,goals=9,assists=6,
              shots=30,shots_on_target=15,passes=500,passes_completed=450,tackles=18)
    base.update(kw); return Player(**base)

class TestPlayers(unittest.TestCase):
    def test_per90(self):
        self.assertEqual(per90(9,900),0.9); self.assertEqual(per90(5,0),0.0)
    def test_metrics(self):
        m=player_metrics(mkplayer())
        self.assertEqual(m["contributions_per90"],1.5)
        self.assertEqual(m["pass_accuracy"],0.9)
        self.assertEqual(m["conversion"],0.3)
    def test_rating_bounds(self):
        r=composite_rating(mkplayer()); self.assertTrue(0<=r<=10)
        self.assertEqual(composite_rating(mkplayer(minutes=0)),0.0)
    def test_rating_discipline_penalty(self):
        self.assertLess(composite_rating(mkplayer(red_cards=2)),
                        composite_rating(mkplayer()))
    def test_leaderboard_filter(self):
        players=[mkplayer(id="a",goals=10),mkplayer(id="b",name="Bee",goals=20,minutes=100)]
        board=leaderboard(players,"goals",min_minutes=450)
        self.assertEqual([r["player_id"] for r in board],["a"])
    def test_leaderboard_bad_metric(self):
        with self.assertRaises(ValueError): leaderboard([mkplayer()],"nope")
    def test_team_summary(self):
        s=team_player_summary([mkplayer(),mkplayer(id="q",name="Que",goals=2)])
        self.assertEqual((s["players"],s["goals"],s["top_scorer"]),(2,11,"Pro"))
        self.assertEqual(team_player_summary([])["players"],0)

class TestEventsMatches(unittest.TestCase):
    def setUp(self):
        self.repo=build_demo_repository(); self.matches=self.repo.list_matches()
        self.events=self.repo.list_events()
    def test_buckets(self):
        self.assertEqual(bucket_for(10),"0-15"); self.assertEqual(bucket_for(88),"76+")
    def test_event_counts_and_goals(self):
        self.assertEqual(event_counts(self.events)["goal"],3)
        self.assertEqual(sum(goals_by_bucket(self.events).values()),3)
    def test_discipline(self):
        self.assertEqual(discipline(self.events)["CHE"]["points"],1)
    def test_momentum_and_late(self):
        self.assertTrue(momentum_windows(self.events,15))
        self.assertEqual(len(late_goals(self.events)),1)
        self.assertEqual(momentum_windows([],15),{})
    def test_match_summary(self):
        s=match_summary(self.matches[0],"Arsenal","Chelsea")
        self.assertEqual(s["score"],"2-1"); self.assertTrue(s["btts"])
    def test_biggest_and_highest(self):
        self.assertGreaterEqual(abs(biggest_wins(self.matches)[0].goal_difference_home),3)
        self.assertEqual(highest_scoring(self.matches)[0].total_goals,5)
    def test_fixtures_and_upcoming(self):
        self.assertEqual(sum(len(v) for v in fixtures_by_date(self.matches).values()),15)
        self.assertEqual(upcoming(self.matches),[])

class TestReportingIO(unittest.TestCase):
    def setUp(self):
        repo=build_demo_repository()
        self.rows=compute_standings([t.id for t in repo.list_teams()],repo.list_matches())
    def test_markdown_and_text(self):
        self.assertIn("Pts",standings_markdown(self.rows))
        self.assertIn("Team",standings_text(self.rows))
    def test_prediction_text(self):
        text=prediction_text({"home_team_id":"A","away_team_id":"B","home_win":0.5,
            "draw":0.3,"away_win":0.2,"home_xg":1.5,"away_xg":1.0,"most_likely_score":"1-1"})
        self.assertIn("50.0%",text)
    def test_csv_json_export(self):
        self.assertIn("a,b",rows_to_csv([{"a":1,"b":2}]))
        self.assertEqual(json.loads(to_json({"x":1})),{"x":1})
        self.assertEqual(rows_to_csv([]),"")
    def test_import_players_csv(self):
        objs,errors=import_players_csv("id,name,team_id,goals\np1,Pro,A,5\n")
        self.assertEqual((len(objs),errors),(1,[])); self.assertEqual(objs[0].goals,5)

class TestCLI(unittest.TestCase):
    def run_cli(self,argv):
        buf=io.StringIO()
        with redirect_stdout(buf): code=main(argv)
        self.assertEqual(code,0); return buf.getvalue()
    def test_demo(self): self.assertIn("Arsenal",self.run_cli(["demo"]))
    def test_standings_formats(self):
        self.assertIn("Pts",self.run_cli(["standings"]))
        data=json.loads(self.run_cli(["standings","--format","json"]))
        self.assertEqual(len(data),6)
        self.assertIn("team_id",self.run_cli(["standings","--format","csv"]))
    def test_predict_xg(self):
        data=json.loads(self.run_cli(["predict","--home-attack","1.8","--away-attack","1.2"]))
        self.assertIn("home_win",data)
    def test_predict_teams_and_team(self):
        self.assertIn("ARS vs CHE",self.run_cli(["predict","--home","ARS","--away","CHE"]))
        self.assertIn("Arsenal",self.run_cli(["team","ARS"]))
    def test_summary_elo_counts_report_leaderboard(self):
        self.assertEqual(json.loads(self.run_cli(["summary"]))["matches"],15)
        self.assertEqual(len(json.loads(self.run_cli(["elo"]))),6)
        self.assertEqual(json.loads(self.run_cli(["counts"]))["teams"],6)
        self.assertIn("# League Report",self.run_cli(["report"]))
        self.assertTrue(json.loads(self.run_cli(["leaderboard","--limit","3"])))

if __name__=="__main__": unittest.main()
