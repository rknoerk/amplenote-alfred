#!/usr/bin/env python3
"""
Alfred Script Filter for entering task text after selecting a note.
Receives note info, prompts for task text, shows date options.
"""
import json
import sys
from datetime import datetime, timedelta


def parse_input(raw_input):
    """Parse input which may be JSON (note info) + optional task text."""
    # Input format: {"action":"add_task","note_uuid":"...","note_name":"..."} task text here
    # Or just the JSON if no task typed yet

    raw_input = raw_input.strip()

    # Try to find JSON at the start
    if raw_input.startswith("{"):
        # Find the end of JSON
        brace_count = 0
        json_end = 0
        for i, char in enumerate(raw_input):
            if char == "{":
                brace_count += 1
            elif char == "}":
                brace_count -= 1
                if brace_count == 0:
                    json_end = i + 1
                    break

        json_str = raw_input[:json_end]
        task_text = raw_input[json_end:].strip()

        try:
            note_info = json.loads(json_str)
            return note_info, task_text
        except json.JSONDecodeError:
            return None, raw_input

    return None, raw_input


def get_date_options(note_info, task_text):
    """Generate date options for the task."""
    today = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    next_week = today + timedelta(days=7)

    note_name = note_info.get("note_name", "Note")
    note_uuid = note_info.get("note_uuid")

    today_str = today.strftime("%a, %b %d")
    tomorrow_str = tomorrow.strftime("%a, %b %d")
    next_week_str = next_week.strftime("%a, %b %d")

    def make_arg(due):
        return json.dumps({
            "task": task_text,
            "due": due,
            "note_uuid": note_uuid,
            "note_name": note_name
        })

    items = [
        {
            "title": f"Today ({today_str})",
            "subtitle": f"Add to {note_name}: {task_text}",
            "arg": make_arg(int(today.timestamp())),
            "icon": {"path": "icon.png"}
        },
        {
            "title": f"Tomorrow ({tomorrow_str})",
            "subtitle": f"Add to {note_name}: {task_text}",
            "arg": make_arg(int(tomorrow.timestamp())),
            "icon": {"path": "icon.png"}
        },
        {
            "title": f"Next Week ({next_week_str})",
            "subtitle": f"Add to {note_name}: {task_text}",
            "arg": make_arg(int(next_week.timestamp())),
            "icon": {"path": "icon.png"}
        },
        {
            "title": "No date",
            "subtitle": f"Add to {note_name}: {task_text}",
            "arg": make_arg(None),
            "icon": {"path": "icon.png"}
        }
    ]

    return {"items": items}


def main():
    raw_input = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""

    note_info, task_text = parse_input(raw_input)

    if not note_info:
        print(json.dumps({
            "items": [{
                "title": "Error: No note selected",
                "subtitle": "Use Cmd+Enter on a note from search results",
                "valid": False
            }]
        }))
        return

    note_name = note_info.get("note_name", "Note")

    if not task_text:
        # Prompt for task text
        print(json.dumps({
            "items": [{
                "title": f"Type a task to add to: {note_name}",
                "subtitle": "Then select a due date",
                "valid": False
            }]
        }))
        return

    # Show date options
    output = get_date_options(note_info, task_text)
    print(json.dumps(output))


if __name__ == "__main__":
    main()
