const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
const fs = require("node:fs");
let App, saved, captured=[];
const output = process.env.PDF_CAPTURE_DIR || "../live-qa/rn-html";
fs.mkdirSync(output,{recursive:true});
let tourSeen=0;
const mock = {
  react: React,
  "react-native": {
    useWindowDimensions: () => ({ width: 390, height: 844 }),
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
      getFirstSync(sql) {
        if(sql.includes("onboarding"))return {seen:tourSeen||0};
        return saved && { data: saved };
      },
      withTransactionSync: (fn) => fn(),
      runSync(sql, s) {
        if(sql.includes("onboarding")){tourSeen=s;return;}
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
  "expo-asset": { Asset: { fromModule:()=>{throw Error("Bundled drawable filesystem access is not permitted for print")}} },
  "expo-file-system/legacy": { readAsStringAsync:async()=>{throw Error("Print must embed the logo without filesystem reads")}},
  "expo-print": {
    printAsync:async(opts)=>{captured.push(opts);},
    printToFileAsync:async(opts)=>{captured.push(opts);return {uri:"mock.pdf"};},
  },
  "expo-sharing": {shareAsync:async()=>{}},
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

async function press(label) {
 let b=tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel===label);
 assert.ok(b, "Missing "+label);
 await act(async()=>{b.props.onPress(); await new Promise(resolve=>setImmediate(resolve));});
}
function field(label) {
 const x=tree.root.findAllByType("TextInput").find(n=>n.props.placeholder===label||n.props.accessibilityLabel===label);
 assert.ok(x,"Missing "+label);return x;
}
(async()=>{
 await act(async()=>{tree=test.create(React.createElement(App));});
 if(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Skip for now"))await press("Skip for now");else if(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Got it"))await press("Got it");await press("Sacrament Meeting");
 const frames=require("./design").frames,marks=require("./design").marks;
 const rows=[];
 for(let i=0;i<12;i++){
  const value=["","0","10"][i%3];
  await act(async()=>field("Not recorded").props.onChangeText(value));
  await press("Preview");await press("Program design");
  if(i===0){await press("Script");assert(!tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Program design"));assert(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Print / PDF"));await press("Program");assert(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Program design"));}
  await press("Border");await press(frames[i]);await press("Icon");await press(marks[i]);
  assert.deepEqual(JSON.parse(saved).list[0].paperStyle,{frame:i,mark:i,header:1,columns:0,typography:0});
  await press("Print / PDF");
  assert.ok(captured.length, "Print adapter didn't deliver HTML");
  let opts=captured.pop();
  assert.equal(opts.html.includes("Attendance: "+value),!!value);
  if(i===0) assert.ok(opts.html.includes("data:image/png;base64,"+fs.readFileSync("church-symbol.png").toString("base64")));
  fs.writeFileSync(output+`/print-${i}.html`,opts.html);
  await press("Share");
  await press("Share PDF");
  assert.ok(captured.length, "Share adapter didn't deliver HTML");
  opts=captured.pop();
  assert.equal(opts.html.includes("Attendance: "+value),!!value);
  if(i===0) assert.ok(opts.html.includes("data:image/png;base64,"+fs.readFileSync("church-symbol.png").toString("base64")));
  fs.writeFileSync(output+`/share-${i}.html`,opts.html);
  rows.push({variant:i,value,frame:frames[i],mark:marks[i]});
  await press("Close");await press("Back");
 }
 const design=require("./design");
 const previousFields=Object.fromEntries(["Title","Ward / Branch","Stake / District"].map(label=>[label,field(label).props.value||""]));
 const sampleFields={"Title":"Sacrament Meeting with a Special Program","Ward / Branch":"Maple Valley Example Branch","Stake / District":"Cedar Mountain Example Stake"};
 // Actual native React tree vs the precise print HTML for the same selection,
 // at measured phone/tablet widths and full / 1/2 page. This catches the old
 // device-width stacking bug rather than checking only selected labels.
 const parity=[];
 const roleIds={"ward-paper-header-mark":"mark","ward-paper-church-name":"church","ward-paper-header-unit":"unit","ward-paper-header-meta":"meta"};
 function headerTree(){return tree.root.findAllByType("View").find(n=>n.props.testID==="ward-paper-header");}
 function selectedRoles(node){
   const out=[];function walk(x){if(typeof x==="string"||typeof x==="number")return;if(x.type==="View"&&roleIds[x.props?.testID])out.push(roleIds[x.props.testID]);for(const c of x.children||[])walk(c);}walk(node);return out;
 }
 function expectedRoles(header){return header===3?["church","unit","mark","meta"]:header===5?["meta","church","mark","unit"]:["mark","church","unit","meta"];}
 async function inspectHeader(header,typography,half,opts){
   const expected=expectedRoles(header),layout=require("./paper-header-metrics.cjs").previewHeaderPlan(header,{half,width:248}).layout;
   // Compare order against the actual generated print markup, not a duplicate mock header.
   const html=opts.html.match(/<header class="paper-head[^"]*">[\s\S]*?<\/header>/)[0];
   const printedOrder=Object.entries({mark:html.search(/<svg|<img/),church:html.indexOf('<div class="paper-church"'),unit:html.indexOf('<div class="paper-unit-block"'),meta:html.indexOf('<div class="paper-meta-block"')}).sort((a,b)=>a[1]-b[1]).map(x=>x[0]);
   assert.deepEqual(printedOrder,expected,"print order "+header);
   assert.equal(opts.html.includes("<body class='paper-half'>"),half);
   for(const width of [248,326,660]){
    let node=headerTree();assert(node);await act(async()=>node.props.onLayout({nativeEvent:{layout:{width}}}));node=headerTree();
    assert.deepEqual(selectedRoles(node),expected,"preview order "+header+" half "+half+" width "+width);
    assert(node.findAllByType("View").some(n=>n.props.testID==="ward-paper-layout-"+layout));
    const split=node.findAllByType("View").find(n=>n.props.testID==="ward-paper-header-split");
    const first=node.findAllByType("View").find(n=>n.props.testID==="ward-paper-header-first");
    assert.equal(!!split,header===4&&!half);assert.equal(!!first,header===5&&!half);
    if(split)assert.equal(split.props.style.flexDirection,"row");if(first)assert.equal(first.props.style.flexDirection,"row");
    const identity=node.findAllByType("View").find(n=>n.props.testID==="ward-paper-header-identity");
    assert.equal(!!identity,header===2||header===4);if(identity)assert.equal(identity.props.style.flexDirection,"row");
    assert.equal(node.findAllByType("View").filter(n=>n.props.testID==="ward-paper-header-rule").length,[1,5].includes(header)?1:0);
    const lines=node.findAllByType("View").find(n=>n.props.testID==="ward-paper-church-name").findAllByType("Text");
    assert.deepEqual(lines.map(n=>n.children.join("")),design.churchLines(typography));
    if(typography>=3){const tf=require("./paper-typefaces.cjs").typeface(typography);assert.deepEqual(lines.map(n=>[n.props.style].flat(Infinity).filter(Boolean).reverse().find(s=>s.fontFamily)?.fontFamily),[tf.outer,tf.title,tf.outer]);}
    assert(lines.every(n=>n.props.allowFontScaling===false&&n.props.numberOfLines==null),"no clipped or accessibility-scaled paper header lines");
    for(const val of Object.values(sampleFields))assert(node.findAllByType("Text").some(n=>n.children.join("")===val),val);
    parity.push({header,typography,half,width,layout,order:expected});
   }
 }

 for(const [label,value] of Object.entries(sampleFields))await act(async()=>field(label).props.onChangeText(value));
 await press("Preview");await press("Program design");
 for(let header=1;header<6;header++)for(let typography=0;typography<6;typography++){
  await press("Header");await press(design.headers[header]);await press("Type");await press(design.typographyOptions[typography]);
  assert.equal(JSON.parse(saved).list[0].paperStyle.header,header);assert.equal(JSON.parse(saved).list[0].paperStyle.typography,typography);
  await press("Print / PDF");const o=captured.pop();assert(o.html.includes('paper-head-'+header+' paper-type-'+typography));assert(o.html.includes('aria-label="The Church of Jesus Christ of Latter-day Saints"'));assert(o.html.includes("font-family:WardLora"));for(const line of design.churchLines(typography))assert(o.html.includes(line));
  for(const value of Object.values(sampleFields))assert.ok(o.html.includes(value),"Missing wrapped header field: "+value);
  assert.ok(o.html.includes(require("./paper-header-metrics.cjs").compactHeaderCss()));
  fs.writeFileSync(output+`/header-${header}-type-${typography}.html`,o.html);
  await inspectHeader(header,typography,false,o);
  let halfSwitch=tree.root.findAllByType("Switch").find(n=>n.props.testID==="ward-preview-half");assert(halfSwitch);
  await act(async()=>halfSwitch.props.onValueChange(true));
  await press("Print / PDF");const h=captured.pop();await inspectHeader(header,typography,true,h);
  fs.writeFileSync(output+`/half-header-${header}-type-${typography}.html`,h.html);
  halfSwitch=tree.root.findAllByType("Switch").find(n=>n.props.testID==="ward-preview-half");await act(async()=>halfSwitch.props.onValueChange(false));
 }
 fs.writeFileSync(output+"/header-parity.json",JSON.stringify(parity));assert.equal(parity.length,180);console.log("PASS actual 180 native preview / print header parity cases full and half page");
 await press("Header");await press(design.headers[0]);assert(!headerTree(),"Original native preview must retain legacy header");
 await press("Print / PDF");const legacy=captured.pop();assert.ok(legacy.html.includes('<header class="paper-head paper-head-0">'));fs.writeFileSync(output+"/legacy-original-header.html",legacy.html);
 await press("Back");
 for(const [label,value] of Object.entries(previousFields))await act(async()=>field(label).props.onChangeText(value));
 await press("Program language · Use app defaults");await press("Bikol (Bicolano)");
 await press("Preview");await press("Print / PDF");
 let bikol=captured.pop();assert.ok(bikol.html.includes("Pagtipon para sa Sakramento")&&bikol.html.includes("Bikol wording draft"));
 fs.writeFileSync(output+"/bikol-print.html",bikol.html);
 await press("Share");await press("Share PDF");bikol=captured.pop();assert.ok(bikol.html.includes("Pagtipon para sa Sakramento")&&bikol.html.includes("Bikol wording draft"));
 fs.writeFileSync(output+"/bikol-share.html",bikol.html);await press("Close");await press("Back");
 fs.writeFileSync(output+"/cases.json",JSON.stringify(rows));
 await act(async()=>tree.unmount());
 console.log("56 exact native print / share HTML cases captured (including two Bikol paths)");
})().catch(e=>{console.error(e);process.exitCode=1;});
