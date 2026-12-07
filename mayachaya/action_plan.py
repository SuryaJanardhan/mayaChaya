"""Validate the LLM-to-Blender action plan against reviewed character assets."""

import argparse
import json
from pathlib import Path


CATALOG_PATH = Path(__file__).resolve().parents[1] / "assets" / "hero-catalog.json"


def load_plan(path):
    plan = json.loads(path.read_text())
    catalog = json.loads(CATALOG_PATH.read_text())
    expected = {"version", "audience_intent", "character", "fps", "frames", "actions"}
    if (not isinstance(plan, dict) or set(plan) != expected
            or type(plan["version"]) is not int or plan["version"] != 1):
        raise ValueError("Expected a schema version 1 asset action plan")
    if not isinstance(plan["audience_intent"], str) or not plan["audience_intent"].strip():
        raise ValueError("An audience intent is required")
    if not isinstance(plan["character"], str) or plan["character"] not in catalog["characters"]:
        raise ValueError("Unknown character catalog ID")
    character = catalog["characters"][plan["character"]]
    if type(plan["fps"]) is not int or plan["fps"] != character["fps"]:
        raise ValueError("The plan FPS must match the published character actions")
    if type(plan["frames"]) is not int or not 1 <= plan["frames"] <= 1440:
        raise ValueError("Expected a timeline from 1 to 1440 frames")
    if not isinstance(plan["actions"], list) or not plan["actions"]:
        raise ValueError("At least one action is required")
    end = 0
    for item in plan["actions"]:
        if not isinstance(item, dict) or set(item) != {"action", "start_frame"}:
            raise ValueError("Actions need an approved ID and a start frame")
        action, start = item["action"], item["start_frame"]
        if not isinstance(action, str) or action not in character["actions"]:
            raise ValueError("Unknown or unapproved action ID")
        if type(start) is not int or start <= end:
            raise ValueError("Action start frames must be positive, ordered, and non-overlapping")
        end = start + character["actions"][action]["frames"] - 1
        if end > plan["frames"]:
            raise ValueError("Action exceeds the declared timeline")
    return plan, character


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        plan, _ = load_plan(args.plan)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Invalid plan: {error}\n")
    print(f"Valid: {plan['character']}, {len(plan['actions'])} actions, {plan['frames']} frames")


if __name__ == "__main__":
    main()
