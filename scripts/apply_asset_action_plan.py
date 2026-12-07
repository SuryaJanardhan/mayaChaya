"""Compile a validated action plan into an editable Blender scene."""

import argparse
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mayachaya.action_plan import load_plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--library", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    plan, spec = load_plan(args.plan)
    library = (args.library / spec["library"]).resolve()
    if args.output.resolve() == library:
        raise ValueError("The compiled scene must be stored separately from the asset library")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    names = sorted({spec["actions"][item["action"]]["blender_action"] for item in plan["actions"]})
    with bpy.data.libraries.load(str(library), link=False) as (source, target):
        if spec["collection"] not in source.collections or not set(names) <= set(source.actions):
            raise ValueError("The Blender library is missing cataloged assets or actions")
        target.collections = [spec["collection"]]
        target.actions = names
    scene.collection.children.link(target.collections[0])
    rig = scene.objects[spec["rig"]]
    if rig.get("asset_id") != plan["character"]:
        raise ValueError("The imported rig does not match the catalog ID")
    scene.render.fps = plan["fps"]
    scene.frame_start, scene.frame_end = 1, plan["frames"]
    scene["audience_intent"] = plan["audience_intent"]
    track = rig.animation_data_create().nla_tracks.new()
    track.name = "Approved action plan"
    for item in plan["actions"]:
        spec_action = spec["actions"][item["action"]]
        action = bpy.data.actions[spec_action["blender_action"]]
        if round(action.frame_range[1] - action.frame_range[0]) != spec_action["frames"]:
            raise ValueError(f"Catalog duration does not match {action.name}")
        strip = track.strips.new(action.name, item["start_frame"], action)
        strip.extrapolation = "NOTHING"
    scene.frame_set(1)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()))


if __name__ == "__main__":
    main()
