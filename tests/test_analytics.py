import unittest, math
from sports_analytics.seed import build_demo_repository
from sports_analytics.analytics import (compute_standings, team_form, form_points,
    home_away_split, current_streak, unbeaten_run, goals_summary, clean_sheets)
from sports_analytics.rankings import expected_score, elo_update, compute_elo, power_rankings
from sports_analytics.predictions import poisson_pmf, scoreline_matrix, predict_from_xg, predict_match, attack_defence_strengths
from sports_analytics import statistics as st
from sports_analytics.exceptions import InsufficientDataError

class DemoCase(unittest.TestCase):
    def setUp(self):
        self.repo=build_demo_repository()
        self.ids=[t.id for t in self.repo.list_teams()]
        self.matches=self.repo.list_matches()

class TestStandings(DemoCase):
    def test_all_teams_present(self):
        self.assertEqual(len(compute_standings(self.ids,self.matches)),6)
    def test_points_total_consistent(self):
        rows=compute_standings(self.ids,self.matches)
        s=goals_summary(self.matches)
        self.assertEqual(sum(r.points for r in rows),
                         3*(s["home_wins"]+s["away_wins"])+2*s["draws"])
    def test_played_five_each(self):
        self.assertTrue(all(r.played==5 for r in compute_standings(self.ids,self.matches)))
    def test_sorted_by_points(self):
        pts=[r.points for r in compute_standings(self.ids,self.matches)]
        self.assertEqual(pts,sorted(pts,reverse=True))
    def test_goals_for_equals_against(self):
        rows=compute_standings(self.ids,self.matches)
        self.assertEqual(sum(r.goals_for for r in rows),sum(r.goals_against for r in rows))
    def test_form_length_and_values(self):
        f=team_form("ARS",self.matches,5)
        self.assertEqual(len(f),5); self.assertTrue(set(f)<= {"W","D","L"})
    def test_form_points(self): self.assertEqual(form_points(["W","D","L"]),4)
    def test_home_away_split_sums(self):
        split=home_away_split("MCI",self.matches)
        self.assertEqual(split["home"]["played"]+split["away"]["played"],5)
    def test_streak_and_unbeaten(self):
        typ,count=current_streak("ARS",self.matches)
        self.assertIn(typ,{"W","D","L"}); self.assertGreaterEqual(count,1)
        self.assertGreaterEqual(unbeaten_run("ARS",self.matches),0)
    def test_goals_summary(self):
        s=goals_summary(self.matches)
        self.assertEqual(s["matches"],15)
        self.assertEqual(s["home_wins"]+s["draws"]+s["away_wins"],15)
        self.assertGreater(s["goals_per_match"],0)
    def test_clean_sheets_nonnegative(self):
        self.assertGreaterEqual(clean_sheets("MCI",self.matches),0)
    def test_empty_summary(self):
        self.assertEqual(goals_summary([])["matches"],0)

class TestRankings(DemoCase):
    def test_expected_score_equal(self): self.assertAlmostEqual(expected_score(1500,1500),0.5)
    def test_expected_score_favourite(self): self.assertGreater(expected_score(1700,1500),0.5)
    def test_elo_zero_sum(self):
        h,a=elo_update(1500,1500,2,0); self.assertAlmostEqual(h+a,3000)
    def test_elo_winner_gains(self):
        h,a=elo_update(1500,1500,3,0); self.assertGreater(h,1500); self.assertLess(a,1500)
    def test_elo_big_win_moves_more(self):
        h1,_=elo_update(1500,1500,1,0); h2,_=elo_update(1500,1500,5,0)
        self.assertGreater(h2,h1)
    def test_compute_elo_all_teams(self):
        ratings,history=compute_elo(self.ids,self.matches)
        self.assertEqual(set(ratings),set(self.ids))
        self.assertAlmostEqual(sum(ratings.values()),1500*6,places=6)
    def test_power_rankings_ranked(self):
        pr=power_rankings(self.ids,self.matches)
        self.assertEqual([r["rank"] for r in pr],[1,2,3,4,5,6])
        scores=[r["power_score"] for r in pr]
        self.assertEqual(scores,sorted(scores,reverse=True))

class TestPredictions(DemoCase):
    def test_poisson_pmf(self):
        self.assertAlmostEqual(poisson_pmf(0,1.0),math.exp(-1))
        self.assertEqual(poisson_pmf(-1,1.0),0.0)
    def test_poisson_sums_to_one(self):
        self.assertAlmostEqual(sum(poisson_pmf(k,1.4) for k in range(30)),1.0,places=6)
    def test_matrix_shape(self):
        m=scoreline_matrix(1.5,1.0,10); self.assertEqual((len(m),len(m[0])),(11,11))
    def test_predict_probabilities_sum(self):
        p=predict_from_xg(1.8,1.1)
        self.assertAlmostEqual(p["home_win"]+p["draw"]+p["away_win"],1.0,places=3)
    def test_predict_stronger_home(self):
        p=predict_from_xg(2.5,0.5); self.assertGreater(p["home_win"],p["away_win"])
    def test_predict_btts_over(self):
        p=predict_from_xg(2.0,2.0)
        self.assertGreater(p["btts"],0.5); self.assertGreater(p["over_2_5"],0.5)
        self.assertAlmostEqual(p["over_2_5"]+p["under_2_5"],1.0,places=3)
    def test_strengths(self):
        s=attack_defence_strengths(self.ids,self.matches)
        self.assertEqual(set(s),set(self.ids))
        self.assertTrue(all(v["played"]==5 for v in s.values()))
    def test_predict_match(self):
        p=predict_match("MCI","NEW",self.ids,self.matches)
        self.assertEqual(p["home_team_id"],"MCI")
        self.assertGreater(p["home_xg"],0)

class TestStatistics(unittest.TestCase):
    def test_mean_median_mode(self):
        self.assertEqual(st.mean([1,2,3]),2); self.assertEqual(st.median([1,3,2]),2)
        self.assertEqual(st.median([1,2,3,4]),2.5); self.assertEqual(st.mode([1,1,2]),1)
    def test_variance_stdev(self):
        self.assertAlmostEqual(st.variance([2,4,4,4,5,5,7,9]),4.0)
        self.assertAlmostEqual(st.stdev([2,4,4,4,5,5,7,9]),2.0)
    def test_percentile_quartiles(self):
        self.assertEqual(st.percentile([1,2,3,4],50),2.5)
        self.assertEqual(st.quartiles([1,2,3,4,5]),(2.0,3.0,4.0))
        self.assertEqual(st.iqr([1,2,3,4,5]),2.0)
    def test_zscores_normalize(self):
        self.assertAlmostEqual(sum(st.zscores([1,2,3])),0.0)
        self.assertEqual(st.normalize([0,5,10]),[0.0,0.5,1.0])
        self.assertEqual(st.zscores([7,7]),[0.0,0.0])
    def test_pearson(self):
        self.assertAlmostEqual(st.pearson([1,2,3],[2,4,6]),1.0)
        self.assertAlmostEqual(st.pearson([1,2,3],[6,4,2]),-1.0)
    def test_rolling_and_weighted(self):
        self.assertEqual(st.rolling_average([1,2,3],2),[1.0,1.5,2.5])
        self.assertEqual(st.weighted_mean([10,20],[1,3]),17.5)
    def test_summary_and_errors(self):
        s=st.summary([1,2,3]); self.assertEqual((s["count"],s["max"]),(3,3))
        with self.assertRaises(InsufficientDataError): st.mean([])

if __name__=="__main__": unittest.main()
