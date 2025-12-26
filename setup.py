#!/usr/bin/env python3
"""
Setup script for Amplenote Alfred workflow.
Saves API credentials to ~/.config/amplenote/config.json
"""
import json
import os
import time

CONFIG_DIR = os.path.expanduser("~/.config/amplenote")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")


def main():
    print("Amplenote Alfred Workflow Setup")
    print("=" * 40)

    # Check if config already exists
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            existing = json.load(f)
        print(f"\nExisting configuration found.")
        resp = input("Overwrite? [y/N]: ").strip().lower()
        if resp != "y":
            print("Keeping existing configuration.")
            return

    print("\nEnter your Amplenote API credentials:")

    client_id = input("Client ID: ").strip()
    access_token = input("Access Token: ").strip()
    refresh_token = input("Refresh Token: ").strip()

    config = {
        "client_id": client_id,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": time.time() + 7200  # Assume 2 hour validity
    }

    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)

    os.chmod(CONFIG_FILE, 0o600)  # Restrict permissions

    print(f"\nConfiguration saved to {CONFIG_FILE}")
    print("\nTo install the Alfred workflow:")
    print("  open Amplenote.alfredworkflow")
    print("\nOr double-click the workflow file in Finder.")


if __name__ == "__main__":
    main()
