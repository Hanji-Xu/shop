"""
Convert one 3D model into a web-ready S###.glb (and S###.usdz for iPhone AR).

  blender -b --factory-startup -P tools/convert.py -- <input> <out_dir> <ID> [--usdz]

- input: .usdz .usd .usdc .glb .gltf .obj .fbx .ply .stl
- textures are shrunk to max 1024 px and saved as JPEG (small, fast pages)
- every object/material/image is renamed to the ID, so no old file names leak
- the model is centred and set on the floor (z = 0)
"""
import bpy, sys, os
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out_dir, ID = argv[0], argv[1], argv[2]
want_usdz = "--usdz" in argv
MAX_TEX = 1024
import tempfile
TMP = tempfile.mkdtemp()

bpy.ops.wm.read_factory_settings(use_empty=True)
ext = os.path.splitext(src)[1].lower()
if ext in (".usdz", ".usd", ".usdc", ".usda"):
    bpy.ops.wm.usd_import(filepath=src)
elif ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=src)
elif ext == ".obj":
    bpy.ops.wm.obj_import(filepath=src)
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=src)
elif ext == ".ply":
    bpy.ops.wm.ply_import(filepath=src)
elif ext == ".stl":
    bpy.ops.wm.stl_import(filepath=src)
else:
    sys.exit(f"unsupported format: {ext}")

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
if not meshes:
    sys.exit("no mesh found")
for o in meshes:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in [o for o in bpy.data.objects if o.type != "MESH"]:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# centre on the floor
co = np.empty(len(obj.data.vertices) * 3); obj.data.vertices.foreach_get("co", co)
P = co.reshape(-1, 3); lo, hi = P.min(0), P.max(0)
obj.data.transform(Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))))

# scrub names, shrink textures
obj.name = obj.data.name = ID
for i, m in enumerate(bpy.data.materials):
    m.name = f"{ID}_mat{i}"
for i, img in enumerate(bpy.data.images):
    if img.size[0] == 0:
        continue
    img.name = f"{ID}_tex{i}"
    w, h = img.size
    s = MAX_TEX / max(w, h)
    if s < 1:
        img.scale(max(1, int(w * s)), max(1, int(h * s)))
    # write the (resized) texture to a real file so the USD exporter can pack it
    path = os.path.join(TMP, f"{ID}_tex{i}.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    if img.packed_file:
        img.unpack(method="REMOVE")
    img.filepath = path
    img.reload()
bpy.context.scene.name = ID

os.makedirs(out_dir, exist_ok=True)
glb = os.path.join(out_dir, ID + ".glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True,
                          export_image_format="JPEG", export_image_quality=88)
print("WROTE", glb, os.path.getsize(glb))
if want_usdz:
    usdz = os.path.join(out_dir, ID + ".usdz")
    bpy.ops.wm.usd_export(filepath=usdz, selected_objects_only=True, export_materials=True,
                          export_textures=True, export_uvmaps=True, export_normals=True,
                          generate_preview_surface=True, overwrite_textures=True,
                          convert_orientation=True, export_global_forward_selection="NEGATIVE_Z",
                          export_global_up_selection="Y", usdz_downscale_size="1024")
    print("WROTE", usdz, os.path.getsize(usdz))
