import requests 
from flask import Flask, jsonify, request
from datetime import datetime

app = Flask(__name__)

# Required headers for stats.nba.com endpoints
STATS_HEADERS = {
  "Host": "stats.nba.com",
  "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
  "Accept": "application/json, text/plain, */*",
  "Referer": "https://ww.nba.com",
}

# Replacement for data.nba.net/prod/v2/today.json
@app.route("/prod/v2/today.json")
def today():
  today_str = datetime.today().strftime("%Y-%m-%d")
  return jsonify({
    "_internal": {
      "pubDateTime": datetime.utcnow().isoformat() + "Z"
    },
    "links": {
      "currentScoreboard": f"/prod/v2/{today_str}/scoreboard.json",
      "leagueSchedule": "/static/json/staticData/scheduleLeagueV2.json",
      "teams": "/static/json/staticData/teamList.json",
      "standings": "/static/json/staticData/leagueStandings_00.json",
      "players": "/prod/v1/players.json"
    }
  })
  
# Score board for a given date
@app.route("/prod/v2/<date>/scoreboard.json")
def scoreboard(date):
  try:
    game_date = datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m-%d")
  except ValueError:
    return jsonify({"error": "Invalid date format, use YYYY-MM-DD"}), 400
  
  url = f"https://stats.nba.com/stats/scoreboardv3?GameDate={game_date}&LeagueID=00"
  r = requests.get(url, headers=STATS_HEADERS)
  return jsonify(r.json())

# Team list (static)
@app.route("/static/json/staticData/<path:filename>")
def cdn_proxy(filename):
  url = f"https://cdn.nba.com/static/json/staticData/{filename}"
  r = requests.get(url)
  return jsonify(r.json())

# All players
@app.route("/prod/v1/players.json")
def players_list():
    url = "https://stats.nba.com/stats/commonallplayers?LeagueID=00&Season=2024-25&IsOnlyCurrentSeason=1"
    r = requests.get(url, headers=STATS_HEADERS)
    return jsonify(r.json())
  
# Team roster
@app.route("/prod/v1/<team_id>/roster.json")
def team_roster(team_id):
    url = f"https://stats.nba.com/stats/commonteamroster?TeamID={team_id}&Season=2024-25"
    r = requests.get(url, headers=STATS_HEADERS)
    return jsonify(r.json())
  
# Player stats
@app.route("/prod/v1/player/<player_id>/profile.json")
def player_profile(player_id):
    url = f"https://stats.nba.com/stats/playercareerstats?PlayerID={player_id}"
    r = requests.get(url, headers=STATS_HEADERS)
    return jsonify(r.json())

# Play-by-play
@app.route("/prod/v1/<game_id>/playbyplay.json")
def play_by_play(game_id):
    url = f"https://stats.nba.com/stats/playbyplayv3?GameID={game_id}&StartPeriod=0&EndPeriod=14"
    r = requests.get(url, headers=STATS_HEADERS)
    return jsonify(r.json())

# Live box score
@app.route("/prod/v1/<game_id>/boxscore.json")
def box_score(game_id):
    url = f"https://stats.nba.com/stats/boxscoretraditionalv3?GameID={game_id}&StartPeriod=0&EndPeriod=14&RangeType=0&StartRange=0&EndRange=0"
    r = requests.get(url, headers=STATS_HEADERS)
    return jsonify(r.json())