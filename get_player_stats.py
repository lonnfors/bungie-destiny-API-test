#!/usr/bin/env python3
"""
Get Destiny 2 Player Stats
Retrieve player profile and character information
"""

import os
import sys
import requests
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

# Character Race IDs
RACES = {
    0: "Human",
    1: "Awoken",
    2: "Exo"
}

# Character Gender IDs
GENDERS = {
    0: "Male",
    1: "Female",
    2: "Unknown"
}

def get_headers():
    """Get API headers with key"""
    load_dotenv()
    api_key = os.getenv("BUNGIE_API_KEY")

    if not api_key:
        print("❌ Error: BUNGIE_API_KEY not found!")
        sys.exit(1)

    return {"X-API-Key": api_key}

def search_player(display_name, display_name_code=None):
    """
    Search for a player by display name

    Args:
        display_name: Player's display name (e.g., "Guardian123")
        display_name_code: Optional code for cross-save names (e.g., "1234")
    """
    headers = get_headers()

    # For Bungie name format (Name#1234), we need to use SearchByGlobalNamePost
    if display_name_code or "#" in display_name:
        if "#" in display_name:
            parts = display_name.split("#")
            display_name = parts[0]
            display_name_code = parts[1] if len(parts) > 1 else display_name_code

        url = f"{BASE_URL}/Destiny2/SearchDestinyPlayerByBungieName/All/"

        payload = {
            "displayName": display_name,
            "displayNameCode": display_name_code
        }

        response = requests.post(url, headers=headers, json=payload)
    else:
        # Legacy search (may not work for all users)
        url = f"{BASE_URL}/Destiny2/SearchDestinyPlayer/All/{display_name}/"
        response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        if data.get("ErrorCode") == 1:
            results = data.get("Response", [])
            return results
        else:
            print(f"❌ API Error: {data.get('Message')}")
            return []
    else:
        print(f"❌ Request failed with status {response.status_code}")
        return []

def get_profile(membership_type, membership_id):
    """
    Get player profile information

    Args:
        membership_type: Platform ID (1=Xbox, 2=PSN, 3=Steam, etc.)
        membership_id: Player's membership ID
    """
    headers = get_headers()

    # Components to retrieve:
    # 100 = Profiles, 200 = Characters, 202 = CharacterActivities
    components = "100,200,202"

    url = f"{BASE_URL}/Destiny2/{membership_type}/Profile/{membership_id}/"
    params = {"components": components}

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        if data.get("ErrorCode") == 1:
            return data.get("Response", {})
        else:
            print(f"❌ API Error: {data.get('Message')}")
            return None
    else:
        print(f"❌ Request failed with status {response.status_code}")
        return None

def display_profile(profile_data, display_name):
    """Display profile information in a readable format"""

    print()
    print("=" * 70)
    print(f"Destiny 2 Profile: {display_name}")
    print("=" * 70)
    print()

    # Profile info
    if "profile" in profile_data and "data" in profile_data["profile"]:
        profile = profile_data["profile"]["data"]
        user_info = profile.get("userInfo", {})

        print("📋 Account Information:")
        print(f"  Platform: {PLATFORMS.get(user_info.get('membershipType'), 'Unknown')}")
        print(f"  Membership ID: {user_info.get('membershipId')}")

        # Seasonal info
        if "seasonHashes" in profile:
            print(f"  Active Seasons: {len(profile['seasonHashes'])}")

        print()

    # Characters
    if "characters" in profile_data and "data" in profile_data["characters"]:
        characters = profile_data["characters"]["data"]

        print(f"👤 Characters ({len(characters)}):")
        print()

        for char_id, char_data in characters.items():
            class_type = CLASSES.get(char_data.get("classType"), "Unknown")
            race = RACES.get(char_data.get("raceType"), "Unknown")
            gender = GENDERS.get(char_data.get("genderType"), "Unknown")
            light = char_data.get("light", 0)

            # Parse date last played
            date_last_played = char_data.get("dateLastPlayed", "Unknown")

            print(f"  ⚔️  {class_type} ({race} {gender})")
            print(f"     Power Level: {light}")
            print(f"     Last Played: {date_last_played}")
            print(f"     Playtime: {char_data.get('minutesPlayedTotal', 0)} minutes")
            print()

    # Character activities
    if "characterActivities" in profile_data and "data" in profile_data["characterActivities"]:
        activities = profile_data["characterActivities"]["data"]
        print(f"🎮 Recent Activities: {len(activities)} character(s) with activity data")
        print()

def main():
    """Main function"""

    print("=" * 70)
    print("Destiny 2 Player Stats Lookup")
    print("=" * 70)
    print()

    # Get player name from command line or prompt
    if len(sys.argv) > 1:
        player_name = " ".join(sys.argv[1:])
    else:
        player_name = input("Enter player name (e.g., Guardian#1234): ").strip()

    if not player_name:
        print("❌ No player name provided!")
        return

    print()
    print(f"🔍 Searching for player: {player_name}")
    print()

    # Search for player
    results = search_player(player_name)

    if not results:
        print("❌ No players found!")
        print()
        print("Tips:")
        print("  - For newer accounts, use the format: Name#1234")
        print("  - Check the spelling of the player name")
        print("  - Make sure the player has played Destiny 2")
        return

    print(f"✅ Found {len(results)} result(s)")
    print()

    # If multiple results, let user choose
    if len(results) > 1:
        print("Multiple players found:")
        for i, result in enumerate(results):
            display = result.get("bungieGlobalDisplayName", result.get("displayName"))
            code = result.get("bungieGlobalDisplayNameCode", "")
            platform = PLATFORMS.get(result.get("membershipType"), "Unknown")
            if code:
                print(f"  {i+1}. {display}#{code} ({platform})")
            else:
                print(f"  {i+1}. {display} ({platform})")
        print()

        # Check if running interactively
        if sys.stdin.isatty():
            choice = input("Select player (1-{}): ".format(len(results))).strip()
            try:
                selected = results[int(choice) - 1]
            except (ValueError, IndexError):
                print("❌ Invalid selection!")
                return
        else:
            # Auto-select first result if not interactive
            print("Auto-selecting first result...")
            selected = results[0]
    else:
        selected = results[0]

    # Get membership info
    membership_type = selected.get("membershipType")
    membership_id = selected.get("membershipId")
    display_name = selected.get("bungieGlobalDisplayName", selected.get("displayName"))
    display_code = selected.get("bungieGlobalDisplayNameCode")

    if display_code:
        full_name = f"{display_name}#{display_code}"
    else:
        full_name = display_name

    # Get profile data
    print(f"📊 Fetching profile data for {full_name}...")
    profile_data = get_profile(membership_type, membership_id)

    if profile_data:
        display_profile(profile_data, full_name)
        print("✅ Profile data retrieved successfully!")
        print()
    else:
        print("❌ Failed to retrieve profile data")

if __name__ == "__main__":
    main()
