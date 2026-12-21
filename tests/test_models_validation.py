import unittest
from sports_analytics.models import Team, Player, Match, MatchEvent, Season
from sports_analytics.exceptions import ValidationError
from sports_analytics.validation import require_iso_date, require_choice
from sports_analytics.utils import slugify, clamp, chunked, round_half_up
from sports_analytics.config import Config

class TestModels(unittest.TestCase):
    def test_team_ok(self): self.assertEqual(Team(id="A",name="Alpha").name,"Alpha")
    def test_team_empty_name(self):
        with self.assertRaises(ValidationError): Team(id="A",name="  ")
    def test_team_founded_range(self):
        with self.assertRaises(ValidationError): Team(id="A",name="A",founded=1200)
    def test_team_roundtrip(self):
        t=Team(id="A",name="Alpha",league="L"); self.assertEqual(Team.from_dict(t.to_dict()),t)
    def test_player_position(self):
        with self.assertRaises(ValidationError): Player(id="p",name="P",team_id="A",position="XX")
    def test_player_passes(self):
        with self.assertRaises(ValidationError):
            Player(id="p",name="P",team_id="A",passes=10,passes_completed=11)
    def test_player_shots(self):
        with self.assertRaises(ValidationError):
            Player(id="p",name="P",team_id="A",shots=2,shots_on_target=3)
    def test_player_negative(self):
        with self.assertRaises(ValidationError): Player(id="p",name="P",team_id="A",goals=-1)
    def test_player_contributions(self):
        self.assertEqual(Player(id="p",name="P",team_id="A",goals=3,assists=2).goal_contributions,5)
    def test_match_same_teams(self):
        with self.assertRaises(ValidationError): Match(id="m",home_team_id="A",away_team_id="A")
    def test_match_result_home(self):
        self.assertEqual(Match(id="m",home_team_id="A",away_team_id="B",home_goals=2,away_goals=1).result,"H")
    def test_match_result_draw(self):
        m=Match(id="m",home_team_id="A",away_team_id="B",home_goals=1,away_goals=1)
        self.assertEqual((m.result,m.winner_id(),m.total_goals),("D",None,2))
    def test_match_bad_date(self):
        with self.assertRaises(ValidationError):
            Match(id="m",home_team_id="A",away_team_id="B",date="15/08/2026")
    def test_match_possession_range(self):
        with self.assertRaises(ValidationError):
            Match(id="m",home_team_id="A",away_team_id="B",home_possession=120)
    def test_event_type_and_minute(self):
        with self.assertRaises(ValidationError):
            MatchEvent(id="e",match_id="m",team_id="A",type="dive",minute=10)
        with self.assertRaises(ValidationError):
            MatchEvent(id="e",match_id="m",team_id="A",type="goal",minute=200)
    def test_season_dates(self):
        with self.assertRaises(ValidationError):
            Season(id="s",name="S",start_date="2027-01-01",end_date="2026-01-01")
    def test_validation_helpers(self):
        self.assertEqual(require_iso_date("2026-08-15"),"2026-08-15")
        with self.assertRaises(ValidationError): require_choice("x",{"a"},"f")
    def test_utils(self):
        self.assertEqual(slugify("Man City!"),"man-city")
        self.assertEqual(clamp(5,0,3),3)
        self.assertEqual(list(chunked([1,2,3,4,5],2)),[[1,2],[3,4],[5]])
        self.assertEqual(round_half_up(2.345,2),2.35)
    def test_config_defaults_and_env(self):
        self.assertEqual(Config().points_win,3)
        import os; os.environ["SPORTS_ELO_K"]="20"
        try: self.assertEqual(Config.from_env().elo_k,20.0)
        finally: del os.environ["SPORTS_ELO_K"]

if __name__=="__main__": unittest.main()
