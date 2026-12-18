"""
Keep items.json in step with the files in models/.  Run by the GitHub Action on every push.

- A model uploaded with any other name (e.g. "Blue mug.usdz") becomes the next ID:
  it is converted with Blender to S###.glb (+ S###.usdz), the upload is removed,
  and items.json gets a new entry named after the file ("Blue mug"), price blank.
- An S###.usdz with no S###.glb gets its .glb made.
- Existing entries in items.json are never changed (your names, prices, statuses stay).
- An entry whose model files were deleted is removed.

- Photos uploaded into photos/S###/ become small WebP files (metadata removed) and are listed.

  python3 tools/update_items.py --check          prints "convert" if Blender is needed
  python3 tools/update_items.py [--blender PATH] updates models/ and items.json
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "models")
ITEMS = os.path.join(ROOT, "items.json")
FORMATS = (".glb", ".gltf", ".usdz", ".usd", ".usdc", ".obj", ".fbx", ".ply", ".stl")
ID_RE = re.compile(r"^S\d{3,}$")

def scan():
    files = sorted(f for f in os.listdir(MODELS) if f.lower().endswith(FORMATS))
    new = [f for f in files if not ID_RE.match(os.path.splitext(f)[0])]
    ids = {os.path.splitext(f)[0] for f in files if ID_RE.match(os.path.splitext(f)[0])}
    no_glb = [i for i in sorted(ids) if not os.path.exists(os.path.join(MODELS, i + ".glb"))]
    return files, new, ids, no_glb

PHOTOS = os.path.join(ROOT, "photos")
PHOTO_RE = re.compile(r"^\d+\.webp$")
DONE_RE = re.compile(r"^\d+(_t)?\.webp$")

def photos():
    """Turn any photo uploaded into photos/S###/ (HEIC, JPG, PNG...) into NN.webp (max 1200 px)
    and NN_t.webp (400 px thumbnail), upright, with all metadata (EXIF, GPS) removed."""
    if not os.path.isdir(PHOTOS):
        return
    todo = [(d, f) for d in sorted(os.listdir(PHOTOS)) if os.path.isdir(os.path.join(PHOTOS, d))
            for f in sorted(os.listdir(os.path.join(PHOTOS, d))) if not DONE_RE.match(f) and not f.startswith(".")]
    if not todo:
        return
    from PIL import Image, ImageOps
    try:
        import pillow_heif; pillow_heif.register_heif_opener()
    except ImportError:
        pass
    for d, f in todo:
        pd = os.path.join(PHOTOS, d)
        nums = [int(x.split(".")[0].split("_")[0]) for x in os.listdir(pd) if DONE_RE.match(x)]
        n = f"{max(nums or [0]) + 1:02d}"
        im = ImageOps.exif_transpose(Image.open(os.path.join(pd, f))).convert("RGB")
        im.thumbnail((1200, 1200))
        im = Image.frombytes("RGB", im.size, im.tobytes())          # pixels only, no metadata
        im.save(os.path.join(pd, n + ".webp"), "WEBP", quality=74, method=6)
        t = im.copy(); t.thumbnail((400, 400))
        t.save(os.path.join(pd, n + "_t.webp"), "WEBP", quality=70, method=6)
        os.remove(os.path.join(pd, f))
        print("photo", d, n)

def main():
    files, new, ids, no_glb = scan()
    if "--check" in sys.argv:
        print("convert" if new or no_glb else "none")
        return
    blender = sys.argv[sys.argv.index("--blender") + 1] if "--blender" in sys.argv else "blender"
    items = json.load(open(ITEMS)) if os.path.exists(ITEMS) else []
    known = {i["id"] for i in items}
    used = ids | known
    nxt = max([int(i[1:]) for i in used] or [0]) + 1

    def convert(src, ID, usdz):
        cmd = [blender, "-b", "--factory-startup", "-P", os.path.join(ROOT, "tools", "convert.py"),
               "--", src, MODELS, ID] + (["--usdz"] if usdz else [])
        subprocess.run(cmd, check=True)

    for f in new:
        ID = f"S{nxt:03d}"; nxt += 1
        src = os.path.join(MODELS, f)
        convert(src, ID, usdz=True)
        os.remove(src)
        name = re.sub(r"[_\-]+", " ", os.path.splitext(f)[0]).strip()
        items.append({"id": ID, "name": name, "category": "Other", "price": "", "status": "available"})
        print("added", ID, name)
    for ID in no_glb:
        convert(os.path.join(MODELS, ID + ".usdz"), ID, usdz=False)

    photos()

    # stubs for S### files added by hand, drop entries whose model is gone, note usdz
    _, _, ids, _ = scan()
    have = {i["id"] for i in items}
    for ID in sorted(ids - have):
        items.append({"id": ID, "name": ID, "category": "Other", "price": "", "status": "available"})
    items = [i for i in items if i["id"] in ids]
    for i in items:
        pd = os.path.join(PHOTOS, i["id"])
        names = sorted(f[:-5] for f in os.listdir(pd) if PHOTO_RE.match(f)) if os.path.isdir(pd) else []
        if names:
            i["photos"] = names
        else:
            i.pop("photos", None)
        if os.path.exists(os.path.join(MODELS, i["id"] + ".usdz")):
            i["usdz"] = True
        else:
            i.pop("usdz", None)
    items.sort(key=lambda i: i["id"])
    with open(ITEMS, "w") as fh:
        json.dump(items, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

main()
