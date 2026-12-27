const assert = require("node:assert/strict");
const p = require("./planner")({ icon: (x) => x, crypto });
assert.equal(p.types.length, 11);
assert.equal(p.labels.length, 17);
assert.equal(p.hymns.length, 431);
for (let i = 0; i < 11; i++)
  for (let lang = 0; lang < 3; lang++)
    for (const style of ["full", "brief"]) {
      const pg = p.create(i);
      pg.style = style;
      const run = () =>
        p.script(
          pg,
          pg.items,
          lang,
          p.types[i].split("|")[lang] || p.types[i],
          p.labels.map((x) => x.split("|")[lang]),
        );
      const lines = run();
      assert.ok(lines.length);
      assert.ok(lines[0].text.trim());
      pg.items[0].script[lang] = "Synthetic custom welcome";
      assert.ok(run()[0].text.includes("Synthetic custom welcome"));
    }
console.log(
  "11 templates × 3 languages × 2 styles, including custom script edits",
);
