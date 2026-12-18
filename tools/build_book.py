"""Create a clothbound book as an illustrative inquiry aid."""
from pathlib import Path
from math import radians

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, rgb, rough=.6, metal=0, texture=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    if texture:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = texture
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .22
        bump.inputs["Distance"].default_value = .015
        mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        mat.node_tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def board(name, at, dimensions, mat, bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    rounded = obj.modifiers.new("Soft edge", "BEVEL")
    rounded.width = bevel
    rounded.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


linen = material("Oxblood book cloth", (.19, .033, .038), .72, texture=170)
spine = material("Spine cloth", (.117, .022, .027), .68, texture=110)
paper = material("Warm paper edges", (.69, .53, .31), .75, texture=75)
edge = material("Shadow between signatures", (.46, .34, .19), .73)
foil = material("Muted brass rule", (.59, .36, .12), .32, .48)
table = material("Slate working surface", (.052, .088, .079), .61, texture=42)

board("cover-bottom", (0, 0, .085), (1.76, 2.46, .075), linen, .022)
board("pages-text-block", (.035, 0, .23), (1.65, 2.34, .255), paper, .019)
for i in range(14):
    z = .112 + i * .017
    board("pages-fore-edge", (.859, 0, z), (.008, 2.29, .003), edge, .001)
    board("pages-tail", (.048, -1.171, z), (1.60, .005, .003), edge, .001)
board("cover-front", (0, 0, .396), (1.76, 2.46, .071), linen, .022)
board("spine-back", (-.862, 0, .235), (.125, 2.46, .383), spine, .045)
for y in (-.99, -.87, .87, .99):
    board("spine-rib", (-.913, y, .241), (.035, .025, .318), linen, .011)
for y in (-.97, .97):
    board("cover-gold-rule", (.065, y, .433), (1.17, .012, .003), foil, .001)
for x in (-.519, .65):
    board("cover-gold-rule", (x, 0, .433), (.012, 1.94, .003), foil, .001)

for i, text in enumerate(("BOOK", "STUDY")):
    bpy.ops.object.text_add(location=(.065, .17-i*.25, .434))
    obj = bpy.context.object
    obj.name = "cover-foil-lettering"
    obj.data.body = text
    obj.data.align_x = "CENTER"
    obj.data.size = .20
    obj.data.space_character = 1.3
    obj.data.extrude = .0007
    obj.data.materials.append(foil)
    bpy.ops.object.convert(target="MESH")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=str(ROOT / "assets" / "book.glb"), export_format="GLB", use_selection=True, export_apply=True)
board("bench", (0, 0, .005), (200, 200, .035), table)

def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()

for where, power, size, tint in [((-3,-4,6), 475, 3.5, (1,.83,.68)), ((3,-2,3), 100, 3, (.71,.81,1)), ((2,3,4), 240, 3, (1,.93,.78))]:
    bpy.ops.object.light_add(type="AREA", location=where)
    lamp = bpy.context.object
    lamp.data.energy = power
    lamp.data.color = tint
    lamp.data.size = size
    aim(lamp, (0,0,.15))
bpy.ops.object.camera_add(location=(-2.4,-3.7,5.8))
camera = bpy.context.object
aim(camera, (0,0,.19))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 3.92
scene = bpy.context.scene
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.world.color = (.16,.16,.16)
scene.render.resolution_x = 1080
scene.render.resolution_y = 840
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 87
scene.render.filepath = str(ROOT / "assets" / "book.jpg")
bpy.ops.render.render(write_still=True)
