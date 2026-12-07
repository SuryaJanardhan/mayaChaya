"""Arjuna-inspired archery study using a licensed skeletal base."""

import argparse
from colorsys import hsv_to_rgb, rgb_to_hsv
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene import aim, build_scene, joint, material, mesh


def attach_rig(asset, scene, cue):
    existing = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(asset))
    imported = set(scene.objects) - existing
    rig, = (obj for obj in imported if obj.type == "ARMATURE")
    character = {obj for obj in imported if obj.type == "MESH" and obj.name.startswith("Rogue_")}
    if not character:
        raise ValueError("Rogue character meshes are missing")
    for obj in imported:
        if obj.type == "MESH" and obj not in character:
            obj.hide_render = True
    for obj in list(scene.objects["Traveler root"].children_recursive):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.objects.remove(scene.objects["Traveler root"], do_unlink=True)

    animation = rig.animation_data
    animation.action = None
    for track in list(animation.nla_tracks):
        animation.nla_tracks.remove(track)
    idle = bpy.data.actions["Idle_Rig"]
    interact = bpy.data.actions["2H_Ranged_Aiming_Rig"]
    track = animation.nla_tracks.new()
    idle_strip = track.strips.new("Idle loop", 1, idle)
    idle_strip.repeat = 1 + scene.frame_end / (idle_strip.action_frame_end - idle_strip.action_frame_start)
    idle_strip.frame_end = scene.frame_end + 1
    gesture_track = animation.nla_tracks.new()
    gesture = gesture_track.strips.new("Crystal gesture", cue - 4, interact)
    gesture.blend_in = 4
    gesture.blend_out = 6
    gesture.repeat = 2
    gesture.extrapolation = "NOTHING"

    scene.frame_set(1)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    corners = []
    for obj in character:
        evaluated = obj.evaluated_get(depsgraph)
        corners.extend(evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box)
    bottom = min(point.z for point in corners)
    height = max(point.z for point in corners) - bottom
    if height < 0.01:
        raise ValueError("Imported character height could not be measured")
    pivot = joint("Traveler blocking", (0, 0, 0))
    imported_transform = rig.matrix_world.copy()
    rig.parent = pivot
    rig.matrix_world = imported_transform
    scale = 1.72 / height
    pivot.scale = (scale,) * 3
    pivot.location = (-0.56, -0.18, 0.04 - bottom * scale)
    for frame, degrees in ((1, -10), (12, -10), (47, 49), (60, 58), (120, 56)):
        pivot.rotation_euler.z = math.radians(degrees)
        pivot.keyframe_insert("rotation_euler", frame=frame)

    scene.frame_set(1)
    return rig, character


def worn_palette(character):
    images = {node.image for obj in character for mat in obj.data.materials if mat
              for node in mat.node_tree.nodes if node.type == "TEX_IMAGE" and node.image}
    for image in images:
        pixels = list(image.pixels)
        for offset in range(0, len(pixels), 4):
            red, green, blue = pixels[offset:offset + 3]
            hue, saturation, value = rgb_to_hsv(red, green, blue)
            if 0.23 < hue < 0.53 and saturation > 0.21:
                pixels[offset:offset + 3] = hsv_to_rgb(0.066, saturation * 0.91, value * 0.92)
        image.pixels[:] = pixels
        image.update()


def accessory(name, rig, bone, points, surface, thickness):
    # Author accessory points as world-space offsets at the first pose.
    anchor = rig.matrix_world @ rig.pose.bones[bone].head
    path = bpy.data.curves.new(name, "CURVE")
    path.dimensions = "3D"
    path.resolution_u = 12
    path.bevel_depth = thickness
    path.bevel_resolution = 3
    spline = path.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, offset in zip(spline.points, points):
        point.co = (*(anchor + Vector(offset)), 1)
    obj = bpy.data.objects.new(name, path)
    bpy.context.collection.objects.link(obj)
    path.materials.append(surface)
    parent_matrix = rig.matrix_world @ rig.pose.bones[bone].matrix
    parent_matrix.translation = rig.matrix_world @ rig.pose.bones[bone].tail
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    obj.matrix_parent_inverse = parent_matrix.inverted()


def dress_archer(rig, character):
    worn_palette(character)
    gold = material("Archer gold", (0.76, 0.42, 0.07), 0.56)
    wood = material("Lacquered bow", (0.36, 0.10, 0.024), 0.15)
    cord = material("Bowstring", (0.56, 0.40, 0.19))
    bow = [(0.16 * (math.cos(i * math.pi / 12) ** 2), -0.05,
            -0.48 + 0.96 * i / 12) for i in range(13)]
    accessory("Recurved bow", rig, "hand.l", bow, wood, 0.032)
    accessory("Bow grip", rig, "hand.l", [(0, -0.05, -0.09), (0, -0.05, 0.09)], gold, 0.037)
    accessory("Bowstring", rig, "hand.l", [bow[0], bow[-1]], cord, 0.007)
    front_angles = [math.pi + i * math.pi / 24 for i in range(25)]
    headband = [(0.492 * math.cos(angle), 0.464 * math.sin(angle) - 0.032,
                 0.49 + 0.090 * -math.sin(angle)) for angle in front_angles]
    accessory("Gold diadem", rig, "head", headband, gold, 0.027)
    accessory("Diadem crest", rig, "head",
              [(-0.117, -0.467, 0.552), (0, -0.484, 0.689),
               (0.117, -0.467, 0.552), (0, -0.499, 0.542),
               (-0.117, -0.467, 0.552)], gold, 0.026)
    ruby = material("Diadem red enamel", (0.66, 0.045, 0.023), 0.13)
    accessory("Diadem enamel", rig, "head", [(0, -0.507, 0.57), (0, -0.496, 0.619)],
              ruby, 0.025)
    for bone in ("upperarm.l", "upperarm.r"):
        ring = [(0.096 * math.cos(i * math.tau / 24), 0.094 * math.sin(i * math.tau / 24), -0.095)
                for i in range(25)]
        accessory("Gold armlet " + bone, rig, bone, ring, gold, 0.022)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", type=Path)
    parser.add_argument("frames_dir", type=Path)
    parser.add_argument("asset", type=Path)
    parser.add_argument("frames", nargs="+", type=int)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    config = json.loads(args.config.read_text())
    scene = build_scene(config)
    rig, character = attach_rig(args.asset, scene, config["cue_frame"])
    dress_archer(rig, character)
    target = scene.objects["Floating crystal"]
    target.name = "Symbolic focus point"
    target.scale *= 0.16
    target.location = (0.70, 0.18, 1.64)
    hardwood = material("Training target wood", (0.29, 0.12, 0.039))
    mesh("Target post", (0.68, 0.40, 1.00), (0.052, 0.052, 0.32), hardwood)
    mesh("Bird target perch", (0.68, 0.40, 1.33), (0.31, 0.07, 0.027), hardwood)
    body = mesh("Carved bird body", (0.75, 0.37, 1.47), (0.20, 0.115, 0.125), hardwood, "sphere")
    body.rotation_euler.y = -0.25
    mesh("Carved bird head", (0.64, 0.36, 1.61), (0.117, 0.097, 0.105), hardwood, "sphere")
    beak = mesh("Carved bird beak", (0.524, 0.35, 1.60), (0.084, 0.042, 0.039), hardwood, "gem")
    beak.rotation_euler.y = -0.13
    tail = mesh("Carved bird tail", (0.91, 0.39, 1.52), (0.15, 0.055, 0.033), hardwood, "gem")
    tail.rotation_euler.y = -0.35
    target.location = (0.61, 0.272, 1.634)
    target.scale *= 0.72
    scene.objects["Crystal light"].location = (0.61, 0.12, 1.63)
    for key in scene.objects["Crystal light"].data.animation_data.action.fcurves:
        for point in key.keyframe_points:
            point.co.y *= 0.36
            point.handle_left.y *= 0.36
            point.handle_right.y *= 0.36


    # A tighter portrait centers the exchange between the traveler and the crystal.
    for frame, position, target in ((1, (-0.16, -4.62, 1.90), (-0.03, 0.32, 1.22)),
                                     (120, (-0.25, -4.12, 1.80), (-0.08, 0.23, 1.21))):
        scene.camera.location = position
        aim(scene.camera, target)
        scene.camera.keyframe_insert("location", frame=frame)
        scene.camera.keyframe_insert("rotation_euler", frame=frame)
    amber = material("Etched amber", (0.7, 0.24, 0.035), 0.24, 0.7)
    for index in range(16):
        angle = index * math.tau / 16
        marker = mesh("Etched court seal",
                      (0.68 + 0.60 * math.cos(angle), 0.4 + 0.60 * math.sin(angle), 0.047),
                      (0.042, 0.014, 0.008), amber)
        marker.rotation_euler.z = angle + math.pi / 2
    scene.objects["Warm key"].data.energy = 640
    scene.objects["Rim"].data.color = (0.47, 0.82, 1.0)

    for frame in args.frames:
        scene.frame_set(frame)
        pending = args.frames_dir / f".{frame:04d}.png"
        scene.render.filepath = str(pending)
        bpy.ops.render.render(write_still=True)
        pending.replace(args.frames_dir / f"{frame:04d}.png")


if __name__ == "__main__":
    main()
