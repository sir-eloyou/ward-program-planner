const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let App, saved, copied;
let viewport={width:390,height:844,fontScale:1};
const mock = {
  react: React,
  "react-native": {
    useWindowDimensions: () => viewport,
    View: "View",
    Text: "Text",
    Pressable: "Pressable",
    TextInput: "TextInput",
    ScrollView: "ScrollView",
    Modal: "Modal",
    Switch: "Switch",
    Image: "Image",
    StatusBar: "StatusBar",
    ActivityIndicator: "ActivityIndicator",
    BackHandler: { addEventListener: () => ({ remove() {} }) },
    Alert: {
      alert: (...args) => {
        throw Error(args.join(" "));
      },
    },
  },
  "react-native-safe-area-context": {
    SafeAreaView: "SafeAreaView",
    SafeAreaProvider: "SafeAreaProvider",
  },
  "react-native-svg": { SvgXml: "SvgXml" },
  "expo-font": { useFonts: () => [true] },
  "expo-linear-gradient": { LinearGradient: "LinearGradient" },
  "expo-crypto": { randomUUID: () => crypto.randomUUID() },
  "expo-clipboard": { setStringAsync: async (value) => {copied=value;} },
  "expo-keep-awake": {
    activateKeepAwakeAsync: async () => {},
    deactivateKeepAwake() {},
  },
  "expo-sqlite": {
    openDatabaseSync: () => ({
      execSync() {},
      getFirstSync() {
        return saved && { data: saved };
      },
      withTransactionSync: (fn) => fn(),
      runSync(_, s) {
        saved = s;
      },
    }),
  },
  expo: { registerRootComponent: (app) => (App = app) },
  "@react-native-picker/picker": {
    Picker: Object.assign(() => null, { Item: () => null }),
  },
  "@react-native-community/slider": "Slider",
  "react-native-qrcode-svg": "QRCode",
};
function compile(path) {
  const code = babel.transformFileSync(path, {
    plugins: [
      "@babel/plugin-transform-react-jsx",
      "@babel/plugin-transform-modules-commonjs",
    ],
  }).code;
  const exports = {};
  new Function("require", "exports", code)(
    (n) =>
      mock[n] ||
      (/\.(ttf|png|webp)$/.test(n)
        ? 1
        : /^expo-|^@react-native/.test(n)
          ? {}
          : require(n)),
    exports,
  );
  return exports;
}
mock["./art"] = compile("art.js");
compile("index.js");
let tree;
const act = test.act;
function tap(label) {
  let buttons = tree.root.findAllByType("Pressable");
  if(["Dashboard","Programs","Templates","Settings"].includes(label)){
    const toggle=buttons.find(b=>b.props.testID==="ward-menu-toggle");
    if(toggle){act(()=>toggle.props.onPress());buttons=tree.root.findAllByType("Pressable");const item=buttons.find(b=>b.props.testID?.startsWith("ward-menu-option-")&&b.props.accessibilityLabel===label);assert.ok(item,"Missing menu route "+label);act(()=>item.props.onPress());return;}
  }
  let b = buttons.find((b) => b.props.accessibilityLabel === label);
  if (!b) console.log(JSON.stringify(tree.toJSON()).slice(0, 350));
  assert.ok(
    b,
    label +
      " missing among " +
      buttons.map((b) => b.props.accessibilityLabel).join(","),
  );
  act(() => {
    b.props.onPress();
  });
}

// Test exact native entry and text structure at four viewport widths, plus
// accessible text scaling. These are component-level checks; real device
// screen capture is a separate gate.
const allText=()=>tree.root.findAllByType("Text").map(n=>n.children.filter(v=>typeof v==="string"||typeof v==="number").join(""));
const input=(label)=>tree.root.findAllByType("TextInput").find(n=>n.props.accessibilityLabel===label||n.props.placeholder===label);
const search=label=>tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityState?.expanded!==undefined&&String(n.props.accessibilityLabel).includes(label));
const tapNode=n=>act(()=>n.props.onPress());
const type=(label,value)=>{const n=input(label);assert.ok(n,label);act(()=>n.props.onChangeText(value))};
const resultButtons=()=>tree.root.findAllByType("Pressable").filter(n=>/^#\d/.test(n.props.accessibilityLabel||""));
const flatStyle=s=>Object.assign({},...(Array.isArray(s)?s.flat(Infinity):[s]).filter(x=>x&&typeof x==="object"));
function assertCentered(label){
 const el=tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel===label);
 assert.ok(el,"button missing "+label);
 const style=flatStyle(typeof el.props.style==="function"?el.props.style({pressed:false}):el.props.style);
 assert.equal(style.alignItems,"center",label+" vertical alignment");
 assert.equal(style.alignContent,"center",label+" wrapped-line alignment");
 assert.equal(style.flexWrap,"nowrap",label+" button content wraps at row level");
 assert.ok(style.minHeight>=48,label+" hit target");
}

for(const [width,fontScale] of [[320,1],[360,1],[390,1],[768,1],[360,1.3]]){
 viewport={width,height:844,fontScale};saved=undefined;
 act(()=>{tree=test.create(React.createElement(App))});
 if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Got it"))tap("Got it");
 assert.ok(!tree.root.findAllByType("Pressable").some(n=>/Download Android app/.test(n.props.accessibilityLabel||"")));
 assert.ok(tree.root.findAllByType("Pressable").some(n=>/GitHub project repository/.test(n.props.accessibilityLabel||"")));
 assertCentered("New program");
 tap("Programs");
 assert.ok(allText().some(t=>t==="Total attendances: 0"),"missing distinct attendance total");
 assert.ok(allText().some(t=>t==="0/1 programs recorded"),"missing separate completion count");
 assert.ok(!allText().some(t=>t.includes("Total attendances: 00/1")||t.includes("Sacrament MeetingDraft")||t==="Dec27"),"merged semantic badges");
 const card=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-program-entry");assert.ok(card,"program card missing");
 const slots=card.findAllByType("View").filter(n=>n.props.testID==="ward-entry-action-slot");
 assert.equal(slots.length,4,"all four list actions must remain");
 const actions=card.findAllByType("Pressable").map(n=>n.props.accessibilityLabel);
 assert.ok(actions.includes("Sacrament Meeting · Draft"),actions.join(","));
 for(const label of ["Share","Edit","Conduct","Menu"]) {assert.ok(actions.includes(label),actions.join(","));assertCentered(label);}
 const compact=width<=340||fontScale>1.25;
 assert.equal(card.findAllByType("View").filter(n=>n.props.testID==="ward-entry-action-row").length,compact?2:1);
 assert.equal(slots.filter(n=>n.props.style.flex===1).length,compact?4:2);
 assert.ok(card.findAllByType("Text").some(n=>n.props.testID==="ward-entry-attendance"),"attendance needs separate line");
 assert.ok(card.findAllByType("View").some(n=>n.props.testID==="ward-entry-meta"),"metadata groups missing");
 tap("Calendar");
 assertCentered("Calendar");assertCentered("Members");
 const pickNode=id=>tree.root.findAllByType("View").find(n=>n.props.testID===id);
 const equalActions=pickNode("ward-program-list-actions");assert.ok(equalActions,"missing equal Calendar/Members row");
 assert.equal(equalActions.findAllByType("Pressable").length,2);
 const weeks=tree.root.findAllByType("View").filter(n=>n.props.testID==="ward-calendar-row");
 assert.equal(weeks.length,width>=720&&fontScale<=1.25?1:3);
 assert.equal(tree.root.findAllByType("View").filter(n=>n.props.testID==="ward-calendar-card").length,7);
 if(weeks.length===3){
  assert.equal(weeks.at(-1).findAllByType("View").filter(n=>n.props.testID==="ward-calendar-spacer").length,2,"Saturday must stay same width");
  assert.equal(weeks.at(-1).findAllByType("View").filter(n=>n.props.testID==="ward-calendar-card").length,1);
 }
 assert.equal(pickNode("ward-week-prev").props.style.width,pickNode("ward-week-next").props.style.width,"week arrows must be symmetric");
 assert.equal(pickNode("ward-week-date").props.style.flex,1);
 assert.ok(tree.root.findAllByType("Pressable").some(n=>/ · [1·]$/.test(n.props.accessibilityLabel||"")),"week count not separated");
 tap("Dashboard");
 tap("Sacrament Meeting");
 for(const label of ["Share","Preview & print","Conduct"])assertCentered(label);
 if(width<=550||fontScale>1.25){
  const pair=pickNode("ward-toolbar-pair"),full=pickNode("ward-toolbar-conduct");assert.ok(pair&&full,"compact toolbar not found");
  assert.equal(pair.findAllByType("Pressable").length,2);assert.equal(full.findAllByType("Pressable").length,1);
  assert.equal(full.props.style.width,"100%");
  const controls=pair.findAllByType("View").filter(n=>n.props.style?.flex===1);
  assert.equal(controls.length,2,"Share and Preview wrappers must be equal flex");
  tap("Preview & print");assert.ok(pickNode("ward-toolbar-pair"));assertCentered("Print / PDF");assertCentered("Conduct");tap("Back");
 }
 if(width>=720)assert.ok(tree.root.findAllByType("View").some(n=>n.props.testID==="ward-field-grid"),"explicit tablet grid rows unavailable");
 assert.ok(allText().some(t=>/^7 incomplete · 0 min$/.test(t)), "fragmented program count: "+allText().filter(t=>t.includes("incomplete")));
 tap("+ Add item"); const modalScroll=tree.root.findAllByType("ScrollView").find(n=>n.props.testID==="ward-dialog-scroll");assert.ok(modalScroll,"long native picker missing");assert.equal(modalScroll.props.style.flexShrink,1);assert.ok(modalScroll.props.style.maxHeight<=viewport.height-60,"unbounded modal scroll");
 tap("Custom item");assert.ok(JSON.parse(saved).list[0].items.some(i=>i.k===15),"last custom option not saved");
 const acc=search("Opening hymn");assert.ok(acc);tapNode(acc);
 const label="Search hymns by number or title";
 type(label,"a");
 assert.ok(resultButtons().length>0&&resultButtons().length<=20,"unbounded results "+resultButtons().length);
 assert.ok(allText().some(t=>/Matches: \d+ · Page 1\//.test(t)));
 tap("Next page");assert.ok(allText().some(t=>/Page 2\//.test(t)));
 tap("Previous page");assert.ok(allText().some(t=>/Page 1\//.test(t)));
 for(const v of ["am","ama","amaz","amazi","amazin","amazing","","zzzz999999","1"])
  type(label,v);
 assert.ok(resultButtons().length>0&&resultButtons().length<=20);
 const first=resultButtons().find(n=>/The Morning Breaks/.test(n.props.accessibilityLabel));
 assert.ok(first,"exact hymn match not reachable");tapNode(first);
 assert.equal(JSON.parse(saved).list[0].items.find(i=>i.k===2).num[0],"1");
 assert.equal(JSON.parse(saved).list[0].items.find(i=>i.k===2).text[0],"The Morning Breaks");
 tap("Conduct");
 assert.ok(allText().some(t=>/^1 \/ \d+$/.test(t)), "fragmented step counter");
 tap("Teleprompter");assertCentered("Scroll");assertCentered("Sections");tap("Sections");tap("Edit");tap("Back");
 act(()=>tree.unmount());
 console.log("PASS",width,"dp fontScale",fontScale,"inline counts/footer, bounded hymn search, result pagination, exact hymn selection and conduct");
}
// Compare all original ranking logic to indexed search for broad, numeric,
// translated and unmatched queries. Empty query intentionally returns no results.
const p=require("./planner")({React,jsx:{},icon:()=>()=>null,crypto:require("node:crypto")});
const norm=v=>v.toLocaleLowerCase().normalize("NFD").replace(/[\u0300-\u036f’']/g,"");
function legacy(q,t,localOnly){
 const rank=e=>e[t]?.[0]===q?0:e[0]?.[0]===q?1:e[t]?2:3;
 return p.hymns.filter(e=>!localOnly||e[t]).filter(e=>e.some((v,n)=>v&&(((n===t||n===0)&&v[0].startsWith(q))||norm(v[1]).includes(q)))).sort((a,b)=>rank(a)-rank(b)||Number((a[t]||a[0])[0])-Number((b[t]||b[0])[0]));
}
const qs=["a","1","2","10","99","love","christ","praise","god","dios","panginoon","panalangin","santos","zzzz9999",...p.hymns.flatMap(e=>e.filter(Boolean).map(a=>norm(a[1]).slice(0,5)))];
let cases=0, start=Date.now();
for(const q of new Set(qs)) for(let l=0;l<3;l++)for(const localOnly of [false,true]){
 assert.deepEqual(p.hymnMatches(q,l,localOnly).map(e=>e[0][0]),legacy(q,l,localOnly).map(e=>e[0][0]),q);
 cases++;
}
assert.deepEqual(p.hymnMatches("",0,false),[]);
console.log("PASS",cases,"indexed-vs-original search ranking cases across all catalog languages; elapsed comparison",Date.now()-start,"ms");


// Explicit hymn edition is independent of the program's language. Catalogue
// numbers differ between editions, so verify number AND title with real data.
const editions=["English","Tagalog","Cebuano"];
const exact=p.hymns.find(e=>e[0][0]==="4"&&e[1]?.[0]==="11"&&e[2]);
assert.ok(exact);
let mixedCases=0;
for(const k of [2,5,10])for(let programLang=0;programLang<3;programLang++)for(let edition=0;edition<3;edition++){
 const item=p.item(k);
 item.num=exact.map(e=>e?.[0]||"");item.text=exact.map(e=>e?.[1]||"");item.hymnEdition=edition;
 const program=p.create(0);program.items=[item];
 const restored=JSON.parse(JSON.stringify(program));const copy=JSON.parse(JSON.stringify(restored.items[0]));
 const resolved=p.hymnOutput(copy,programLang);
 assert.equal(resolved.number,exact[edition][0]);assert.equal(resolved.title,exact[edition][1]);assert.equal(resolved.edition,editions[edition]);assert.equal(resolved.fallback,"");
 assert.ok(p.itemOutput(copy,programLang).includes("#"+exact[edition][0]+" · "+exact[edition][1]));
 const generated=p.script(restored,[copy],programLang,"QA",p.labels.map(x=>x.split("|")[programLang]))[0].text;
 assert.ok(generated.includes(exact[edition][0]+", “"+exact[edition][1]+"”"),generated);
 assert.ok(generated.includes(["hymn number ","himno bilang ","himno numero "][programLang]),generated);
 mixedCases++;
}
const legacyItem=p.item(2);legacyItem.num=exact.map(e=>e?.[0]||"");legacyItem.text=exact.map(e=>e?.[1]||"");
assert.equal(p.hymnOutput(legacyItem,0).title,exact[0][1]);
assert.equal(p.hymnOutput(legacyItem,1).number,exact[1][0]);
const missing=p.hymns.find(e=>!e[1]&&!e[2]);
legacyItem.num=missing.map(e=>e?.[0]||"");legacyItem.text=missing.map(e=>e?.[1]||"");legacyItem.hymnEdition=1;
assert.equal(p.hymnOutput(legacyItem,0).title,missing[0][1]);
assert.equal(p.hymnOutput(legacyItem,0).fallback,"English");
legacyItem.hymnEdition=99;assert.equal(p.hymnOutput(legacyItem,0).title,missing[0][1]);assert.equal(p.hymnOutput(legacyItem,0).explicit,false);
console.log("PASS",mixedCases,"mixed hymn-edition script/agenda outputs, legacy records, JSON preservation and unavailable-edition fallback");


(async()=>{
 viewport={width:390,height:844,fontScale:1};saved=undefined;
 act(()=>{tree=test.create(React.createElement(App))});
 if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Got it"))tap("Got it");
 tap("Sacrament Meeting");tapNode(search("Opening hymn"));
 // Search using the Tagalog hymn catalogue tab while output remains English.
 tap("Tagalog");type("Search hymns by number or title","katotohanan ng diyos");
 let chosen=resultButtons().find(n=>/Katotohanan ng Diyos/.test(n.props.accessibilityLabel));
 assert.ok(chosen,"Tagalog hymn result unavailable");
 tapNode(chosen);
 let selected=JSON.parse(saved).list[0].items.find(i=>i.k===2);
 assert.equal(selected.hymnEdition,1);
 assert.equal(selected.num[1],"11");assert.equal(selected.text[1],"Katotohanan ng Diyos");
 tap("Preview & print");tap("Script");
 assert.ok(allText().join(" ").includes("hymn number 11, “Katotohanan ng Diyos”"),"English script changed selected hymn edition");
 for(const mode of ["Agenda","Handout"]){
  tap(mode);assert.ok(allText().join(" ").includes("#11 · Katotohanan ng Diyos"),mode+" changed selected hymn edition");
 }
 tap("Back");tap("Share");copied=undefined;
 await act(async()=>{tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Copy text").props.onPress();});
 assert.ok(copied.includes("#11 · Katotohanan ng Diyos"),"handout share changed selected hymn edition");
 tap("Conductor’s script");
 await act(async()=>{tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Copy text").props.onPress();});
 assert.ok(copied.includes("hymn number 11, “Katotohanan ng Diyos”"),"script share changed selected hymn edition");
 tap("Close");act(()=>tree.unmount());
 console.log("PASS exact native Tagalog catalogue selection preserves English program's selected hymn in preview, script, agenda, handout and copied share text");
})().catch(e=>{console.error(e);process.exitCode=1;});
