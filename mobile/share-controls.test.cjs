const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let dims={width:390,height:844,fontScale:1};
let App, saved, clipboard='', shared='', rejectUpload=false; const posts=[],barCalls=[];
const {randomBytes,webcrypto}=require('node:crypto');
const originalFetch=global.fetch;
global.fetch=async(url,init)=>{assert.match(url,/https:\/\/ward-program-planner\.vercel\.app\/\.netlify\/functions\/program\?id=[a-f0-9]{64}/);assert.equal(init.method,'POST');assert.equal(init.headers.Origin,'https://ward-program-planner.vercel.app');posts.push(Buffer.from(init.body));return {status:rejectUpload?403:201};};
const mock = {
  react: React,
  "react-native": {
    useWindowDimensions: () => dims,
    View: "View",
    Text: "Text",
    Pressable: "Pressable",
    TextInput: "TextInput",
    ScrollView: "ScrollView",
    Modal: "Modal",
    Switch: "Switch",
    Image: "Image",
    StatusBar: Object.assign(()=>null,{setHidden:value=>barCalls.push(["status",value])}),
    ActivityIndicator: "ActivityIndicator",
    Share: {share:async ({message})=>{shared=message;}},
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
  "expo-crypto": { randomUUID: () => crypto.randomUUID(), getRandomBytesAsync:async n=>new Uint8Array(randomBytes(n)), digest:(_,key)=>webcrypto.subtle.digest("SHA-256",key), CryptoDigestAlgorithm:{SHA256:"SHA-256"} },
  "expo-clipboard": { setStringAsync: async x=>{clipboard=x;} },
  "expo-navigation-bar": {setVisibilityAsync:async value=>barCalls.push(["navigation",value])},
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
const act=test.act;
async function tap(label){
 const b=tree.root.findAllByType("Pressable").find(x=>x.props.accessibilityLabel===label);
 assert.ok(b,"Missing control "+label);
 await act(async()=>{await b.props.onPress();});
}
function allText(){return tree.root.findAllByType("Text").map(x=>React.Children.toArray(x.props.children).filter(y=>typeof y==="string").join("")).join(" ");}
(async()=>{
 try{
 await act(async()=>{tree=test.create(React.createElement(App));});
 await tap("Got it");await tap("Sacrament Meeting");await tap("Preview & print");await tap("Share");
 await tap("Copy link");
 assert.match(clipboard,/^https:\/\/ward-program-planner\.vercel\.app\/#s[A-Za-z0-9_-]{22}$/);
 assert(allText().includes("Secure link copied"));
 const first=clipboard;assert.equal(posts.length,1);
 await tap("Share link");assert.equal(shared,first);assert.equal(posts.length,1);
 await tap("QR code");assert.equal(tree.root.findByType("QRCode").props.value,first);assert.equal(posts.length,1);
 await tap("Copy text");assert(clipboard.includes("Sacrament Meeting"));assert.equal(posts.length,1);
 await tap("Conductor’s script");
 rejectUpload=true;const previous=clipboard;
 await tap("Copy link");assert.equal(clipboard,previous);assert(allText().includes("Short link unavailable"));assert.equal(posts.length,2);
 await tap("Copy offline link (long)");assert(clipboard.includes("#program-v1="));assert.equal(posts.length,2);
 const offline=clipboard;
 if(tree.root.findAllByType("Pressable").some(x=>x.props.accessibilityLabel==="Offline QR (long)")){await tap("Offline QR (long)");assert.equal(tree.root.findByType("QRCode").props.value,offline);assert.equal(posts.length,2);}
 rejectUpload=false;await tap("Copy link");assert.match(clipboard,/#s[A-Za-z0-9_-]{22}$/);assert.notEqual(clipboard,first);assert.equal(posts.length,3);
 await tap("Close");
 await tap("Back");await tap("Conduct");
 // Verify the toolbar's actual component grouping at common widths and
 // accessibility font scales; emulator evidence separately measures pixels.
 const labels=n=>n.findAllByType("Pressable").map(x=>x.props.accessibilityLabel);
 for(const [width,height,fontScale] of [[320,740,1],[360,800,1],[390,844,1],[768,1024,1],[844,390,1],[390,844,1.4]]){
  dims={width,height,fontScale};
  await act(async()=>tree.update(React.createElement(App)));
  const shell=tree.root.findByProps({testID:"ward-live-toolbar"});
  const top=shell.findByProps({testID:"ward-conduct-top-actions"});
  const head=shell.findByProps({testID:"ward-live-toolbar-header"});
  assert.equal(head.props.style.flexDirection,"row");
  assert.deepEqual(labels(shell.findByProps({testID:"ward-live-toolbar-edit"})),["Edit"]);
  const compact=width<360||fontScale>1.2;
  assert.deepEqual(labels(top),compact?["Toggle fullscreen"]:["Decrease text size","Increase text size","Toggle night mode","Toggle fullscreen"]);
  const second=shell.findAllByProps({testID:"ward-conduct-secondary-actions"});
  assert.equal(second.length,compact?1:0);
  if(compact)assert.deepEqual(labels(second[0]),["Decrease text size","Increase text size","Toggle night mode"]);
  for(const slot of shell.findAllByProps({testID:"ward-conduct-control-slot"}))assert(slot.props.style.width>=48);
  assert.equal(shell.findByProps({testID:"ward-live-timer"}).props.style.width,"100%");
  assert.deepEqual(labels(shell.findByProps({testID:"ward-live-timer-details"})),["Reset"]);
  console.log("PASS Conduct compact top toolbar",width,height,fontScale);
 }
 dims={width:390,height:844,fontScale:1};await act(async()=>tree.update(React.createElement(App)));
 await tap("Increase text size");await tap("Decrease text size");await tap("Reset");
 await tap("Toggle night mode");
 assert.equal(tree.root.findAllByType("SafeAreaView")[0].props.style.backgroundColor,"#102d44");
 await tap("Agenda");
 const backing=tree.root.findByProps({testID:"ward-dark-logo-backing"});assert.equal(backing.props.style.backgroundColor,"#fffdf7");
 const logo=backing.findByType("Image");assert.equal(logo.props.resizeMode,"contain");assert.deepEqual(logo.props.style,{width:76,height:108});
 await tap("Script");
 await tap("Toggle fullscreen");assert(barCalls.some(x=>x[0]==="status"&&x[1]===true));
 await tap("Teleprompter");
 const toolbar=tree.root.findByProps({testID:"ward-prompter-toolbar"});assert.equal(toolbar.props.style.width,"100%");
 const slider=tree.root.findByType("Slider");assert.equal(slider.props.style.flex,1);assert.equal(slider.props.style.maxWidth,undefined);
 await tap("Sections");await tap("Toggle fullscreen");await tap("Toggle night mode");
 assert.equal(tree.root.findAllByType("SafeAreaView")[0].props.style.backgroundColor,"#f7f9fa");
 await tap("Agenda");assert.equal(tree.root.findAllByProps({testID:"ward-dark-logo-backing"}).length,0);
 await tap("Script");await tap("Edit");
 const rootScroll=tree.root.findAllByType("ScrollView")[0];assert.equal(rootScroll.props.contentContainerStyle.paddingBottom,32);
 console.log("PASS live root dark/light safe area, full-width prompter toolbar and flexible slider, fullscreen exit, restore normal root padding");
 await act(async()=>tree.unmount());
 console.log("PASS native Copy link, Share link, QR uses cached secure URL, copy text, no silent long fallback, explicit offline copy, retry on new document; OS services mocked");
 }finally{global.fetch=originalFetch;}
})().catch(e=>{console.error(e);process.exitCode=1;});
