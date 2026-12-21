import unittest, tempfile, os, json, pathlib
from sports_analytics import SportsAnalyticsAPI, build_demo_repository
from sports_analytics.models import Team, Player, Match
from sports_analytics.repository import Repository
from sports_analytics.storage import JsonStore
from sports_analytics.exceptions import DuplicateError, NotFoundError, ValidationError

class TestRepository(unittest.TestCase):
    def setUp(self):
        self.repo=Repository()
        self.repo.add_team(Team(id="A",name="Alpha"))
        self.repo.add_team(Team(id="B",name="Beta"))
    def test_add_get_list(self):
        self.assertEqual(self.repo.get_team("A").name,"Alpha")
        self.assertEqual(len(self.repo.list_teams()),2)
    def test_duplicate(self):
        with self.assertRaises(DuplicateError): self.repo.add_team(Team(id="A",name="Again"))
    def test_replace(self):
        self.repo.add_team(Team(id="A",name="New"),replace=True)
        self.assertEqual(self.repo.get_team("A").name,"New")
    def test_not_found(self):
        with self.assertRaises(NotFoundError): self.repo.get_team("ZZZ")
    def test_player_requires_team(self):
        with self.assertRaises(NotFoundError):
            self.repo.add_player(Player(id="p",name="P",team_id="ZZZ"))
    def test_match_requires_teams(self):
        with self.assertRaises(NotFoundError):
            self.repo.add_match(Match(id="m",home_team_id="A",away_team_id="ZZZ"))
    def test_delete(self):
        self.repo.delete_team("B"); self.assertEqual(len(self.repo.list_teams()),1)
        with self.assertRaises(NotFoundError): self.repo.delete_team("B")
    def test_counts_and_roundtrip(self):
        self.repo.add_match(Match(id="m",home_team_id="A",away_team_id="B",home_goals=1))
        clone=Repository().load_dict(self.repo.to_dict())
        self.assertEqual(clone.counts(),self.repo.counts())
        self.assertEqual(clone.get_match("m").home_goals,1)
    def test_json_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"db.json")
            repo=Repository(JsonStore(path))
            repo.add_team(Team(id="A",name="Alpha")); repo.save()
            self.assertTrue(os.path.exists(path))
            reloaded=Repository(JsonStore(path))
            self.assertEqual(reloaded.get_team("A").name,"Alpha")
    def test_store_missing_and_corrupt(self):
        with tempfile.TemporaryDirectory() as d:
            store=JsonStore(os.path.join(d,"none.json"))
            self.assertEqual(store.load(),{}); self.assertFalse(store.exists())
            bad=os.path.join(d,"bad.json")
            pathlib.Path(bad).write_text("{oops")
            from sports_analytics.exceptions import StorageError
            with self.assertRaises(StorageError): JsonStore(bad).load()

class TestAPI(unittest.TestCase):
    def setUp(self): self.api=SportsAnalyticsAPI(repository=build_demo_repository())
    def test_standings_shape(self):
        rows=self.api.standings()
        self.assertEqual(len(rows),6); self.assertEqual(rows[0]["position"],1)
        self.assertIn("form",rows[0]); self.assertIn("name",rows[0])
    def test_create_and_get_team(self):
        api=SportsAnalyticsAPI()
        api.create_team({"id":"X","name":"Xenia"})
        self.assertEqual(api.get_team("X")["name"],"Xenia")
    def test_record_match_validation(self):
        with self.assertRaises(ValidationError):
            self.api.record_match({"id":"z","home_team_id":"ARS","away_team_id":"ARS"})
    def test_predict_and_profile(self):
        p=self.api.predict_match("ARS","CHE")
        self.assertAlmostEqual(p["home_win"]+p["draw"]+p["away_win"],1.0,places=3)
        prof=self.api.team_profile("ARS")
        self.assertEqual(prof["name"],"Arsenal"); self.assertIn("elo",prof)
    def test_head_to_head(self):
        h=self.api.head_to_head("ARS","CHE")
        self.assertEqual(h["matches"],1); self.assertEqual(h["a_wins"],1)
    def test_leaderboard(self):
        board=self.api.player_leaderboard("goals",limit=3)
        self.assertEqual(len(board),3)
        self.assertGreaterEqual(board[0]["goals"],board[1]["goals"])
    def test_reports_and_csv(self):
        self.assertIn("| # | Team |",self.api.report_markdown())
        self.assertIn("<table>",self.api.report_html())
        self.assertIn("team_id",self.api.export_standings_csv())
    def test_event_analysis(self):
        ev=self.api.event_analysis("m1")
        self.assertEqual(ev["counts"]["goal"],3)
        self.assertEqual(sum(ev["goals_by_bucket"].values()),3)
    def test_router_statuses(self):
        api=SportsAnalyticsAPI()
        self.assertEqual(api.handle("POST","/teams",{"id":"A","name":"Alpha"})[0],201)
        self.assertEqual(api.handle("POST","/teams",{"id":"A","name":"Dup"})[0],409)
        self.assertEqual(api.handle("GET","/teams/ZZZ")[0],404)
        self.assertEqual(api.handle("POST","/teams",{"id":"","name":""})[0],400)
        self.assertEqual(api.handle("GET","/nope")[0],404)
        status,body=self.api.handle("GET","/standings")
        self.assertEqual(status,200); self.assertEqual(len(body),6)
    def test_import_csv(self):
        api=SportsAnalyticsAPI()
        result=api.import_teams_csv("id,name,league\nA,Alpha,L\nB,Beta,L\n,Bad,L\n")
        self.assertEqual(result["imported"],2); self.assertEqual(len(result["errors"]),1)
        result=api.import_matches_csv(
            "id,home_team_id,away_team_id,home_goals,away_goals,date\n"
            "m1,A,B,2,1,2026-08-15\n")
        self.assertEqual(result["imported"],1)
        self.assertEqual(api.standings()[0]["team_id"],"A")
    def test_counts(self):
        self.assertEqual(self.api.counts()["teams"],6)
        self.assertEqual(self.api.counts()["matches"],15)

if __name__=="__main__": unittest.main()
