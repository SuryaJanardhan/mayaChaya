"""Render resumable shots for the one-minute Arjuna film in Blender."""

import argparse
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mayachaya"))
from scene import aim, light, material, mesh

from arjuna_shots import SHOTS


def clear_studio(scene):
    for name in ("Studio cyclorama", "Soft warm key", "Cool bounce", "Hair rim"):
        obj = scene.objects.get(name)
        if obj:
            bpy.data.objects.remove(obj, do_unlink=True)


def prop(name, a, b, radius, surface):
    start, end = Vector(a), Vector(b)
    obj = mesh(name, (start + end) / 2, (radius, radius, (end - start).length / 2),
               surface, "cylinder")
    obj.rotation_euler = (end - start).to_track_quat("Z", "Y").to_euler()
    return obj


def build_court():
    rng = random.Random(131)
    sandstone = material("Weathered sandstone", (.23, .16, .104))
    terra = material("Terracotta trim", (.28, .107, .052))
    dark = material("Court inset", (.112, .137, .132))
    foliage = [material("Quiet green " + str(i), tint) for i, tint in enumerate((
        (.038, .12, .068), (.052, .17, .095), (.086, .20, .092), (.15, .24, .107)
    ))]
    wood = material("Old branch wood", (.151, .068, .025))
    sand = material("Dry earth", (.155, .097, .052))
    gold = material("Worn brass", (.61, .325, .071), .66)
    mesh("Courtyard earth", (0, 0, -.115), (60, 60, .10), sand)
    for x in range(-5, 7):
        for y in range(-6, 4):
            if 0.67 * x < -3.2 or y > 1:
                continue
            tile = mesh("Cut sandstone court tile", (.67*x, .68*y, -.021),
                        (.329, .332, .019), sandstone if rng.random() > .19 else dark)
            tile.rotation_euler.z = rng.uniform(-.006, .006)
    for x in (-3.1, -1.8, -.50, .80, 2.10, 3.40):
        y = 1.34
        for z, size in ((.10,(.26,.25,.10)), (.24,(.22,.22,.055)),
                        (2.25,(.21,.21,.09)), (2.39,(.28,.23,.06))):
            mesh("Court colonnade trim", (x,y,z), size, terra)
        mesh("Court stone shaft", (x,y,1.22), (.145,.145,1.02), sandstone, "cylinder")
        for side in (-1, 1):
            mesh("Recessed column ornament", (x+.061*side,y-.147,1.12),
                 (.012,.017,.35), gold)
    mesh("Carved stone lintel", (.09,1.34,2.60), (3.65,.25,.15), sandstone)
    mesh("Lintel upper band", (.09,1.34,2.78), (3.74,.27,.065), terra)
    for i in range(34):
        x = -3.41 + i * .21
        stamp = mesh("Lintel brass lozenge", (x,1.078,2.60), (.067,.012,.066), gold, "gem")
        stamp.rotation_euler.y = math.pi / 4

    for index in range(27):
        x, y = rng.uniform(-9, 10), rng.uniform(2.2, 9.0)
        height = rng.uniform(2.1, 4.0)
        prop("Tree trunk", (x,y,-.05), (x+.17,y+.11,height), rng.uniform(.055,.11), wood)
        for cluster in range(4):
            offset = rng.uniform(-.9, .9)
            canopy = mesh("Distant grove canopy", (x+offset,y+rng.uniform(-.65,.65),height+rng.uniform(-.31,.75)),
                          (rng.uniform(.65,1.25), rng.uniform(.56,1.11), rng.uniform(.56,1.03)),
                          rng.choice(foliage), "gem")
            canopy.rotation_euler.z = rng.uniform(0,math.tau)

    # A purpose-built carved bird and eye on a branch, separate from the character rig.
    bird = material("Polished bird carving", (.36,.147,.043), .22)
    feather = material("Inset bird feathers", (.158,.072,.039), .18)
    eye = material("Bird eye onyx", (.016,.009,.007), .16)
    highlight = material("Tiny eye inlay", (.92,.55,.16), .44, .08)
    prop("Bird target upright", (2.63,-3.36,0), (2.59,-3.36,1.48), .027, wood)
    prop("Bird target branch", (2.22,-3.37,1.46), (2.82,-3.39,1.51), .035, wood)
    prop("Offshoot", (2.73,-3.39,1.50), (2.90,-3.37,1.58), .018, wood)
    mesh("Carved bird breast", (2.61,-3.39,1.60), (.143,.063,.078), bird, "sphere")
    mesh("Carved bird crown", (2.51,-3.39,1.67), (.067,.054,.060), bird, "sphere")
    mesh("Beak", (2.449,-3.405,1.657), (.055,.024,.018), gold, "gem")
    tail = mesh("Tail carving", (2.736,-3.39,1.62), (.104,.036,.022), feather, "gem")
    tail.rotation_euler.y = -.20
    wing = mesh("Carved folded wing", (2.637,-3.440,1.61), (.102,.017,.044), feather, "sphere")
    wing.rotation_euler.y = -.16
    mesh("Onyx target eye", (2.493,-3.438,1.682), (.015,.011,.015), eye, "sphere")
    eye_glint = mesh("Gold focus glint", (2.490,-3.448,1.687), (.005,.003,.005), highlight, "sphere")
    return eye_glint


def refine_wardrobe(scene):
    # Seat both drapes against the waistband while retaining clearance lower down.
    for obj in scene.objects:
        if obj.name.startswith(("Layered hanging sash", "Woven golden sash edge")):
            points = (obj.data.vertices if obj.type == "MESH"
                      else obj.data.splines[0].points)
            for point in points:
                if point.co.z >= 1.055:
                    point.co.y += .025

    indigo = bpy.data.materials["Indigo dyed textile"]
    for side in (-1, 1):
        points = [(side*x, y, z) for x, y, z in (
            (.102,-.146,1.335),(.110,-.138,1.40),(.125,-.110,1.455),
            (.132,-.049,1.485),(.128,.019,1.478),(.117,.077,1.408)
        )]
        for start, stop in zip(points, points[1:]):
            prop("Indigo armor shoulder attachment", start, stop, .012, indigo)


def setup(scene, samples):
    clear_studio(scene)
    refine_wardrobe(scene)
    build_court()
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (.19,.27,.36,1)
    background.inputs["Strength"].default_value = .42
    light("Low late-afternoon key", "AREA", (0.4,-3.5,5.2), (1,.76,.53), 540, 3.1, (0,0,1.0))
    light("Cool court bounce", "AREA", (-3.5,-.5,3.0), (.55,.70,1), 205, 2.8, (0,0,1.1))
    light("Warm edge", "AREA", (1.4,2.4,3.5), (1,.68,.37), 560, 2.1, (0,0,1.3))
    light("Bird key", "AREA", (2.0,-4.2,2.7), (1,.80,.51), 46, .7, (2.5,-3.4,1.6))
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.cycles.seed = 131
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.resolution_x = 432
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.frame_start, scene.frame_end = 1, 1440
    scene.camera.data.type = "PERSP"
    scene.camera.data.dof.use_dof = True
    scene.camera.data.dof.aperture_fstop = 5.6


def position_camera(scene, shot, phase):
    _, _, _, _, start, stop, target, lens = shot
    eased = phase * phase * (3 - 2*phase)
    camera = scene.camera
    camera.location = Vector(start).lerp(Vector(stop), eased)
    aim(camera, target)
    camera.data.lens = lens
    camera.data.dof.focus_distance = (camera.location - Vector(target)).length


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--stills", action="store_true")
    parser.add_argument("--samples", type=int, default=4)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    setup(scene, args.samples)
    from arjuna_motion import animate
    animate(scene.objects["Arjuna | MakeHuman skeleton"], scene)
    for shot in SHOTS:
        name, begin, end, rate, *_ = shot
        duration = end - begin
        folder = args.output / name
        folder.mkdir(exist_ok=True)
        indices = ((duration * rate // 2,) if args.stills else range(duration * rate))
        for index in indices:
            file = folder / f"{index:04d}.png"
            if file.is_file() and file.stat().st_size > 1024:
                continue
            scene.frame_set(begin*24 + index*(24//rate) + 1)
            position_camera(scene, shot, index/(duration*rate-1))
            temp = folder / f".{index:04d}.png"
            scene.render.filepath = str(temp.resolve())
            bpy.ops.render.render(write_still=True)
            temp.replace(file)
        print(f"SHOT {name} done", flush=True)


if __name__ == "__main__":
    main()
