#!/usr/bin/env python3
"""
Destiny 2 Player Dashboard
A web UI for viewing Destiny 2 player stats and recent activities
"""

import os
import streamlit as st
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Bungie API Base URL
BASE_URL = "https://www.bungie.net/Platform"
BUNGIE_BASE = "https://www.bungie.net"

# Platform/Membership Type IDs
PLATFORMS = {
    1: "Xbox",
    2: "PlayStation",
    3: "Steam",
    4: "Blizzard",
    5: "Stadia",
    6: "Epic Games Store"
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
    1: "Female"
}

# Activity Mode IDs (subset)
ACTIVITY_MODES = {
    2: "Story",
    3: "Strike",
    4: "Raid",
    5: "PvP",
    6: "Patrol",
    10: "Control",
    12: "Clash",
    16: "Nightfall",
    19: "Iron Banner",
    37: "Survival",
    48: "Rumble",
    63: "Gambit",
    82: "Dungeon",
    84: "Trials of Osiris"
}

# Item Bucket Type Hashes (where items are equipped/stored)
BUCKET_TYPES = {
    1498876634: "Kinetic Weapon",
    2465295065: "Energy Weapon",
    953998645: "Power Weapon",
    3448274439: "Helmet",
    3551918588: "Gauntlets",
    14239492: "Chest Armor",
    20886954: "Leg Armor",
    1585787867: "Class Item",
    4023194814: "Ghost",
    2025709351: "Vehicle",
    284967655: "Ship",
    4274335291: "Emblem",
    1506418338: "Artifact",
    138197802: "General Inventory"
}

# Item Tier Types
TIER_TYPES = {
    2: "Common",
    3: "Rare",
    4: "Legendary",
    5: "Exotic",
    6: "Exotic"
}

# Page configuration
st.set_page_config(
    page_title="Destiny 2 Player Dashboard",
    page_icon="🎮",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .stat-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .character-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin: 1rem 0;
    }
    .activity-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4CAF50;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

def get_headers():
    """Get API headers with key"""
    api_key = os.getenv("BUNGIE_API_KEY")
    if not api_key:
        st.error("⚠️ BUNGIE_API_KEY not found in .env file!")
        st.stop()
    return {"X-API-Key": api_key}

@st.cache_data(ttl=300)
def search_player(display_name):
    """Search for a player by display name"""
    headers = get_headers()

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

@st.cache_data(ttl=300)
def get_profile(membership_type, membership_id):
    """Get player profile information"""
    headers = get_headers()
    # Components: 100=Profiles, 200=Characters, 201=CharacterEquipment,
    # 202=CharacterActivities, 205=CharacterInventories, 300=ItemInstances
    components = "100,200,201,202,205,300"

    url = f"{BASE_URL}/Destiny2/{membership_type}/Profile/{membership_id}/"
    params = {"components": components}

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        if data.get("ErrorCode") == 1:
            return data.get("Response", {})
    return None

@st.cache_data(ttl=300)
def get_activity_history(membership_type, membership_id, character_id, count=5):
    """Get activity history for a character"""
    headers = get_headers()
    url = f"{BASE_URL}/Destiny2/{membership_type}/Account/{membership_id}/Character/{character_id}/Stats/Activities/"

    params = {
        "count": count,
        "mode": 0,
        "page": 0
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        if data.get("ErrorCode") == 1:
            return data.get("Response", {}).get("activities", [])
    return []

def format_datetime(iso_string):
    """Format ISO datetime string"""
    try:
        dt = datetime.fromisoformat(iso_string.replace('Z', '+00:00'))
        return dt.strftime("%b %d, %Y %H:%M")
    except:
        return iso_string

def format_playtime(minutes):
    """Format playtime in minutes"""
    hours = minutes // 60
    return f"{hours:,} hours ({minutes:,} minutes)"

@st.cache_data(ttl=3600)
def get_item_definition(item_hash):
    """Get item definition from Bungie API"""
    headers = get_headers()
    url = f"{BASE_URL}/Destiny2/Manifest/DestinyInventoryItemDefinition/{item_hash}/"

    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get("ErrorCode") == 1:
                return data.get("Response", {})
    except:
        pass
    return None

def display_inventory(char_id, equipment_data, inventory_data, item_instances):
    """Display character equipped items"""

    st.markdown("---")
    st.subheader("🎒 Equipped Items")

    # Get equipped items
    equipped_items = []
    if equipment_data and char_id in equipment_data:
        equipped_items = equipment_data[char_id].get("items", [])

    if not equipped_items:
        st.info("No equipped items found")
        return

    # Group by bucket type
    weapons = []
    armor = []
    other = []

    for item in equipped_items:
        bucket_hash = item.get("bucketHash", 0)

        if bucket_hash in [1498876634, 2465295065, 953998645]:  # Weapons
            weapons.append(item)
        elif bucket_hash in [3448274439, 3551918588, 14239492, 20886954, 1585787867]:  # Armor
            armor.append(item)
        else:
            other.append(item)

    # Create tabs for Weapons, Armor, and Other Items
    weapon_tab, armor_tab, other_tab = st.tabs(["🔫 Weapons", "🛡️ Armor", "✨ Other Items"])

    with weapon_tab:
        if weapons:
            st.caption(f"{len(weapons)} weapon(s) equipped")
            for item in weapons:
                display_item(item, item_instances)
        else:
            st.info("No weapons equipped")

    with armor_tab:
        if armor:
            st.caption(f"{len(armor)} armor piece(s) equipped")
            for item in armor:
                display_item(item, item_instances)
        else:
            st.info("No armor equipped")

    with other_tab:
        if other:
            st.caption(f"{len(other)} item(s) equipped")
            for item in other:
                display_item(item, item_instances)
        else:
            st.info("No other items equipped")

def display_item(item, item_instances, compact=False):
    """Display a single item"""
    item_hash = item.get("itemHash")
    item_instance_id = item.get("itemInstanceId")
    bucket_hash = item.get("bucketHash", 0)
    bucket_name = BUCKET_TYPES.get(bucket_hash, "Unknown Slot")

    # Get item definition
    item_def = get_item_definition(item_hash)

    if item_def:
        item_name = item_def.get("displayProperties", {}).get("name", f"Item {item_hash}")
        item_type = item_def.get("itemTypeDisplayName", "Unknown")
        tier_type = item_def.get("inventory", {}).get("tierType", 0)
        tier_name = TIER_TYPES.get(tier_type, "Common")
        icon_path = item_def.get("displayProperties", {}).get("icon", "")

        # Construct full image URL
        icon_url = f"{BUNGIE_BASE}{icon_path}" if icon_path else None

        # Get power level if available
        power_level = None
        if item_instance_id and item_instances:
            instance = item_instances.get(item_instance_id, {})
            power_level = instance.get("primaryStat", {}).get("value")

        # Display
        if compact:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.caption(f"**{item_name}**")
            with col2:
                if power_level:
                    st.caption(f"⚡{power_level}")
            with col3:
                st.caption(tier_name)
        else:
            with st.container():
                # Add image column
                img_col, info_col, stat_col = st.columns([1, 3, 1])

                with img_col:
                    if icon_url:
                        st.image(icon_url, width=96)
                    else:
                        st.write("🔳")

                with info_col:
                    # Color code by tier
                    if tier_name == "Exotic":
                        st.markdown(f"**🌟 {item_name}**")
                    elif tier_name == "Legendary":
                        st.markdown(f"**💜 {item_name}**")
                    else:
                        st.markdown(f"**{item_name}**")

                    st.caption(f"{bucket_name} • {item_type}")
                    st.caption(f"Tier: {tier_name}")

                with stat_col:
                    if power_level:
                        st.metric("Power", int(power_level))
    else:
        # Fallback if we can't get item definition
        st.caption(f"**{bucket_name}** • Item Hash: {item_hash}")
        if item_instance_id and item_instances:
            instance = item_instances.get(item_instance_id, {})
            power_level = instance.get("primaryStat", {}).get("value")
            if power_level:
                st.caption(f"Power: {power_level}")

def display_character_stats(char_id, char_data):
    """Display character statistics"""
    class_type = CLASSES.get(char_data.get("classType"), "Unknown")
    race = RACES.get(char_data.get("raceType"), "Unknown")
    gender = GENDERS.get(char_data.get("genderType"), "Unknown")
    light = int(char_data.get("light", 0))
    minutes_played = int(char_data.get("minutesPlayedTotal", 0))
    last_played = format_datetime(char_data.get("dateLastPlayed", "Unknown"))

    # Character emoji
    class_emoji = {"Titan": "🛡️", "Hunter": "🏹", "Warlock": "⚡"}.get(class_type, "⚔️")

    st.markdown(f"### {class_emoji} {class_type}")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Power Level", light)

    with col2:
        st.metric("Playtime", f"{minutes_played // 60:,} hrs")

    with col3:
        st.caption("Last Played")
        st.write(last_played)

    st.caption(f"{race} {gender}")

def display_activity(activity, index):
    """Display a single activity"""
    period = activity.get("period", "Unknown")
    mode = activity.get("activityDetails", {}).get("mode", 0)
    mode_name = ACTIVITY_MODES.get(mode, f"Unknown Mode {mode}")

    values = activity.get("values", {})
    completed = values.get("completed", {}).get("basic", {}).get("value", 0)
    kills = int(values.get("kills", {}).get("basic", {}).get("value", 0))
    deaths = int(values.get("deaths", {}).get("basic", {}).get("value", 0))
    assists = int(values.get("assists", {}).get("basic", {}).get("value", 0))
    time_played = int(values.get("activityDurationSeconds", {}).get("basic", {}).get("value", 0))

    status = "✅ Completed" if completed == 1 else "❌ Not Completed"

    with st.expander(f"**{mode_name}** - {format_datetime(period)}", expanded=index == 0):
        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**Status:** {status}")
            if time_played:
                minutes = time_played // 60
                seconds = time_played % 60
                st.write(f"**Duration:** {minutes}m {seconds}s")

        with col2:
            if kills or deaths or assists:
                st.write(f"**K/D/A:** {kills}/{deaths}/{assists}")
                if deaths > 0:
                    kd = kills / deaths
                    st.write(f"**K/D Ratio:** {kd:.2f}")

        # Score info
        score = int(values.get("score", {}).get("basic", {}).get("value", 0))
        if score:
            st.caption(f"Score: {score:,}")

def main():
    """Main application"""

    # Header
    st.title("🎮 Destiny 2 Player Dashboard")
    st.markdown("View player stats and recent activities")

    # Sidebar
    with st.sidebar:
        st.header("Search Player")

        # Input field for player ID
        player_id = st.text_input(
            "Player ID",
            placeholder="Guardian#1234",
            help="Enter Bungie name in format: Name#1234"
        )

        search_button = st.button("🔍 Search", use_container_width=True, type="primary")

        st.divider()

        # Settings
        st.subheader("Settings")
        num_activities = st.slider("Activities to show", 3, 10, 5)

        st.divider()

        # Info
        st.caption("Powered by Bungie API")
        st.caption("Data refreshes every 5 minutes")

    # Main content
    if search_button and player_id:
        with st.spinner("🔍 Searching for player..."):
            results = search_player(player_id)

        if not results:
            st.error("❌ Player not found! Make sure to use format: Name#1234")
            return

        # Select first result (or let user choose if multiple)
        selected = results[0]
        membership_type = selected.get("membershipType")
        membership_id = selected.get("membershipId")
        display_name = selected.get("bungieGlobalDisplayName", selected.get("displayName"))
        display_code = selected.get("bungieGlobalDisplayNameCode")

        if display_code:
            full_name = f"{display_name}#{display_code}"
        else:
            full_name = display_name

        # Display player info
        st.success(f"✅ Found player: **{full_name}**")
        st.caption(f"Platform: {PLATFORMS.get(membership_type, 'Unknown')}")

        # Get profile data
        with st.spinner("📊 Loading profile data..."):
            profile_data = get_profile(membership_type, membership_id)

        if not profile_data:
            st.error("❌ Failed to load profile data")
            return

        # Profile overview
        st.markdown("---")
        st.header("📋 Account Overview")

        if "profile" in profile_data and "data" in profile_data["profile"]:
            profile = profile_data["profile"]["data"]
            season_count = len(profile.get("seasonHashes", []))

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Active Seasons", season_count)
            with col2:
                st.metric("Membership ID", membership_id)

        # Characters section
        st.markdown("---")
        st.header("👤 Characters")

        if "characters" in profile_data and "data" in profile_data["characters"]:
            characters = profile_data["characters"]["data"]

            # Display characters in tabs
            if len(characters) > 0:
                char_tabs = st.tabs([f"{CLASSES.get(char.get('classType'), 'Character')}" for char in characters.values()])

                for tab, (char_id, char_data) in zip(char_tabs, characters.items()):
                    with tab:
                        display_character_stats(char_id, char_data)

                        # Inventory & Equipment
                        equipment_data = profile_data.get("characterEquipment", {}).get("data", {})
                        inventory_data = profile_data.get("characterInventories", {}).get("data", {})
                        item_instances = profile_data.get("itemComponents", {}).get("instances", {}).get("data", {})

                        display_inventory(char_id, equipment_data, inventory_data, item_instances)

                        # Recent activities
                        st.markdown("---")
                        st.subheader("📅 Recent Activities")

                        with st.spinner("Loading activities..."):
                            activities = get_activity_history(
                                membership_type,
                                membership_id,
                                char_id,
                                count=num_activities
                            )

                        if activities:
                            st.caption(f"Showing {len(activities)} most recent activities")
                            for i, activity in enumerate(activities):
                                display_activity(activity, i)
                        else:
                            st.info("No recent activities found for this character")

        else:
            st.warning("No characters found")

    elif not player_id and not search_button:
        # Welcome screen
        st.info("👈 Enter a player ID in the sidebar to get started!")

        st.markdown("---")
        st.subheader("How to use:")
        st.markdown("""
        1. Enter a Bungie name in the sidebar (format: **Name#1234**)
        2. Click the **Search** button
        3. View player stats and equipped items
        4. Switch between characters using tabs
        5. View equipped weapons, armor, and other items in separate tabs
        6. Expand activities to see detailed match stats
        """)

        st.markdown("---")
        st.subheader("Example player ID:")
        st.code("lonskari#2258", language="text")

if __name__ == "__main__":
    main()
