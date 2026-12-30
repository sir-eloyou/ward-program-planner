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
 for(const [label,value] of Object.entries(sampleFields))await act(async()=>field(label).props.onChangeText(value));
 await press("Preview");await press("Program design");
 for(let header=1;header<6;header++)for(let typography=0;typography<3;typography++){
  await press("Header");await press(design.headers[header]);await press("Type");await press(design.typographyOptions[typography]);
  assert.equal(JSON.parse(saved).list[0].paperStyle.header,header);assert.equal(JSON.parse(saved).list[0].paperStyle.typography,typography);
  await press("Print / PDF");const o=captured.pop();assert(o.html.includes('paper-head-'+header+' paper-type-'+typography));assert(o.html.includes('aria-label="The Church of Jesus Christ of Latter-day Saints"'));assert(o.html.includes("font-family:WardLora"));for(const line of design.churchLines(typography))assert(o.html.includes(line));
  for(const value of Object.values(sampleFields))assert.ok(o.html.includes(value),"Missing wrapped header field: "+value);
  assert.ok(o.html.includes(require("./paper-header-metrics.cjs").compactHeaderCss()));
  fs.writeFileSync(output+`/header-${header}-type-${typography}.html`,o.html);
 }
 await press("Header");await press(design.headers[0]);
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
 console.log("26 exact native print / share HTML cases captured (including two Bikol paths)");
})().catch(e=>{console.error(e);process.exitCode=1;});
