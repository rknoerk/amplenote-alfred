#!/usr/bin/env python3
"""
Alfred Script Filter for searching Amplenote notes.
"""
import json
import os
import sys
import time
import urllib.request
import urllib.parse
import urllib.error

# Config file location
CONFIG_DIR = os.path.expanduser("~/.config/amplenote")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
CACHE_FILE = os.path.join(CONFIG_DIR, "notes_cache.json")
CACHE_TTL = 300  # 5 minutes

API_BASE = "https://api.amplenote.com/v4"
TOKEN_URL = "https://api.amplenote.com/oauth/token"


def load_config():
    """Load configuration from file."""
    if not os.path.exists(CONFIG_FILE):
        return None
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)


def save_config(config):
    """Save configuration to file."""
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


def refresh_token(config):
    """Refresh the access token using the refresh token."""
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
    except urllib.error.HTTPError as e:
        return None


def get_valid_token(config):
    """Get a valid access token, refreshing if necessary."""
    if config.get("expires_at", 0) < time.time() + 60:
        config = refresh_token(config)
    return config


def fetch_notes(access_token):
    """Fetch all notes from Amplenote API."""
    req = urllib.request.Request(f"{API_BASE}/notes")
    req.add_header("Authorization", f"Bearer {access_token}")

    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError:
        return None


def load_cached_notes():
    """Load notes from cache if still valid."""
    if not os.path.exists(CACHE_FILE):
        return None

    try:
        with open(CACHE_FILE, "r") as f:
            cache = json.load(f)

        if cache.get("timestamp", 0) + CACHE_TTL > time.time():
            return cache.get("notes")
    except:
        pass
    return None


def save_notes_cache(notes):
    """Save notes to cache."""
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CACHE_FILE, "w") as f:
        json.dump({"timestamp": time.time(), "notes": notes}, f)


def search_notes(notes, query):
    """Search notes by name and tags."""
    query = query.lower().strip()
    if not query:
        # Return most recently active notes
        return sorted(notes, key=lambda n: n["timestamps"]["active"], reverse=True)[:20]

    results = []
    for note in notes:
        name = note.get("name", "").lower()
        tags = [t.lower() for t in note.get("tags", [])]

        score = 0
        # Exact name match
        if query == name:
            score = 100
        # Name starts with query
        elif name.startswith(query):
            score = 80
        # Query in name
        elif query in name:
            score = 60
        # Query matches a tag
        elif any(query in tag for tag in tags):
            score = 40

        if score > 0:
            results.append((score, note))

    # Sort by score, then by recent activity
    results.sort(key=lambda x: (-x[0], -x[1]["timestamps"]["active"]))
    return [r[1] for r in results[:20]]


def format_alfred_output(notes, query):
    """Format notes as Alfred JSON output."""
    items = []

    for note in notes:
        name = note.get("name") or "(Untitled)"
        uuid = note["uuid"]
        tags = note.get("tags", [])

        subtitle_parts = []
        if tags:
            subtitle_parts.append(", ".join(tags[:3]))

        items.append({
            "uid": uuid,
            "title": name,
            "subtitle": " | ".join(subtitle_parts) if subtitle_parts else "No tags",
            "arg": f"https://www.amplenote.com/notes/{uuid}",
            "quicklookurl": f"https://www.amplenote.com/notes/{uuid}",
            "icon": {"path": "icon.png"},
            "mods": {
                "cmd": {
                    "subtitle": f"Add task to: {name}",
                    "arg": json.dumps({"action": "add_task", "note_uuid": uuid, "note_name": name}),
                    "valid": True
                },
                "alt": {
                    "subtitle": f"Copy note URL",
                    "arg": f"https://www.amplenote.com/notes/{uuid}",
                    "valid": True
                }
            }
        })

    if not items:
        items.append({
            "title": f"No notes found for '{query}'",
            "subtitle": "Try a different search term",
            "valid": False
        })

    return {"items": items}


def main():
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""

    config = load_config()
    if not config:
        print(json.dumps({
            "items": [{
                "title": "Amplenote not configured",
                "subtitle": "Run setup.py to configure",
                "valid": False
            }]
        }))
        return

    # Get valid token
    config = get_valid_token(config)
    if not config:
        print(json.dumps({
            "items": [{
                "title": "Authentication failed",
                "subtitle": "Run 'amplenote-setup' to reconfigure",
                "valid": False
            }]
        }))
        return

    # Try cache first
    notes = load_cached_notes()

    if notes is None:
        # Fetch from API
        data = fetch_notes(config["access_token"])
        if data and "notes" in data:
            notes = data["notes"]
            save_notes_cache(notes)
        else:
            print(json.dumps({
                "items": [{
                    "title": "Failed to fetch notes",
                    "subtitle": "Check your internet connection",
                    "valid": False
                }]
            }))
            return

    # Search and output
    results = search_notes(notes, query)
    output = format_alfred_output(results, query)
    print(json.dumps(output))


if __name__ == "__main__":
    main()
