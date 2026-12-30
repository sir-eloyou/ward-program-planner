const assert = require("node:assert/strict");
const React = require("react"),
  { act, create } = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
const jsx = (type, props, key) =>
  React.createElement(type, {
    ...props,
    key,
    children: React.Children.toArray(props.children),
  });
let saved, printed, back;
const run = {
  icon: (name) => () => null,
  crypto,
  React,
  jsx: { jsx, jsxs: jsx, Fragment: React.Fragment },
  Sa: "prompter",
  dl: "share",
  v: "symbol",
  k: "language",
  Design: "design",
  UpdatePanel: "update-settings",
  // Plain host adapter test: actual native component tree/geometry is covered
  // separately in responsive-hymns and the real Android emulator tests.
  PreviewTools: ({share,print,t})=>React.createElement("div",null,
    React.createElement("button",{onClick:share},t("Share|Ibahagi|Ipaambit")),
    React.createElement("button",{onClick:print},t("Print / PDF|I-print / PDF|I-print / PDF"))),
  AttendanceSummary: ({stats,t})=>React.createElement("div",null,
    React.createElement("strong",null,t("Attendance summary|Buod ng dumalo|Sumada sa mitambong")),
    React.createElement("span",null,t("Total attendances|Kabuuang pagdalo|Kinatibuk-ang pagtambong")+": "+stats.headcount),
    React.createElement("span",null,stats.recorded+"/"+stats.total+" "+t("programs recorded|programang naitala|programang natala"))),

  styleOf: require("./design").styleOf,
  back: (f) => (back = f),
  document: { documentElement: {} },
  navigator: {},
  navigate() {},
  top() {},
  confirm: async () => true,
  S: { table: () => ({ put: async (v) => (saved = v) }) },
  print: (n) => (printed = n),
  sessionStorage: { getItem() {}, setItem() {} },
};
const p = require("./planner")(run);
const data = p.initial();
let tree;
function text(n) {
  if (n == null) return "";
  if (typeof n === "string" || typeof n === "number") return String(n);
  if (Array.isArray(n)) return n.map(text).join("");
  return text(n.props?.children);
}
function find(type, pattern) {
  const a = tree.root
    .findAllByType(type)
    .filter((n) => pattern.test(n.props["aria-label"] || text(n)));
  assert.ok(a.length, String(pattern));
  return a[0];
}
function tap(pattern) {
  const el = find("button", pattern);
  act(() => {
    el.props.onClick({ stopPropagation() {} });
  });
}
function change(el, v) {
  act(() => {
    el.props.onChange({ target: { value: v, setCustomValidity() {} } });
  });
}
act(() => {
  tree = create(
    React.createElement(
      p.Advisory,
      null,
      React.createElement(p.Planner, { data }),
    ),
  );
});
tap(/^Got it$/);
tap(/^Sacrament Meeting$/);
assert.equal(data.list.length, 2);
const pg = data.list[0];
pg.items[0].notes = "synthetic private note";
pg.items[0].public=false;
pg.items[0].text[0]="SYNTHETIC_INTERNAL_ONLY";
for (const value of ["", "0", "10"]) {
  change(
    tree.root
      .findAllByType("input")
      .find((n) => n.props.placeholder === "Not recorded"),
    value,
  );
  assert.equal(saved.list[0].attendance, value === "" ? null : Number(value));
  tap(/^Preview$/);
  assert.equal(tree.root.findAllByType("button").filter(n=>/^(Script|Program|Agenda|Internal agenda|Handout)$/.test(text(n))).map(text).sort().join(","),"Program,Script");
  tap(/^Program$/); const programPaper=tree.root.findByType("article");assert(!text(programPaper).includes("synthetic private note"));assert(!text(programPaper).includes("SYNTHETIC_INTERNAL_ONLY"));
  tap(/^Script$/);assert(text(tree.root.findByType("article")).includes("synthetic private note"));
  tap(/^Program$/);
  tap(/^Print \/ PDF$/);
  assert(!text(printed).includes("synthetic private note")&&!text(printed).includes("SYNTHETIC_INTERNAL_ONLY"));
  assert.equal(text(printed).includes("Attendance: " + value), !!value);
  tap(/^Share$/);
  const panel = tree.root.findByType("share");
  for (const script of [true, false])
    for (let lang = 0; lang < 3; lang++) {
      const d = panel.props.makeDoc(script, lang);
      assert.equal(
        d.meta.includes(
          ["Attendance", "Dumalo", "Mitambong"][lang] + ": " + value,
        ),
        !!value,
      );
      assert.ok(!JSON.stringify(d).includes("synthetic private note"));
    }
  act(() => panel.props.close());
  tap(/^Back$/);
}
tap(/^Conduct$/);
tap(/^Internal agenda$/);assert(text(tree.root.findByType("article")).includes("synthetic private note"));assert(text(tree.root.findByType("article")).includes("SYNTHETIC_INTERNAL_ONLY"));tap(/^Script$/);
tap(/^Teleprompter$/);
const t = tree.root.findByType("prompter");
assert.ok(t.props.blocks[0].text.includes("Welcome to the sacrament meeting."));
act(() => t.props.exit());
tap(/^Edit$/);
tap(/^Back$/);
tap(/^Calendar$/);
tap(/^Members$/);
tap(/^Templates$/);
for (const name of p.types) {
  tap(new RegExp("^" + name.split("|")[0] + "$"));
  tap(/^Conduct$/);
  tap(/^Teleprompter$/);
  assert.ok(tree.root.findByType("prompter").props.blocks.length);
  act(() => tree.root.findByType("prompter").props.exit());
  tap(/^Edit$/);
  tap(/^Back$/);
  tap(/^Templates$/);
}
tap(/^Settings$/);
act(() => tree.unmount());
console.log(
  "React entry paths, 11 templates, handout/script privacy, print, attendance and teleprompter passed",
);
