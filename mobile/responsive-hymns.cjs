const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let App, saved;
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
  "expo-clipboard": { setStringAsync: async () => {} },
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
 tap("Calendar");
 assertCentered("Calendar");
 assert.ok(tree.root.findAllByType("Pressable").some(n=>/ · [1·]$/.test(n.props.accessibilityLabel||"")),"week count not separated");
 tap("Dashboard");
 tap("Sacrament Meeting");
 for(const label of ["Share","Preview & print","Conduct"])assertCentered(label);
 if(width>=720)assert.ok(tree.root.findAllByType("View").some(n=>n.props.testID==="ward-field-grid"),"explicit tablet grid rows unavailable");
 assert.ok(allText().some(t=>/^7 incomplete · 0 min$/.test(t)), "fragmented program count: "+allText().filter(t=>t.includes("incomplete")));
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
const p=require("./planner")({React,jsx:{},icon:()=>()=>null});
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
