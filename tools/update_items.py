"""
Keep items.json in step with the files in models/.  Run by the GitHub Action on every push.

- A model uploaded with any other name (e.g. "Blue mug.usdz") becomes the next ID:
  it is converted with Blender to S###.glb (+ S###.usdz), the upload is removed,
  and items.json gets a new entry named after the file ("Blue mug"), price blank.
- An S###.usdz with no S###.glb gets its .glb made.
- Existing entries in items.json are never changed (your names, prices, statuses stay).
- An entry whose model files were deleted is removed.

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

    # stubs for S### files added by hand, drop entries whose model is gone, note usdz
    _, _, ids, _ = scan()
    have = {i["id"] for i in items}
    for ID in sorted(ids - have):
        items.append({"id": ID, "name": ID, "category": "Other", "price": "", "status": "available"})
    items = [i for i in items if i["id"] in ids]
    for i in items:
        if os.path.exists(os.path.join(MODELS, i["id"] + ".usdz")):
            i["usdz"] = True
        else:
            i.pop("usdz", None)
    items.sort(key=lambda i: i["id"])
    with open(ITEMS, "w") as fh:
        json.dump(items, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

main()
