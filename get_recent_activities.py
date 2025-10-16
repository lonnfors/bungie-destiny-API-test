#!/usr/bin/env python3
"""
Get Destiny 2 Recent Activities
Retrieve player's recent matches and activities
"""

import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

# Bungie API Base URL
BASE_URL = "https://www.bungie.net/Platform"

# Platform/Membership Type IDs
PLATFORMS = {
    1: "Xbox",
    2: "PlayStation",
    3: "Steam",
    4: "Blizzard",
    5: "Stadia",
    6: "Epic Games Store",
    10: "Demon",
    254: "BungieNext"
}

# Character Class IDs
CLASSES = {
    0: "Titan",
    1: "Hunter",
    2: "Warlock"
}

# Activity Mode IDs
ACTIVITY_MODES = {
    0: "None",
    2: "Story",
    3: "Strike",
    4: "Raid",
    5: "All PvP",
    6: "Patrol",
    7: "All PvE",
    9: "Reserved9",
    10: "Control",
    11: "Reserved11",
    12: "Clash",
    13: "Reserved13",
    15: "Crimson Doubles",
    16: "Nightfall",
    17: "Heroic Nightfall",
    18: "All Strikes",
    19: "Iron Banner",
    20: "Reserved20",
    21: "Reserved21",
    22: "Reserved22",
    24: "Reserved24",
    25: "All Mayhem",
    26: "Reserved26",
    27: "Reserved27",
    28: "Reserved28",
    29: "Reserved29",
    30: "Reserved30",
    31: "Supremacy",
    32: "Private Matches All",
    37: "Survival",
    38: "Countdown",
    39: "Trials of the Nine",
    40: "Social",
    41: "Trials Countdown",
    42: "Trials Survival",
    43: "Iron Banner Control",
    44: "Iron Banner Clash",
    45: "Iron Banner Supremacy",
    46: "Scored Nightfall Strikes",
    47: "Scored Heroic Nightfall Strikes",
    48: "Rumble",
    49: "All Doubles",
    50: "Doubles",
    51: "Private Matches Clash",
    52: "Private Matches Control",
    53: "Private Matches Supremacy",
    54: "Private Matches Countdown",
    55: "Private Matches Survival",
    56: "Private Matches Mayhem",
    57: "Private Matches Rumble",
    58: "Heroic Adventure",
    59: "Showdown",
    60: "Lockdown",
    61: "Scorched",
    62: "Scorched Team",
    63: "Gambit",
    64: "All PvE Competitive",
    65: "Breakthrough",
    66: "Black Armory Run",
    67: "Salvage",
    68: "Iron Banner Salvage",
    69: "PvP Competitive",
    70: "PvP Quickplay",
    71: "Clash Quickplay",
    72: "Clash Competitive",
    73: "Control Quickplay",
    74: "Control Competitive",
    75: "Gambit Prime",
    76: "Reckoning",
    77: "Menagerie",
    78: "Vex Offensive",
    79: "Nightmare Hunt",
    80: "Elimination",
    81: "Momentum",
    82: "Dungeon",
    83: "Sundial",
    84: "Trials of Osiris",
}

def get_headers():
    """Get API headers with key"""
    load_dotenv()
    api_key = os.getenv("BUNGIE_API_KEY")

    if not api_key:
        print("❌ Error: BUNGIE_API_KEY not found!")
        sys.exit(1)

    return {"X-API-Key": api_key}

def search_player(display_name):
    """Search for a player by display name"""
    headers = get_headers()

    # Parse Bungie name format
    if "#" in display_name:
        parts = display_name.split("#")
        name = parts[0]
        code = parts[1] if len(parts) > 1 else None

        url = f"{BASE_URL}/Destiny2/SearchDestinyPlayerByBungieName/All/"
        payload = {
            "displayName": name,
            "displayNameCode": code
        }
        response = requests.post(url, headers=headers, json=payload)
    else:
        url = f"{BASE_URL}/Destiny2/SearchDestinyPlayer/All/{display_name}/"
        response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        if data.get("ErrorCode") == 1:
            return data.get("Response", [])
    return []

def get_characters(membership_type, membership_id):
    """Get player's characters"""
    headers = get_headers()
    url = f"{BASE_URL}/Destiny2/{membership_type}/Profile/{membership_id}/"
    params = {"components": "200"}  # Characters component

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        if data.get("ErrorCode") == 1:
            return data.get("Response", {}).get("characters", {}).get("data", {})
    return {}

def get_activity_history(membership_type, membership_id, character_id, count=10, mode=0):
    """
    Get activity history for a character

    Args:
        membership_type: Platform ID
        membership_id: Player's membership ID
        character_id: Character ID
        count: Number of activities to retrieve (max 250)
        mode: Activity mode filter (0 = All)
    """
    headers = get_headers()
    url = f"{BASE_URL}/Destiny2/{membership_type}/Account/{membership_id}/Character/{character_id}/Stats/Activities/"

    params = {
        "count": count,
        "mode": mode,
        "page": 0
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        if data.get("ErrorCode") == 1:
            return data.get("Response", {}).get("activities", [])
    return []

def format_datetime(iso_string):
    """Format ISO datetime string to readable format"""
    try:
        dt = datetime.fromisoformat(iso_string.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return iso_string

def format_duration(seconds):
    """Format duration in seconds to readable format"""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"

def display_activity(activity, index):
    """Display a single activity in readable format"""

    # Basic info
    period = activity.get("period", "Unknown")
    mode = activity.get("activityDetails", {}).get("mode", 0)
    mode_name = ACTIVITY_MODES.get(mode, f"Mode {mode}")

    # Director activity hash for activity name lookup (would need manifest for names)
    director_activity_hash = activity.get("activityDetails", {}).get("directorActivityHash", "Unknown")

    # Instance ID
    instance_id = activity.get("activityDetails", {}).get("instanceId", "N/A")

    print(f"\n{'='*70}")
    print(f"Activity #{index + 1}")
    print(f"{'='*70}")
    print(f"🎮 Activity Type: {mode_name}")
    print(f"📅 Date: {format_datetime(period)}")
    print(f"🆔 Instance ID: {instance_id}")

    # Values (stats)
    values = activity.get("values", {})

    # Check if activity was completed
    completed = values.get("completed", {}).get("basic", {}).get("value", 0)
    if completed == 1:
        print(f"✅ Status: Completed")
    else:
        print(f"❌ Status: Did Not Complete")

    # Duration
    time_played = values.get("activityDurationSeconds", {}).get("basic", {}).get("value", 0)
    if time_played:
        print(f"⏱️  Duration: {format_duration(int(time_played))}")

    # Stats
    print(f"\n📊 Stats:")

    # Kills
    kills = values.get("kills", {}).get("basic", {}).get("value", 0)
    deaths = values.get("deaths", {}).get("basic", {}).get("value", 0)
    assists = values.get("assists", {}).get("basic", {}).get("value", 0)

    if kills or deaths or assists:
        print(f"   Kills: {int(kills)}")
        print(f"   Deaths: {int(deaths)}")
        print(f"   Assists: {int(assists)}")

        # K/D ratio
        if deaths > 0:
            kd = kills / deaths
            print(f"   K/D: {kd:.2f}")

    # Opponents defeated
    opponents = values.get("opponentsDefeated", {}).get("basic", {}).get("value", 0)
    if opponents:
        print(f"   Opponents Defeated: {int(opponents)}")

    # Score
    score = values.get("score", {}).get("basic", {}).get("value", 0)
    if score:
        print(f"   Score: {int(score)}")

    # Team score (for team activities)
    team_score = values.get("teamScore", {}).get("basic", {}).get("value", 0)
    if team_score:
        print(f"   Team Score: {int(team_score)}")

    # Standing (placement in PvP)
    standing = values.get("standing", {}).get("basic", {}).get("value", -1)
    if standing >= 0:
        placement = int(standing) + 1  # 0-indexed
        print(f"   Placement: #{placement}")

def main():
    """Main function"""

    print("=" * 70)
    print("Destiny 2 Recent Activities Lookup")
    print("=" * 70)
    print()

    # Get player name
    if len(sys.argv) > 1:
        player_name = " ".join(sys.argv[1:])
    else:
        player_name = input("Enter player name (e.g., Guardian#1234): ").strip()

    if not player_name:
        print("❌ No player name provided!")
        return

    print(f"🔍 Searching for player: {player_name}")
    print()

    # Search for player
    results = search_player(player_name)

    if not results:
        print("❌ No players found!")
        return

    # Select first result (can enhance to allow selection)
    selected = results[0]
    membership_type = selected.get("membershipType")
    membership_id = selected.get("membershipId")
    display_name = selected.get("bungieGlobalDisplayName", selected.get("displayName"))
    display_code = selected.get("bungieGlobalDisplayNameCode")

    if display_code:
        full_name = f"{display_name}#{display_code}"
    else:
        full_name = display_name

    print(f"✅ Found player: {full_name} ({PLATFORMS.get(membership_type, 'Unknown')})")
    print()

    # Get characters
    print("📊 Fetching characters...")
    characters = get_characters(membership_type, membership_id)

    if not characters:
        print("❌ No characters found!")
        return

    print(f"✅ Found {len(characters)} character(s)")
    print()

    # Get activities for each character
    for char_id, char_data in characters.items():
        class_type = CLASSES.get(char_data.get("classType"), "Unknown")
        light = char_data.get("light", 0)

        print("=" * 70)
        print(f"⚔️  {class_type} (Power Level: {light})")
        print("=" * 70)

        print(f"\n🔍 Fetching recent activities...")

        activities = get_activity_history(membership_type, membership_id, char_id, count=5)

        if activities:
            print(f"✅ Found {len(activities)} recent activities")

            for i, activity in enumerate(activities):
                display_activity(activity, i)

            print()
        else:
            print("❌ No recent activities found for this character")
            print()

    print("=" * 70)
    print("✅ Activity lookup complete!")
    print("=" * 70)

if __name__ == "__main__":
    main()
