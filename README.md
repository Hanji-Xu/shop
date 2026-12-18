# For sale

A bare-bones page of things for sale. Each item is a 3D model you can rotate (and see in AR on an iPhone).

## Add an item
1. On GitHub, open the `models` folder → **Add file → Upload files**.
2. Drop in the 3D model (`.usdz` from the iPhone works; `.glb`, `.obj`, `.fbx` too). Name the file what the item is, e.g. `Blue mug.usdz`. The name is public.
3. Click **Commit changes**. In about 2–3 minutes the item is on the site as the next ID (S017, S018, …), with price "Ask" and category "Other". The upload is converted to small web files and renamed to its ID automatically.

## Change a name, price, category or status
1. Open `items.json` → click the pencil (Edit).
2. Change the item's `"name"`, `"price"` (e.g. `"15"`; leave `""` for "Ask"), `"category"`, or `"status"` (`"available"` or `"sold"`).
3. **Commit changes**. The site updates in about a minute.

## Remove an item
Delete its `S###.glb` and `S###.usdz` from `models`. Its entry disappears from `items.json` on the next update.

## Change the email buyers write to
Edit `site.json` and put your address in `"email"`. Every item gets an "Email to buy" link that opens an email with the item's ID and name already filled in.

## Files
- `index.html`: the whole site
- `site.json`: the email address for "Email to buy"
- `items.json`: the list of items
- `models/`: `S###.glb` (web) and `S###.usdz` (iPhone AR)
- `tools/`: the converter and the script the GitHub Action runs (`.github/workflows/publish.yml`)
