"""Create an adult Arjuna costume and look-review in Blender."""

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mayachaya"))
from scene import aim, light, material, mesh


TAU = math.tau


def read_source(directory):
    lock = json.loads((ROOT / "assets/arjuna-human.lock.json").read_text())
    files = {}
    for name, expected in lock["files"].items():
        path = directory / Path(name).name
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Source checksum mismatch for {path}")
        files[path.name] = path
    vertices, faces = [], defaultdict(list)
    group = None
    for line in files["base.obj"].read_text().splitlines():
        terms = line.split()
        if not terms:
            continue
        if terms[0] == "v":
            x, y, z = map(float, terms[1:4])
            vertices.append(Vector((x * 0.108, -z * 0.108, (y + 8.168) * 0.108)))
        elif terms[0] == "g":
            group = terms[1]
        elif terms[0] == "f":
            faces[group].append(tuple(int(item.split("/")[0]) - 1 for item in terms[1:]))
    morphs = {"asian-male-young.target": 0.83,
              "universal-male-young-maxmuscle-minweight.target": 0.37}
    for target, amount in morphs.items():
        for line in files[target].read_text().splitlines():
            fields = line.split()
            if not fields or fields[0].startswith("#"):
                continue
            vertex, x, y, z = fields
            vertices[int(vertex)] += Vector((float(x), -float(z), float(y))) * (0.108 * amount)
    rig = json.loads(files["default.mhskel"].read_text())
    weights = json.loads(files["default_weights.mhw"].read_text())["weights"]
    return vertices, faces, rig, weights


def polygon_object(name, vertices, faces, surface, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(surface)
    for face in data.polygons:
        face.use_smooth = smooth
    return obj


def fixed_group(name, indices, vertices, surface):
    used = sorted({vertex for face in indices for vertex in face})
    mapping = {number: index for index, number in enumerate(used)}
    obj = polygon_object(name, [vertices[i] for i in used],
                         [tuple(mapping[i] for i in face) for face in indices], surface)
    return obj, mapping


def make_rig(vertices, data, name):
    joints = {name: sum((vertices[i] for i in group), Vector()) / len(group)
              for name, group in data["joints"].items()}
    armature = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.show_in_front = True
    bpy.ops.object.mode_set(mode="EDIT")
    for name, element in data["bones"].items():
        bone = armature.edit_bones.new(name)
        bone.head = joints[element["head"]]
        bone.tail = joints[element["tail"]]
        if (bone.tail - bone.head).length < 0.0001:
            bone.tail.z += 0.002
    for name, element in data["bones"].items():
        bone = armature.edit_bones[name]
        if element["parent"]:
            bone.parent = armature.edit_bones[element["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def skin_body(body, mapping, rig, weights):
    used = set()
    for name, entries in weights.items():
        if name not in rig.data.bones:
            continue
        group = body.vertex_groups.new(name=name)
        for index, weight in entries:
            if index in mapping and weight > 0:
                group.add([mapping[index]], weight, "REPLACE")
                used.add(index)
    if used != mapping.keys():
        raise ValueError(f"{len(mapping.keys() - used)} skin vertices are missing weights")
    modifier = body.modifiers.new("MakeHuman skin weights", "ARMATURE")
    modifier.object = rig
    modifier.use_deform_preserve_volume = True
    body.parent = rig
    smooth = body.modifiers.new("Skin subdivision", "SUBSURF")
    smooth.levels = 1
    smooth.render_levels = 1
    for side, direction in (("L", 1), ("R", -1)):
        bone = rig.pose.bones[f"upperarm01.{side}"]
        local = bone.bone.matrix_local.to_3x3().inverted()
        # Lower the arms from the supplied MakeHuman rest pose.
        vector = bone.bone.tail_local - bone.bone.head_local
        angle_to_vertical = math.atan2(abs(vector.x), max(0.001, -vector.z))
        bone.rotation_quaternion = Quaternion(local @ Vector((0, 1, 0)),
                                              direction * max(0, angle_to_vertical - 0.22))


def line(name, points, surface, radius, cyclic=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 3
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for handle, point in zip(spline.points, points):
        handle.co = (*point, 1)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(surface)
    return obj


def elliptical(rx, ry, z, center_y=-0.033, count=96):
    return [(rx * math.cos(i * TAU / count), center_y + ry * math.sin(i * TAU / count), z)
            for i in range(count)]


def shell(name, rows, surface, thickness=0.003):
    count = len(rows[0])
    points = [point for row in rows for point in row]
    faces = [(r * count + i, r * count + (i + 1) % count,
              (r + 1) * count + (i + 1) % count, (r + 1) * count + i)
             for r in range(len(rows) - 1) for i in range(count)]
    obj = polygon_object(name, points, faces, surface)
    solid = obj.modifiers.new("Physical thickness", "SOLIDIFY")
    solid.thickness = thickness
    return obj


def skin_material():
    skin = material("Warm brown skin", (0.28, 0.119, 0.067))
    tree = skin.node_tree
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.50
    shader.inputs["Subsurface Weight"].default_value = 0.09
    shader.inputs["Subsurface Scale"].default_value = 0.021
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 79
    noise.inputs["Detail"].default_value = 2.0
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.004
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return skin


def groom():
    hair = material("Black hair", (0.022, 0.012, 0.008), 0.02)
    hair.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.64
    points = []
    for row in range(14):
        fraction = row / 13
        ring = []
        for index in range(100):
            angle = index * TAU / 100
            front = max(0, -math.sin(angle))
            back = max(0, math.sin(angle))
            lower = 1.678 + 0.068 * front - 0.045 * back
            z = 1.823 - fraction * (1.823 - lower)
            radius = math.sqrt(max(0.001, 1 - ((z - 1.70) / 0.126) ** 2))
            ripple = 1 + 0.021 * math.sin(angle * 19 + fraction * 4)
            ring.append((0.097 * radius * math.cos(angle) * ripple,
                         -0.051 + 0.107 * radius * math.sin(angle) * ripple, z))
        points.append(ring)
    shell("Fitted hair cap", points, hair)
    mesh("Tied hair", (0, 0.050, 1.763), (0.059, 0.065, 0.062), hair, "sphere")
    glint = material("Hair strand highlights", (0.038, 0.021, 0.012), 0.1)
    for index in range(0, 100, 3):
        line("Swept hair strand", [ring[(index + j // 2) % 100] for j, ring in enumerate(points)],
             glint, 0.00085)
    for sign in (-1, 1):
        mesh("Temple side lock", (sign * 0.088, -0.062, 1.653),
             (0.013, 0.027, 0.067), hair, "sphere")
    return hair


def face_details(groups, vertices, hair, gold):
    white = material("Warm sclera", (0.61, 0.55, 0.49))
    iris = material("Dark brown iris", (0.060, 0.025, 0.011))
    pupil = material("Pupil", (0.010, 0.006, 0.005))
    for side in ("l", "r"):
        obj, _ = fixed_group(f"Eye {side}", groups[f"helper-{side}-eye"], vertices, white)
        v = [item.co for item in obj.data.vertices]
        mid = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]
        x, y, z = mid[0], min(p.y for p in v), mid[2]
        mesh("Iris", (x, y + 0.001, z), (0.0063, 0.0025, 0.0063), iris, "sphere")
        mesh("Pupil", (x, y - 0.0013, z), (0.0026, 0.001, 0.00265), pupil, "sphere")
        sign = 1 if x > 0 else -1
        line("Eyebrow", [(sign * a, b, c) for a, b, c in (
            (.014, -.157, 1.684), (.025, -.160, 1.690), (.041, -.155, 1.692),
            (.054, -.144, 1.685))], hair, 0.0027)
        line("Gold earring", [(sign * .086, -.045 + .012 * math.cos(i * TAU / 36),
                               1.629 + .017 * math.sin(i * TAU / 36))
                              for i in range(36)], gold, 0.0026, True)


def garment_fitter(body):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(body, depsgraph)
    evaluated = body.evaluated_get(depsgraph)
    coordinates = [vert.co.copy() for vert in evaluated.data.vertices]

    def ring(height, clearance, count=96, side=0):
        points = [p for p in coordinates if abs(p.z - height) < .045
                  and (p.x * side > .03 if side else abs(p.x) < .165)]
        if side and not points:
            raise ValueError(f"Unable to fit cloth at height {height}")
        if side:
            x = (min(p.x for p in points)+max(p.x for p in points))/2
            y = (min(p.y for p in points)+max(p.y for p in points))/2
        else:
            x, y = 0, -.045
        origin = Vector((x, y, height))
        boundary = []
        for i in range(count):
            angle = i * TAU / count
            direction = Vector((math.cos(angle), math.sin(angle), 0))
            hit, _, _, _ = tree.ray_cast(origin, direction, .45)
            if hit is None:
                if not side:
                    raise ValueError(f"Garment ray missed the torso at height {height}")
                radius = max((point - origin).dot(direction) for point in points)
                hit = origin + max(radius, .045) * direction
            if not side and height > 1.34 and abs(hit.x) > .205:
                hit = origin + (.205 / abs(direction.x)) * direction
            boundary.append(hit + clearance * direction)
        return boundary

    return ring


def wardrobe(fitted):
    gold = material("Oxidized gold", (0.62, 0.322, 0.082), 0.72)
    light_gold = material("Chased gold edging", (0.74, 0.46, 0.14), 0.62)
    indigo = material("Indigo dyed textile", (0.033, 0.075, 0.22))
    ivory = material("Warm cotton dhoti", (0.54, 0.43, 0.30))
    red = material("Madder sash", (0.35, 0.052, 0.023))
    leather = material("Dyed leather underlayer", (0.127, 0.064, 0.037))
    highlights = material("Hammered bronze", (0.38, 0.188, 0.070), 0.66)

    # Continuous torso lining and narrow rows of overlapping bronze lamellae.
    torso_heights = [1.016 + index * .009 for index in range(42)]
    shell("Indigo torso lining", [fitted(z, .014) for z in torso_heights], indigo)
    for row in range(8):
        z = 1.058 + row * 0.044
        for column, point in enumerate(fitted(z, .022, count=34)):
            angle = TAU * column / 34
            plate = mesh("Lapped bronze scale", point, (0.019, 0.009, 0.0245),
                         gold if (row + column) % 4 else highlights)
            plate.rotation_euler.z = angle + math.pi / 2
    line("Braided chest edge", fitted(torso_heights[-1], .020), light_gold, 0.006, True)
    for side, sign in (("left", 1), ("right", -1)):
        shoulder = mesh(f"Indigo {side} shoulder cloth", (sign * .185, -.034, 1.424),
                        (.067, .087, .036), indigo, "sphere")
        shoulder.rotation_euler.y = sign * 0.18
        for offset in (0.0, 0.017, 0.032):
            line(f"{side} shoulder piping", [(sign * (0.143 + offset + 0.045*math.sin(i*math.pi/20)),
                  -.12 + .173*i/20, 1.431 + .033*math.sin(i*math.pi/20)) for i in range(21)],
                 light_gold, 0.0035)

    for side, sign in (("left", 1), ("right", -1)):
        rows = []
        for index in range(30):
            z = .115 + index * .022
            outline = fitted(z, .020, side=sign)
            center_x = sum(p.x for p in outline) / len(outline)
            center_y = sum(p.y for p in outline) / len(outline)
            rows.append([(p.x + .004*(1+math.cos(i*.92))*(p.x-center_x)/.13,
                          p.y + .005*(1+math.cos(i*.92))*(p.y-center_y)/.13, p.z)
                         for i,p in enumerate(outline)])
        shell(side + " pleated cotton", rows, ivory, 0.004)
        line(side + " dyed hem", rows[0], gold, 0.006, True)
    shell("Wrapped hip cloth", [elliptical(rx, ry, z) for rx, ry, z in (
        (.256,.151,.705),(.253,.153,.778),(.236,.151,.85),(.210,.149,.943),(.199,.146,1.013)
    )], ivory)
    line("Hip wrap gold edging", elliptical(.257,.152,.705), light_gold, .005, True)
    shell("Madder waist sash", [fitted(z, .033) for z in (1.009,1.026,1.046,1.063,1.082)], red)
    for z in (1.012, 1.025, 1.070, 1.081):
        line("Gold sash stripe", fitted(z, .037), light_gold, .0038, True)
    mesh("Garnet sash clasp", (-.072,-.209,1.048), (.035,.012,.030), light_gold, "gem")
    for panel, cloth in ((0, indigo), (1, red)):
        rows = []
        for column in range(34):
            t = column / 33
            x = -.084 + .15 * t + panel*.066
            rows.append([(x + shift, y + .013*math.cos(t*5*TAU), z + .015*math.sin(t*TAU))
                         for shift, y, z in ((0,-.201,1.071),(.022,-.215,.87),(.055,-.201,.61),(.088,-.166,.36+panel*.12))])
        points = [p for row in rows for p in row]
        faces = [(i*4+j,(i+1)*4+j,(i+1)*4+j+1,i*4+j+1) for i in range(33) for j in range(3)]
        polygon_object("Layered hanging sash", points, faces, cloth)
        line("Woven golden sash edge", rows[0], light_gold, .004)
        line("Woven golden sash edge", rows[-1], light_gold, .004)

    # The silhouette of the bow is staged at the side for look review.
    bow = [(0.425 + .088*math.cos(i*math.pi/72)**2 - .041*math.sin(i*TAU/72),
            -.064 - .020*math.sin(i*math.pi/72), .18 + i*1.27/72) for i in range(73)]
    line("Recurved bow", bow, leather, .012)
    line("Bow gold inlay", [(x-.004,y-.011,z) for x,y,z in bow], light_gold, .0029)
    line("Bow string", [bow[0],bow[-1]], ivory, .0015)
    return gold


def setup_and_render(out):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.resolution_x, scene.render.resolution_y = 560, 740
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.world = bpy.data.worlds.new("Dark studio")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (.11, .17, .26, 1)
    background.inputs["Strength"].default_value = .38
    floor = material("Slate backdrop", (.044, .070, .114))
    mesh("Studio cyclorama", (0, 0, -.077), (100,100,.075), floor)
    light("Soft warm key", "AREA", (-2.4,-3.4,3.2), (1,.81,.64), 340, 2.2, (0,0,1))
    light("Cool bounce", "AREA", (2.7,-2.0,1.8), (.57,.75,1), 180, 2, (0,0,1))
    light("Hair rim", "AREA", (1.2,1.95,2.9), (.66,.81,1), 390, 1.7, (0,0,1.3))
    camera_data = bpy.data.cameras.new("Look review camera")
    camera_data.type = "ORTHO"
    camera = bpy.data.objects.new("Look review camera", camera_data)
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    views = (
        ("front", (0,-4,1.04), (0,-.015,.91), 2.10),
        ("three-quarter", (2.6,-3.7,1.27), (0,-.015,.91), 2.10),
        ("profile", (4,0,1.11), (0,-.03,.91), 2.10),
        ("face", (0.78,-2.9,1.84), (0,-.065,1.655), .43),
    )
    for name, position, target, size in views:
        camera.location = position
        camera_data.ortho_scale = size
        aim(camera, target)
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "arjuna-look.blend"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.output.mkdir(parents=True, exist_ok=True)
    vertices, groups, skeleton, weights = read_source(args.source)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body, mapping = fixed_group("Adult Arjuna skin", groups["body"], vertices, skin_material())
    rig = make_rig(vertices, skeleton, "Arjuna | MakeHuman skeleton")
    skin_body(body, mapping, rig, weights)
    bpy.context.view_layer.update()
    gold = wardrobe(garment_fitter(body))
    hair = groom()
    face_details(groups, vertices, hair, gold)
    line("Restrained gold forehead fillet", [(0.100*math.cos(a), -.052 + .111*math.sin(a),
          1.759 - .011*max(0,-math.sin(a))) for a in (math.pi+i*math.pi/70 for i in range(71))],
         gold, .0033)
    jewel = material("Garnet", (.31,.022,.016), .33)
    mesh("Forehead ornament", (0,-.166,1.745), (.006,.004,.008), jewel, "gem")
    print(f"Arjuna source verified: {len(mapping)} skin vertices, {len(rig.data.bones)} bones", flush=True)
    setup_and_render(args.output.resolve())


if __name__ == "__main__":
    main()
