#!/usr/bin/env python3
"""
Bungie Destiny API Test
Main entry point for the project
"""

import os
from dotenv import load_dotenv

def main():
    """Main function"""
    # Load environment variables
    load_dotenv()

    bungie_api_key = os.getenv("BUNGIE_API_KEY")

    if not bungie_api_key:
        print("Error: Bungie API key not found!")
        print("Please create a .env file with your API key:")
        print("BUNGIE_API_KEY=your_bungie_api_key_here")
        print()
        print("Get your API key at: https://www.bungie.net/en/Application")
        return

    print("=" * 60)
    print("Bungie Destiny API Test")
    print("=" * 60)
    print()
    print(f"API Key configured: {bungie_api_key[:10]}...")
    print()
    print("Project initialized successfully!")
    print()
    print("TODO: Add your Bungie API integration code here")
    print()

if __name__ == "__main__":
    main()
