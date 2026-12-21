"""Runnable demo: python examples/demo.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sports_analytics import SportsAnalyticsAPI, build_demo_repository

api = SportsAnalyticsAPI(repository=build_demo_repository())
print(api.report_markdown("Demo League"))
print("Elo:", api.elo_ratings())
print("Prediction ARS vs CHE:", api.predict_match("ARS", "CHE"))
print("Top scorers:", [(r["name"], r["goals"]) for r in api.player_leaderboard()])
print("Events:", api.event_analysis("m1"))
