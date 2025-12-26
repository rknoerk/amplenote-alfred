#!/usr/bin/env python3
"""
Submit a task to Amplenote.
Receives JSON with task text and optional due date.
"""
import json
import os
import sys
import time
import urllib.request
import urllib.parse
import urllib.error

CONFIG_DIR = os.path.expanduser("~/.config/amplenote")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
INBOX_FILE = os.path.join(CONFIG_DIR, "inbox_note.json")

API_BASE = "https://api.amplenote.com/v4"
TOKEN_URL = "https://api.amplenote.com/oauth/token"


def load_config():
    if not os.path.exists(CONFIG_FILE):
        return None
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)


def save_config(config):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


def refresh_token(config):
    data = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": config["refresh_token"],
        "client_id": config["client_id"]
    }).encode()

    req = urllib.request.Request(TOKEN_URL, data=data)
    req.add_header("Content-Type", "application/x-www-form-urlencoded")

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode())
            config["access_token"] = result["access_token"]
            config["refresh_token"] = result["refresh_token"]
            config["expires_at"] = time.time() + result.get("expires_in", 7200)
            save_config(config)
            return config
    except urllib.error.HTTPError:
        return None


def get_valid_token(config):
    if config.get("expires_at", 0) < time.time() + 60:
        config = refresh_token(config)
    return config


def get_todays_jot(access_token):
    """Find today's Daily Jot note."""
    from datetime import datetime

    # Generate today's date in the format Amplenote uses for daily jots
    today = datetime.now()
    # Format: "December 26th, 2025"
    day = today.day
    if 4 <= day <= 20 or 24 <= day <= 30:
        suffix = "th"
    else:
        suffix = ["st", "nd", "rd"][day % 10 - 1]
    today_name = today.strftime(f"%B {day}{suffix}, %Y")

    req = urllib.request.Request(f"{API_BASE}/notes")
    req.add_header("Authorization", f"Bearer {access_token}")

    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            notes = data.get("notes", [])

            # Look for today's jot by name
            for n in notes:
                if n.get("name") == today_name:
                    return n["uuid"], n["name"]

            # Also try finding by daily-jots tag and today's date
            jot_notes = [n for n in notes if "daily-jots" in n.get("tags", [])]
            for n in jot_notes:
                if today_name.lower() in n.get("name", "").lower():
                    return n["uuid"], n["name"]

    except urllib.error.HTTPError:
        pass

    return None, None


def create_task_node(task_text, due_timestamp=None):
    """Create a task node for the API."""
    node = {
        "type": "check_list_item",
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": task_text
                    }
                ]
            }
        ]
    }

    # Add attributes if we have a due date
    if due_timestamp:
        node["attrs"] = {
            "due": due_timestamp
        }

    return node


def add_task_to_note(access_token, note_uuid, task_text, due_timestamp=None):
    """Add a task to a note using content actions."""
    task_node = create_task_node(task_text, due_timestamp)

    payload = {
        "type": "INSERT_NODES",
        "nodes": [task_node]
    }

    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{API_BASE}/notes/{note_uuid}/actions",
        data=data,
        method="POST"
    )
    req.add_header("Authorization", f"Bearer {access_token}")
    req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req) as resp:
            # Accept any 2xx status as success
            return 200 <= resp.status < 300
    except urllib.error.HTTPError:
        return False
    except Exception:
        return False


def main():
    # Parse input
    if len(sys.argv) < 2:
        print("No task data provided")
        return

    try:
        task_data = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        print("Invalid task data")
        return

    task_text = task_data.get("task", "")
    due_timestamp = task_data.get("due")

    if not task_text:
        print("No task text")
        return

    # Handle "pick date" - this would need a separate flow
    if task_data.get("pick_date"):
        due_timestamp = None

    # Load config
    config = load_config()
    if not config:
        print("Not configured. Run setup.py first.")
        return

    config = get_valid_token(config)
    if not config:
        print("Authentication failed")
        return

    # Check if note UUID was provided directly (from combined search+add flow)
    note_uuid = task_data.get("note_uuid")
    note_name = task_data.get("note_name")

    if not note_uuid:
        # Use today's Daily Jot
        note_uuid, note_name = get_todays_jot(config["access_token"])
        if not note_uuid:
            print("No Daily Jot found for today. Open Amplenote to create one.")
            return

    # Add the task
    success = add_task_to_note(
        config["access_token"],
        note_uuid,
        task_text,
        due_timestamp
    )

    if success:
        if due_timestamp:
            from datetime import datetime
            date_str = datetime.fromtimestamp(due_timestamp).strftime("%b %d")
            print(f"✓ Added to {note_name}: {task_text} (due {date_str})")
        else:
            print(f"✓ Added to {note_name}: {task_text}")
    else:
        print("Failed to add task")


if __name__ == "__main__":
    main()
