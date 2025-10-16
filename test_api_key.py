#!/usr/bin/env python3
"""
Test Bungie API Key
Simple script to verify your Bungie API key works
"""

import os
import requests
from dotenv import load_dotenv

def test_api_key():
    """Test if the Bungie API key is valid"""

    # Load environment variables
    load_dotenv()

    api_key = os.getenv("BUNGIE_API_KEY")

    if not api_key:
        print("❌ Error: BUNGIE_API_KEY not found in .env file")
        print()
        print("Please create a .env file with your API key:")
        print("1. Copy .env.example to .env")
        print("2. Add your API key: BUNGIE_API_KEY=your_key_here")
        print()
        print("Get your API key at: https://www.bungie.net/en/Application")
        return False

    print("=" * 60)
    print("Testing Bungie API Key")
    print("=" * 60)
    print()
    print(f"API Key: {api_key[:15]}...")
    print()

    # Test endpoint: Get Destiny 2 manifest
    url = "https://www.bungie.net/Platform/Destiny2/Manifest/"

    headers = {
        "X-API-Key": api_key
    }

    print("Making test request to Bungie API...")
    print(f"Endpoint: {url}")
    print()

    try:
        response = requests.get(url, headers=headers)

        print(f"Response Status Code: {response.status_code}")
        print()

        if response.status_code == 200:
            data = response.json()

            if data.get("ErrorCode") == 1:
                print("✅ SUCCESS! Your API key works!")
                print()
                print("API Response:")
                print(f"  - Error Code: {data.get('ErrorCode')}")
                print(f"  - Error Status: {data.get('ErrorStatus')}")
                print(f"  - Message: {data.get('Message')}")
                print()

                # Show some manifest info
                if "Response" in data:
                    manifest = data["Response"]
                    print("Manifest Info:")
                    print(f"  - Version: {manifest.get('version', 'N/A')}")
                    print(f"  - Mobile Asset Content Path: {manifest.get('mobileAssetContentPath', 'N/A')[:50]}...")
                    print()

                print("🎉 Your Bungie API key is working correctly!")
                return True
            else:
                print(f"❌ API Error: {data.get('Message')}")
                print(f"Error Code: {data.get('ErrorCode')}")
                return False

        elif response.status_code == 401:
            print("❌ UNAUTHORIZED: Your API key is invalid")
            print()
            print("Please check:")
            print("1. Your API key is correct in the .env file")
            print("2. You copied the entire key without extra spaces")
            print("3. Your application is active at https://www.bungie.net/en/Application")
            return False

        elif response.status_code == 403:
            print("❌ FORBIDDEN: Access denied")
            print("Your API key might not have the necessary permissions")
            return False

        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return False

if __name__ == "__main__":
    test_api_key()
