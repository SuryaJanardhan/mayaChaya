"""Render a five-second, full-body archer action from a licensed animated asset.

Blender 4.3: blender -b -t 2 --python-exit-code 1 --python
scripts/build_ranger_moment.py -- --asset PATH --output DIR [--frame N]
"""

import argparse
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def material(name, color, metallic=0, roughness=0.7, emission=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def cube(name, location, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def stage():
    ground = material("Slate courtyard", (0.065, 0.09, 0.105))
    stone = material("Weathered sandstone", (0.37, 0.26, 0.16))
    bronze = material("Target bronze", (0.34, 0.17, 0.055), metallic=0.65)
    ember = material("Impact ember", (1.0, 0.18, 0.025), emission=3)
    cube("Courtyard", (0, 0, -0.18), (200, 200, 0.30), ground)
    for x in (-4.3, -1.9, 1.6, 4.4):
        for y in (2.4,):
            cube("Court column", (x, y, 1.5), (0.35, 0.35, 3), stone)
            cube("Column cap", (x, y, 3.05), (0.55, 0.55, 0.18), stone)
    cube("Target stand", (2.3, 0.45, 1.1), (0.18, 0.18, 2.2), stone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.67, depth=0.13,
                                        location=(2.3, 0.30, 2.05), rotation=(radians(90), 0, 0))
    target = bpy.context.object
    target.name = "Archery target"
    target.data.materials.append(bronze)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.12,
                                         location=(2.3, 0.19, 2.05))
    impact = bpy.context.object
    impact.name = "Arrow impact"
    impact.data.materials.append(ember)
    for frame, scale in ((1, 0), (88, 0), (90, 1.8), (96, 0.35), (120, 0)):
        impact.scale = (scale,) * 3
        impact.keyframe_insert(data_path="scale", frame=frame)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=0.65,
                                        location=(0, 0, 1.85), rotation=(0, radians(90), 0))
    arrow = bpy.context.object
    arrow.name = "Released arrow"
    arrow.data.materials.append(stone)
    for frame, x, z, size in ((1, 0, 1.85, 0), (84, 0, 1.85, 0),
                              (86, 0.05, 1.85, 1), (90, 2.08, 2.05, 1),
                              (120, 2.08, 2.05, 1)):
        arrow.location = (x, 0.13, z)
        arrow.scale = (size,) * 3
        arrow.keyframe_insert(data_path="location", frame=frame)
        arrow.keyframe_insert(data_path="scale", frame=frame)


def actor(asset):
    bpy.ops.import_scene.gltf(filepath=str(asset))
    for name in ("Camera", "Light", "Cube", "Icosphere"):
        obj = bpy.data.objects.get(name)
        if obj:
            bpy.data.objects.remove(obj, do_unlink=True)
    rig = bpy.data.objects["CharacterArmature"]
    parent = bpy.data.objects.new("Archer path", None)
    bpy.context.scene.collection.objects.link(parent)
    rig.parent = parent
    parent.rotation_euler.z = radians(90)
    for frame, x in ((1, -3.0), (46, -0.75), (56, -0.55), (120, -0.55)):
        parent.location = (x, 0, 0)
        parent.keyframe_insert(data_path="location", frame=frame)
    for curve in parent.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "BEZIER"
    rig.animation_data.action = None
    track = rig.animation_data.nla_tracks.new()
    track.name = "Run, plant, draw, release"
    for name, start, end in (
        ("Run", 1, 45),
        ("Idle_Weapon", 45, 55),
        ("Bow_Draw", 55, 86),
        ("Bow_Shoot", 86, 102),
        ("Idle_Weapon", 102, 120),
    ):
        action = bpy.data.actions[f"{name}_CharacterArmature"]
        strip = track.strips.new(name, start, action)
        strip.frame_end = end
        strip.blend_in = 3 if start > 1 else 0
        strip.blend_out = 3 if end < 120 else 0
    return rig


def camera_lights():
    scene = bpy.context.scene
    camera_data = bpy.data.cameras.new("Wide action camera")
    camera = bpy.data.objects.new("Wide action camera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = (-1.4, -15, 5.5)
    aim(camera, (-1.4, 0, 1.5))
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 9.0
    for frame, x in ((1, -1.4), (55, 0.2), (120, 0.2)):
        camera.location.x = x
        camera.keyframe_insert(data_path="location", frame=frame)
    scene.camera = camera
    for name, location, color, energy, size in (
        ("Warm key", (-3, -4, 7), (1, 0.65, 0.37), 1100, 5),
        ("Cool fill", (2, -1, 5), (0.35, 0.55, 1), 650, 4),
        ("Rear rim", (0, 3, 5), (1, 0.58, 0.26), 900, 3),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.color = color
        data.shape = "DISK"
        data.size = size
        light = bpy.data.objects.new(name, data)
        scene.collection.objects.link(light)
        light.location = location
        aim(light, (0, 0, 1.5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--frame", type=int)
    parser.add_argument("--engine", choices=("BLENDER_EEVEE_NEXT", "CYCLES"),
                        default="BLENDER_EEVEE_NEXT")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    actor(args.asset.resolve())
    stage()
    camera_lights()
    scene.frame_start, scene.frame_end = 1, 120
    scene.render.fps = 24
    scene.render.engine = args.engine
    if args.engine == "CYCLES":
        scene.cycles.samples = 8
    else:
        scene.eevee.taa_render_samples = 8
        scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_x = 360
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(args.output.resolve() / "frame_")
    scene.world = bpy.data.worlds.new("Courtyard dusk")
    scene.world.color = (0.07, 0.08, 0.12)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve() / "ranger-moment.blend"))
    if args.frame:
        scene.frame_set(args.frame)
        scene.render.filepath = str(args.output.resolve() / f"review-{args.frame:03d}.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
