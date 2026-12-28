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

const data=p.initial();
data.members=["Synthetic Ada"];
data.list[0].archived=true;
data.list[0].roles[0]="Synthetic Ada";
let tree;
const text=n=>n==null?"":typeof n==="string"||typeof n==="number"?String(n):Array.isArray(n)?n.map(text).join(""):text(n.props?.children);
const find=(type,pred)=>{const node=tree.root.findAllByType(type).find(pred);assert(node,type+" missing");return node};
const b=label=>find("button",n=>n.props["aria-label"]===label||text(n)===label);
const tap=async label=>act(async()=>{await b(label).props.onClick?.({preventDefault(){}})});
const input=pred=>find("input",pred);
const change=async (n,value)=>act(async()=>n.props.onChange({target:{value,setCustomValidity(){}}}));
(async()=>{
 await act(async()=>{tree=create(React.createElement(p.Advisory,null,React.createElement(p.Planner,{data})))});
 await tap("Got it");await tap("Members");
 assert.equal(tree.root.findAllByProps({className:"directory-row"}).length>0,true);
 await tap("Synthetic Ada");
 assert(text(find("div",n=>n.props.className==="directory-history-list")).includes("Synthetic Ada"));
 const original=JSON.stringify(data.list);
 await tap("Remove from saved names: Synthetic Ada");
 assert(!data.members.includes("Synthetic Ada"));assert.equal(JSON.stringify(data.list),original);
 const field=input(n=>n.props["data-directory-input"]);await change(field,"Synthetic Bea");
 await act(async()=>find("form",n=>n.props.className==="directory-search").props.onSubmit({preventDefault(){}}));
 assert(data.members.includes("Synthetic Bea"));
 await change(input(n=>n.props["data-directory-input"]),"zzzz");assert(text(find("div",n=>n.props.className==="directory-names")).includes("No matching names"));
 console.log("PASS compact member search/add/remove confirmation preserves archived assignment");
 await tap("Sacrament Meeting");
 const lookup=()=>find("div",n=>n.props.className==="lookup compact-hymn-picker");
 const h=lookup();assert(h);
 console.log("PASS single hymn selector and collapsed details");
 await act(async()=>tree.unmount());
})().catch(error=>{console.error(error);process.exit(1)});
