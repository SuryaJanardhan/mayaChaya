"""Blender scene for the original traveler proof fixture."""

import argparse
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector


def material(name, color, metallic=0, emission=0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    shader = result.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.48
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = emission
    return result


def mesh(name, location, scale, surface, shape="cube", parent=None):
    if shape == "cube":
        bpy.ops.mesh.primitive_cube_add(size=2)
    elif shape == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12)
    elif shape == "gem":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=2)
    obj = bpy.context.object
    obj.name = name
    obj.parent = parent
    obj.location = location
    obj.scale = scale
    obj.data.materials.append(surface)
    if shape == "cube":
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel = obj.modifiers.new("Worn edges", "BEVEL")
        bevel.width = min(scale) * 0.18
        bevel.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    elif shape == "sphere":
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def joint(name, location, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def light(name, kind, position, color, energy, size, target=None):
    data = bpy.data.lights.new(name, kind)
    data.color = color
    data.energy = energy
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    else:
        data.shadow_soft_size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    if target is not None:
        aim(obj, target)
    return obj


def build_scene(config):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    rng = random.Random(config["seed"])
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = config["samples"]
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.cycles.use_denoising = False
    scene.cycles.seed = config["seed"]
    scene.render.resolution_x = config["width"]
    scene.render.resolution_y = config["height"]
    scene.render.resolution_percentage = 100
    scene.render.fps = config["fps"]
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.frame_start = 1
    scene.frame_end = config["frames"]
    scene.view_settings.view_transform = "AgX"
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.10, 0.17, 0.28, 1)
    background.inputs["Strength"].default_value = 0.28

    stone = material("Slate", (0.11, 0.15, 0.19))
    rubble = material("Weathered teal stone", (0.19, 0.24, 0.27))
    brass = material("Old brass", (0.62, 0.34, 0.09), 0.65)
    cloth = material("Indigo cloak", (0.08, 0.13, 0.25))
    scarf = material("Vermilion sash", (0.48, 0.08, 0.035))
    mask = material("Porcelain mask", (0.58, 0.42, 0.25), 0.22)
    dark = material("Ink", (0.022, 0.03, 0.044))
    crystal = material("Turquoise crystal", (0.05, 0.82, 0.60), 0.20, 0.15)
    inlay = material("Seal inlay", (0.08, 0.38, 0.34), 0.25, 0.25)

    mesh("Ruined court", (0, 0, -0.17), (14, 14, 0.16), stone)
    for x in range(-4, 5):
        for y in range(-3, 6):
            tile = mesh("Court slab", (0.66 * x, 0.72 * y, -0.008),
                        (0.316, 0.344, 0.045), rubble if rng.random() > 0.63 else stone)
            tile.rotation_euler.z = rng.uniform(-0.025, 0.025)
    for x, y, height in ((-2.05, 1.5, 3.5), (2.0, 1.8, 3.6), (-2.9, 4, 4.7),
                         (1.0, 4.7, 3.8), (-0.35, 5.5, 5.7)):
        mesh("Column plinth", (x, y, 0.12), (0.42, 0.40, 0.12), rubble)
        for course in range(int(height / 0.42)):
            block = mesh("Column course", (x, y, 0.44 + 0.42 * course),
                         (0.25, 0.25, 0.199), stone if course % 3 else rubble)
            block.rotation_euler.z = rng.uniform(-0.12, 0.12)
            if course % 3 == 1:
                mesh("Column inlay", (x, y - 0.255, 0.44 + 0.42 * course),
                     (0.06, 0.014, 0.11), brass)
    for index in range(20):
        x = rng.choice((-1, 1)) * rng.uniform(1.7, 3.8)
        obj = mesh("Fallen stone", (x, rng.uniform(-2, 4), 0.09),
                   (0.12, 0.16, rng.uniform(0.05, 0.16)), rubble, "gem")
        obj.rotation_euler.z = index

    mesh("Reliquary base", (0.68, 0.40, 0.16), (0.46, 0.46, 0.13), stone, "cylinder")
    mesh("Reliquary body", (0.68, 0.40, 0.42), (0.34, 0.34, 0.24), rubble, "cylinder")
    mesh("Gold seal", (0.68, 0.40, 0.68), (0.40, 0.40, 0.045), brass, "cylinder")
    mesh("Seal face", (0.68, 0.40, 0.73), (0.30, 0.30, 0.018), inlay, "cylinder")
    gem = mesh("Floating crystal", (0.68, 0.40, 1.04), (0.22, 0.22, 0.43), crystal, "gem")
    for index in range(8):
        angle = index * math.tau / 8
        position = (0.68 + 0.29 * math.cos(angle), 0.40 + 0.29 * math.sin(angle), 0.762)
        mesh("Seal mark", position, (0.026, 0.026, 0.018), brass, "gem")

    hips = joint("Traveler root", (-0.65, -0.16, 0))
    torso = joint("Torso pivot", (0, 0, 0.76), hips)
    mesh("Tunic", (0, 0, 0.38), (0.27, 0.17, 0.40), cloth, "sphere", torso)
    mesh("Sash", (0, 0, 0.13), (0.28, 0.17, 0.075), scarf, "cylinder", torso)
    mesh("Clasp", (0.09, -0.18, 0.20), (0.075, 0.034, 0.072), brass, "gem", torso)
    cape = mesh("Shoulder cloak", (0, 0.14, 0.21), (0.29, 0.106, 0.54), cloth, "sphere", torso)
    cape.rotation_euler.x = -0.18
    neck = joint("Neck pivot", (0, 0, 0.75), torso)
    mesh("Hood", (0, 0, 0.20), (0.23, 0.19, 0.27), cloth, "sphere", neck)
    mesh("Face mask", (0, -0.14, 0.18), (0.16, 0.080, 0.179), mask, "sphere", neck)
    for side in (-1, 1):
        mesh("Eye slit", (side * 0.058, -0.209, 0.211), (0.033, 0.013, 0.012),
             dark, "sphere", neck)
        mesh("Boot", (side * 0.13, -0.037, 0.17), (0.105, 0.145, 0.15), dark, "sphere", hips)
        mesh("Trouser", (side * 0.13, 0, 0.48), (0.12, 0.11, 0.31), cloth, "sphere", hips)
        arm = joint("Shoulder pivot", (side * 0.234, 0, 0.56), torso)
        arm.rotation_euler.y = -side * 0.17
        mesh("Sleeve", (0, 0, -0.16), (0.099, 0.095, 0.218), scarf, "sphere", arm)
        mesh("Glove", (0, 0, -0.36), (0.070, 0.07, 0.095), dark, "sphere", arm)
        if side == 1:
            for frame, angle in ((1, -0.17), (48, -0.17), (72, -0.65), (120, -0.54)):
                arm.rotation_euler.y = angle
                arm.keyframe_insert("rotation_euler", frame=frame)

    for frame, angle in ((1, -22), (16, -22), (48, 62), (120, 72)):
        torso.rotation_euler.z = math.radians(angle)
        torso.keyframe_insert("rotation_euler", frame=frame)
    for frame, angle in ((1, -5), (15, 18), (45, 32), (120, 27)):
        neck.rotation_euler.z = math.radians(angle)
        neck.keyframe_insert("rotation_euler", frame=frame)

    light("Warm key", "AREA", (-3, -3.6, 5.2), (1, 0.66, 0.36), 480, 3, (0, 0, 1))
    light("Cool fill", "AREA", (2, -1.6, 4), (0.43, 0.69, 1), 265, 3, (0, 0, 1))
    light("Rim", "AREA", (0, 3, 3.7), (0.36, 0.72, 1), 530, 2.4, (0, 0, 1))
    bounce = light("Crystal light", "POINT", (0.68, 0.26, 1.23), (0.10, 1, 0.63), 4, 0.25)
    emission = crystal.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    cue = config["cue_frame"]
    for frame, intensity, energy in ((1, 0.15, 4), (cue - 1, 0.15, 4),
                                      (cue, 4, 105), (cue + 12, 2.8, 65), (120, 2.8, 65)):
        emission.default_value = intensity
        emission.keyframe_insert("default_value", frame=frame)
        bounce.data.energy = energy
        bounce.data.keyframe_insert("energy", frame=frame)
    gem.rotation_euler.z = 0.0
    gem.keyframe_insert("rotation_euler", frame=1)
    gem.rotation_euler.z = math.radians(100)
    gem.keyframe_insert("rotation_euler", frame=120)
    scene.use_nodes = True
    nodes = scene.node_tree.nodes
    nodes.clear()
    source = nodes.new("CompositorNodeRLayers")
    glow = nodes.new("CompositorNodeGlare")
    glow.glare_type = "FOG_GLOW"
    glow.threshold = 1.5
    output = nodes.new("CompositorNodeComposite")
    scene.node_tree.links.new(source.outputs["Image"], glow.inputs["Image"])
    scene.node_tree.links.new(glow.outputs["Image"], output.inputs["Image"])

    camera_data = bpy.data.cameras.new("Portrait camera")
    camera_data.lens = 35
    camera = bpy.data.objects.new("Portrait camera", camera_data)
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    for frame, position, target in ((1, (0.1, -5.0, 2.45), (0, 0.2, 1.2)),
                                     (120, (-0.26, -4.12, 2.12), (0, 0.15, 1.29))):
        camera.location = position
        aim(camera, target)
        camera.keyframe_insert("location", frame=frame)
        camera.keyframe_insert("rotation_euler", frame=frame)
    return scene


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", type=Path)
    parser.add_argument("frames_dir", type=Path)
    parser.add_argument("frames", nargs="+", type=int)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    scene = build_scene(json.loads(args.config.read_text()))
    for frame in args.frames:
        scene.frame_set(frame)
        pending = args.frames_dir / f".{frame:04d}.png"
        scene.render.filepath = str(pending)
        bpy.ops.render.render(write_still=True)
        pending.replace(args.frames_dir / f"{frame:04d}.png")


if __name__ == "__main__":
    main()
