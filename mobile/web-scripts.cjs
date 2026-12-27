// Synthetic empty templates from the original website at 09:00, before customization.
const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");
const p = require("./planner")({ icon: (x) => x, crypto });
let total = 0;
for (const { k, lang, style, hash } of require("./web-scripts.json")) {
  const pg = p.create(k);
  pg.style = style;
  const local = (x) => x.split("|")[lang] || x.split("|")[0];
  const items = pg.items.filter((x) => ![1, 4, 8, 15, 16].includes(x.k));
  const out = p
    .script(pg, items, lang, local(p.types[k]), p.labels.map(local))
    .map((x) => [x.label, x.text, x.cue || ""]);
  total += out.length;
  assert.equal(
    createHash("sha256").update(JSON.stringify(out)).digest("hex"),
    hash,
    local(p.types[k]) + " " + lang + " " + style,
  );
}
assert.equal(total, 384);
console.log(
  "All 384 built-in script sections match the website, including cues",
);
