#!/usr/bin/env python3
"""
Alfred Script Filter for adding tasks to Amplenote.
Step 1: Show date options for the task.
"""
import json
import sys
from datetime import datetime, timedelta

def get_date_options(task_text):
    """Generate date options for Alfred."""
    today = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    next_week = today + timedelta(days=7)

    # Format dates for display
    today_str = today.strftime("%a, %b %d")
    tomorrow_str = tomorrow.strftime("%a, %b %d")
    next_week_str = next_week.strftime("%a, %b %d")

    items = [
        {
            "title": f"Today ({today_str})",
            "subtitle": f"Add: {task_text}",
            "arg": json.dumps({"task": task_text, "due": int(today.timestamp())}),
            "icon": {"path": "icon.png"}
        },
        {
            "title": f"Tomorrow ({tomorrow_str})",
            "subtitle": f"Add: {task_text}",
            "arg": json.dumps({"task": task_text, "due": int(tomorrow.timestamp())}),
            "icon": {"path": "icon.png"}
        },
        {
            "title": f"Next Week ({next_week_str})",
            "subtitle": f"Add: {task_text}",
            "arg": json.dumps({"task": task_text, "due": int(next_week.timestamp())}),
            "icon": {"path": "icon.png"}
        },
        {
            "title": "Pick a date...",
            "subtitle": f"Add: {task_text}",
            "arg": json.dumps({"task": task_text, "pick_date": True}),
            "icon": {"path": "icon.png"}
        },
        {
            "title": "No date",
            "subtitle": f"Add: {task_text}",
            "arg": json.dumps({"task": task_text, "due": None}),
            "icon": {"path": "icon.png"}
        }
    ]

    return {"items": items}


def main():
    task_text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""

    if not task_text.strip():
        print(json.dumps({
            "items": [{
                "title": "Type a task...",
                "subtitle": "at <task description>",
                "valid": False
            }]
        }))
        return

    output = get_date_options(task_text)
    print(json.dumps(output))


if __name__ == "__main__":
    main()
