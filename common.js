// Shared by index.html and item.html
const $ = id => document.getElementById(id);
const price = it => it.price === "" || it.price == null ? null : Number(String(it.price).replace(/[^0-9.]/g, ""));
const money = it => price(it) === null ? "Ask" : "$" + price(it);
const isSold = it => it.status === "sold";

function loadData() {
  return Promise.all([
    fetch("items.json", { cache: "no-store" }).then(r => r.json()),
    fetch("site.json", { cache: "no-store" }).then(r => r.json()).catch(() => ({}))
  ]);
}

function viewer(it, extra = {}) {
  const mv = document.createElement("model-viewer");
  mv.setAttribute("src", "models/" + it.id + ".glb");
  if (it.usdz) mv.setAttribute("ios-src", "models/" + it.id + ".usdz");
  mv.setAttribute("alt", it.name);
  mv.setAttribute("camera-controls", "");
  mv.setAttribute("touch-action", "pan-y");
  mv.setAttribute("interaction-prompt", "none");
  mv.setAttribute("ar", "");
  mv.setAttribute("ar-modes", "webxr scene-viewer quick-look");
  for (const [k, v] of Object.entries(extra)) mv.setAttribute(k, v);
  // a plain mouse wheel scrolls the page; pinch (trackpad sends ctrl+wheel, or touch) zooms
  mv.addEventListener("wheel", e => { if (!e.ctrlKey) e.stopImmediatePropagation(); }, { capture: true });
  return mv;
}

// "$5  [Buy]"  — sold items show the price struck through and no button
function buyRow(it, email) {
  const row = document.createElement("div");
  row.className = "buyrow";
  const p = document.createElement("span");
  p.className = "price";
  p.textContent = money(it);
  row.append(p);
  if (isSold(it)) {
    const s = document.createElement("span");
    s.className = "soldtag"; s.textContent = "Buy";      // struck-through "Buy", no button
    row.append(s);
  } else {
    const b = document.createElement("a");
    b.className = "buy";
    b.textContent = "Buy";
    const subject = "Buy " + it.id + " – " + it.name + " – " + money(it);
    const body = "Hi,\n\nI'd like to buy " + it.id + " – " + it.name + " (" + money(it) + ").\n\n";
    if (email) b.href = "mailto:" + email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    b.addEventListener("click", e => e.stopPropagation());
    row.append(b);
  }
  return row;
}
