# For sale

A bare-bones page of things for sale. Each item is a 3D model you can rotate (and see in AR on an iPhone), with a page of photos, a price and a Buy button (it opens an email to the address in `site.json`).

## Add an item
1. On GitHub, open the `models` folder → **Add file → Upload files**.
2. Drop in the 3D model (`.usdz` from the iPhone works; `.glb`, `.obj`, `.fbx` too). Name the file what the item is, e.g. `Blue mug.usdz`. The name is public.
3. Click **Commit changes**. In about 2–3 minutes the item is on the site as the next ID (S017, S018, …), with price "Ask" and category "Other". The upload is converted to small web files and renamed to its ID automatically.

## Add photos to an item
Open `photos/S###/` for that item (create it by uploading into `photos/S017/` etc.) → **Upload files** → drop in photos straight from the iPhone (HEIC or JPG) → **Commit changes**. They are turned into small WebP files, location and camera data are removed, and they appear on the item's page in about 2 minutes. Check the background first: everything in the photo is public.

## Mark an item sold
Open `items.json` → pencil (Edit) → change the item's `"status"` to `"sold"` → **Commit changes**. It stays on the site, greyed out with the price struck through and no Buy button. Don't delete its files.

## Change a name, price, category or status
1. Open `items.json` → click the pencil (Edit).
2. Change the item's `"name"`, `"price"` (e.g. `"15"`; leave `""` for "Ask"), `"category"`, or `"status"` (`"available"` or `"sold"`).
3. **Commit changes**. The site updates in about a minute.

## Remove an item completely
Only if you want it gone from the site (for sold items, use "sold" above): delete its `S###.glb` and `S###.usdz` from `models`.

## Change the email buyers write to
Edit `site.json` and put your address in `"email"`. Every item gets an "Email to buy" link that opens an email with the item's ID and name already filled in.

## Files
- `index.html`: the grid page; `item.html`: one item's page; `common.js`, `style.css`: shared code and look
- `site.json`: the email address for "Email to buy"
- `items.json`: the list of items
- `models/`: `S###.glb` (web) and `S###.usdz` (iPhone AR)
- `photos/S###/`: `NN.webp` (full) and `NN_t.webp` (thumbnail)
- `tools/`: the converter and the script the GitHub Action runs (`.github/workflows/publish.yml`)
