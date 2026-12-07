"""Publish an editable, shot-independent Arjuna hero collection in Blender."""

import argparse
from math import radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arjuna_motion import attach_face, bind_to_bone
from build_arjuna_look import line, mesh, material, aim, light


STUDIO_OBJECTS = {"Studio cyclorama", "Soft warm key", "Cool bounce", "Hair rim", "Look review camera"}


def weather_material(name, colors, scale, roughness, bump_strength, bump_mm):
    tree = bpy.data.materials[name].node_tree
    shader = tree.nodes.get("Principled BSDF")
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 3.0
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .18
    ramp.color_ramp.elements[0].color = (*colors[0], 1)
    ramp.color_ramp.elements[1].position = .82
    ramp.color_ramp.elements[1].color = (*colors[1], 1)
    grain = tree.nodes.new("ShaderNodeBump")
    grain.inputs["Strength"].default_value = bump_strength
    grain.inputs["Distance"].default_value = bump_mm / 1000
    tree.links.new(tex.outputs["Fac"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
    tree.links.new(tex.outputs["Fac"], grain.inputs["Height"])
    tree.links.new(grain.outputs[0], shader.inputs["Normal"])
    shader.inputs["Roughness"].default_value = roughness


def finish_costume():
    weather_material("Oxidized gold", ((.21,.090,.032), (.54,.279,.095)), 48, .49, .18, 1.8)
    weather_material("Hammered bronze", ((.098,.055,.025), (.32,.145,.047)), 63, .46, .23, 1.8)
    weather_material("Indigo dyed textile", ((.025,.042,.083), (.062,.105,.194)), 66, .77, .19, 1.4)
    weather_material("Warm cotton dhoti", ((.36,.267,.154), (.65,.535,.346)), 85, .80, .17, .95)
    weather_material("Madder sash", ((.21,.037,.022), (.46,.100,.049)), 68, .74, .16, 1.2)
    weather_material("Dyed leather underlayer", ((.055,.027,.017), (.17,.081,.039)), 49, .64, .18, 1.5)
    gold = bpy.data.materials["Chased gold edging"]
    leather = bpy.data.materials["Dyed leather underlayer"]
    red = material("Garnet glass inset", (.29,.018,.012), .38)
    for side in (-1, 1):
        for column in range(3):
            x = side * (.147 + .016 * column)
            line("Shoulder stitch", [(x, -.098 + .024 * index, 1.459 + .012 * sin(index * .5))
                                    for index in range(8)], gold, .0015)
        line("Armor strap", [(side*x,y,z) for x,y,z in (
            (.115,-.155,1.322),(.121,-.144,1.397),(.135,-.110,1.455),
            (.145,-.046,1.486),(.144,.019,1.477),(.124,.072,1.410)
        )], leather, .009)
    mesh("Sash clasp stone", (-.072,-.222,1.048),(.022,.009,.019),red,"gem")


def groom_detail(rig):
    dark = bpy.data.materials["Black hair"]
    shade = material("Loose dark hair", (.020,.014,.011), .02)
    shade.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = .55
    for side in (-1, 1):
        for index in range(7):
            offset = index * .0015
            points = [(side * x, y, z) for x,y,z in (
                (.049+offset,-.100,1.790),(.070+offset,-.112,1.763),
                (.086+offset,-.099,1.723),(.093+offset,-.081,1.686),
                (.092+offset,-.072,1.640),(.085+offset,-.068,1.607+.004*index)
            )]
            lock = line("Swept temple lock", points, dark if index % 3 else shade, .0014)
            spline = lock.data.splines[0]
            for point, radius in zip(spline.points, (.4,.85,1.0,.88,.51,.08)):
                point.radius = radius
            bind_to_bone(lock, rig, "head")


def make_action(scene, rig, name, keys):
    scene.frame_set(1)
    animation = rig.animation_data_create()
    animation.action = None
    for bone_name in ("head", "neck03", "eye.L", "eye.R"):
        bone = rig.pose.bones[bone_name]
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = (1, 0, 0, 0)
    action = bpy.data.actions.new(name)
    animation.action = action
    for frame, yaw, pitch in keys:
        for bone_name, share in (("head", .76), ("neck03", .24), ("eye.L", .22), ("eye.R", .22)):
            bone = rig.pose.bones[bone_name]
            local = bone.bone.matrix_local.to_3x3().inverted()
            up, right = local @ Vector((0,0,1)), local @ Vector((1,0,0))
            bone.rotation_quaternion = (
                Quaternion(up, radians(yaw * share)) @ Quaternion(right, radians(pitch * share))
            )
            bone.keyframe_insert("rotation_quaternion", frame=frame, group=bone_name)
    action.use_fake_user = True
    action.asset_mark()
    animation.action = None
    for bone_name in ("head", "neck03", "eye.L", "eye.R"):
        rig.pose.bones[bone_name].rotation_quaternion = (1, 0, 0, 0)
    return action


def isolate_asset(scene):
    hero = bpy.data.collections.new("Arjuna_Hero_v1")
    scene.collection.children.link(hero)
    hero.asset_mark()
    prop = bpy.data.collections.new("Arjuna_Bow_v1")
    scene.collection.children.link(prop)
    prop.asset_mark()
    for obj in list(scene.objects):
        if obj.name in STUDIO_OBJECTS:
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        target = prop if obj.name in {"Recurved bow", "Bow gold inlay", "Bow string"} else hero
        target.objects.link(obj)
        for collection in list(obj.users_collection):
            if collection != target:
                collection.objects.unlink(obj)
    prop.hide_render = True
    prop.hide_viewport = True
    return hero


def studio(scene):
    floor = material("Asset review slate", (.025,.044,.069))
    mesh("Asset review floor", (0,0,-.08), (200,200,.074), floor)
    light("Soft side key", "AREA", (-1.8,-2.8,2.6), (1,.75,.52), 238, 1.65, (0,0,1.23))
    light("Cool fill", "AREA", (2.2,-1.4,1.96), (.51,.67,1), 84, 2.1, (0,0,1.30))
    light("Shoulder rim", "AREA", (1,1.4,2.2), (1,.57,.25), 210, 1.15, (0,0,1.52))
    data = bpy.data.cameras.new("Asset review camera")
    data.type = "ORTHO"
    camera = bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = 480, 640
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    return camera


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    rig = scene.objects["Arjuna | MakeHuman skeleton"]
    finish_costume()
    attach_face(rig, scene)
    groom_detail(rig)
    collection = isolate_asset(scene)
    collection.asset_data.description = "Adult Arjuna, weathered bronze and indigo wardrobe. Head and eye actions."
    rig["asset_id"] = "character.arjuna.v1"
    scene.render.fps = 24
    make_action(scene, rig, "Arjuna_QuietHold", ((1,0,0),(13,.8,.5),(25,0,0)))
    focus = make_action(scene, rig, "Arjuna_FocusRight", ((1,0,0),(7,2,.3),(24,-15,-2),(37,-13,-1),(49,-13,-1)))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "arjuna-hero-v1.blend"))
    camera = studio(scene)
    for label, pos, target, size, frame in (
        ("silhouette", (2.4,-4.3,1.39), (0,-.02,.92), 2.10, 1),
        ("focus", (.63,-3.55,1.82), (0,-.066,1.65), .60, 32),
    ):
        rig.animation_data.action = focus if frame != 1 else None
        scene.frame_set(frame)
        camera.location = pos
        aim(camera, target)
        camera.data.ortho_scale = size
        scene.render.filepath = str(output / f"{label}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
