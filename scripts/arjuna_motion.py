"""Pose animation for the adult MakeHuman Arjuna look, at 24 fps."""

import math

import bpy
from mathutils import Quaternion, Vector


# Seconds, chin pitch, targetward yaw, left reach, right settle, breathing.
BEATS = (
    (0, 2, -6, 0, 0, 0),
    (5, 1, -3, 0, 0, 1),
    (11, 1, -2, 0, 0, -1),
    (17, 2, 5, 0, 0, 0),
    (21, -1, 16, 0, 0, 1),
    (26, -3, 25, 0.06, 0.07, 0),
    (30, -4, 26, 0.48, 0.35, -1),
    (35, -4, 29, 0.96, 0.80, 0),
    (38, -3, 29, 1, 1, 0),
    (44, -3, 29, 0.99, 0.98, 0),
    (49, -3, 29, 1, 1, -1),
    (53, -1, 23, 0.77, 0.57, 0),
    (57, 2, 12, 0.16, 0.12, 1),
    (59.96, 2, 9, 0, 0, 0),
)

HEAD_OBJECTS = (
    "Fitted hair cap", "Tied hair", "Swept hair strand", "Temple side lock",
    "Eyebrow", "Gold earring", "Restrained gold forehead fillet", "Forehead ornament",
)

BOW_NAMES = ("Recurved bow", "Bow gold inlay", "Bow string")
AXIS_X = Vector((1, 0, 0))
AXIS_Y = Vector((0, 1, 0))
AXIS_Z = Vector((0, 0, 1))


def bind_to_bone(obj, rig, name):
    """Parent an existing posed object while retaining its world transform."""
    if obj.parent == rig and obj.parent_type == "BONE" and obj.parent_bone == name:
        return
    transform = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = name
    bpy.context.view_layer.update()
    obj.matrix_world = transform


def attach_face(rig, scene):
    for obj in scene.objects:
        stem = obj.name.rsplit(".", 1)[0] if obj.name.rsplit(".", 1)[-1].isdigit() else obj.name
        if stem in HEAD_OBJECTS:
            bind_to_bone(obj, rig, "head")
        elif stem in {"Eye l", "Eye r", "Iris", "Pupil"}:
            center = obj.matrix_world.translation.x
            if stem.startswith("Eye "):
                center = sum((obj.matrix_world @ vertex.co).x for vertex in obj.data.vertices)
            bind_to_bone(obj, rig, "eye.L" if center >= 0 else "eye.R")


def grip_bands(grip):
    """Mark the gripping surface with a dark wrap and two narrow collars."""
    leather = bpy.data.materials.get("Dyed leather underlayer")
    metal = bpy.data.materials.get("Chased gold edging")
    for name, height, radius, thickness, surface in (
        ("Bow grip | leather", 0, 0.020, 0.095, leather),
        ("Bow grip | upper collar", 0.048, 0.021, 0.009, metal),
        ("Bow grip | lower collar", -0.048, 0.021, 0.009, metal),
    ):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=thickness)
        band = bpy.context.object
        band.name = name
        band.parent = grip
        band.location = (0, 0, height)
        if surface:
            band.data.materials.append(surface)
        bevel = band.modifiers.new("Soft wrap edge", "BEVEL")
        bevel.width = 0.002
        bevel.segments = 2


def bow_control(rig, scene):
    bow = scene.objects.get(BOW_NAMES[0])
    if not bow:
        return None
    existing = scene.objects.get("Arjuna | bow grip")
    if existing:
        return existing
    points = bow.data.splines[0].points
    grip_point = bow.matrix_world @ points[len(points) // 2].co.to_3d()
    fingers = rig.pose.bones
    index = fingers["finger2-1.L"].head
    middle = fingers["finger3-1.L"].head
    thumb = fingers["finger1-2.L"].tail
    palm_center = index.lerp(middle, 0.35).lerp(thumb, 0.40)
    palm_center.x -= 0.006
    anchor = bpy.data.objects.new("Arjuna | palm anchor", None)
    scene.collection.objects.link(anchor)
    anchor.location = rig.matrix_world @ palm_center
    bpy.context.view_layer.update()
    bind_to_bone(anchor, rig, "wrist.L")
    grip = bpy.data.objects.new("Arjuna | bow grip", None)
    scene.collection.objects.link(grip)
    grip.empty_display_size = 0.035
    track = grip.constraints.new("COPY_LOCATION")
    track.name = "Bow follows left grip"
    track.target = anchor
    bpy.context.view_layer.update()
    for name in BOW_NAMES:
        obj = scene.objects.get(name)
        if obj:
            transform = obj.matrix_world.copy()
            transform.translation += grip.matrix_world.translation - grip_point
            obj.parent = grip
            bpy.context.view_layer.update()
            obj.matrix_world = transform
    grip_bands(grip)
    return grip


def pose_rotation(bone, base, axes):
    basis = bone.bone.matrix_local.to_3x3().inverted()
    rotation = base.copy()
    for axis, degrees in axes:
        if degrees:
            rotation @= Quaternion(basis @ axis, math.radians(degrees))
    return rotation


def animate(rig, scene):
    """Author one 60-second blocking action and return ranges for shot reviews."""
    scene.render.fps = 24
    scene.render.fps_base = 1
    scene.frame_start = 1
    scene.frame_end = 1440
    scene.frame_set(1)
    bones = rig.pose.bones
    controlled = {
        name: bones[name].rotation_quaternion.copy()
        for name in ("head", "neck03", "spine01", "eye.L", "eye.R", "upperarm01.L",
                     "upperarm01.R", "lowerarm01.L", "lowerarm01.R")
    }
    fingers = {}
    for digit in range(1, 6):
        for segment in range(1, 4):
            name = f"finger{digit}-{segment}.L"
            bone = bones.get(name)
            if bone:
                direction = (bone.tail - bone.head).normalized()
                curl_direction = Vector((0.42, -0.22, -0.83)) if digit == 1 else Vector((-1, -0.25, 0))
                axis = direction.cross(curl_direction)
                if axis.length > 0.001:
                    local_axis = bone.matrix.to_3x3().inverted() @ axis.normalized()
                    fingers[name] = (bone.rotation_quaternion.copy(), local_axis, digit, segment)

    attach_face(rig, scene)
    grip = bow_control(rig, scene)
    for seconds, pitch, yaw, reach, settle, breath in BEATS:
        frame = min(1440, 1 + round(seconds * 24))
        rotations = {
            "head": ((AXIS_Z, yaw * 0.78), (AXIS_X, pitch)),
            "neck03": ((AXIS_Z, yaw * 0.22),),
            "spine01": ((AXIS_X, breath * 0.6),),
            "eye.L": ((AXIS_Z, min(5, yaw * .22)),),
            "eye.R": ((AXIS_Z, min(5, yaw * .22)),),
            "upperarm01.L": ((AXIS_Y, -33 * reach), (AXIS_X, -39 * reach)),
            "lowerarm01.L": ((AXIS_X, 19 * reach), (AXIS_Z, 19 * reach)),
            "upperarm01.R": ((AXIS_X, -24 * settle), (AXIS_Y, 4 * settle)),
            "lowerarm01.R": ((AXIS_X, -29 * settle), (AXIS_Z, 28 * settle)),
        }
        for name, axes in rotations.items():
            bones[name].rotation_quaternion = pose_rotation(bones[name], controlled[name], axes)
            bones[name].keyframe_insert("rotation_quaternion", frame=frame, group=name)
        for name, (base, axis, digit, segment) in fingers.items():
            closed = (26, 24, 18) if digit == 1 else (57, 69, 37)
            flex = closed[segment - 1] * (0.92 + 0.08 * reach)
            bones[name].rotation_quaternion = base @ Quaternion(axis, math.radians(flex))
            bones[name].keyframe_insert("rotation_quaternion", frame=frame, group="Left-hand grip")
        if grip:
            grip.rotation_euler = (math.radians(-7 - 5 * reach), math.radians(-10 + 7 * reach),
                                   math.radians(10 + 19 * reach))
            grip.keyframe_insert("rotation_euler", frame=frame)

    if rig.animation_data.action:
        rig.animation_data.action.name = "Arjuna | focus, raise, hold and settle"
    scene.frame_set(1)
    return {"rest": 1, "focus": 505, "raise": 721, "hold": 913, "settle": 1369, "end": 1440}
