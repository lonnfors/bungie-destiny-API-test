# Bungie Destiny API Test

A Python project to interact with the Bungie Destiny 2 API.

## Setup

### 1. Create Virtual Environment

```bash
cd ~/Documents/AI-projects/bungie-destiny-API-test
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get Your Bungie API Key

1. Go to https://www.bungie.net/en/Application
2. Create a new application
3. Copy your API key
4. Note your OAuth Client ID and Secret (if needed)

### 4. Configure Environment

Copy `.env.example` to `.env` and add your credentials:

```bash
cp .env.example .env
nano .env
```

### 5. Run the Project

#### Option A: Web Dashboard (Recommended)

Launch the interactive web interface:

```bash
venv/bin/streamlit run destiny_dashboard.py
```

Your browser will open automatically with the dashboard!

#### Option B: Command Line Scripts

**Get Player Stats:**
```bash
venv/bin/python get_player_stats.py PlayerName#1234
```

**Get Recent Activities:**
```bash
venv/bin/python get_recent_activities.py PlayerName#1234
```

**Test API Key:**
```bash
venv/bin/python test_api_key.py
```

## Features

- 🎮 **Interactive Web Dashboard** - Beautiful UI to explore player stats
- 📊 **Player Statistics** - View characters, power levels, and playtime
- 🎒 **Equipped Items** - See all currently equipped items organized by type
- 🔫 **Weapons Tab** - View all equipped weapons with power levels
- 🛡️ **Armor Tab** - View all equipped armor pieces
- ✨ **Other Items Tab** - Ghost, Ship, Sparrow, Emblem, Artifact
- 📅 **Recent Activities** - See match history with detailed stats
- ⚔️ **Character Details** - Class, race, gender, and last played
- 🔍 **Player Search** - Find any Destiny 2 player by Bungie name
- 📈 **Activity Stats** - K/D ratios, kills, deaths, assists, and more

## Requirements

- Python 3.8+
- Bungie.net API Key
- Destiny 2 account (optional, for testing)

## Documentation

- [Bungie API Documentation](https://bungie-net.github.io/multi/index.html)
- [Bungie Developer Portal](https://www.bungie.net/en/Application)

## License

MIT
