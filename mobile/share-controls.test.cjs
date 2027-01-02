const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let reducedListener, appListener;
let dims={width:390,height:844,fontScale:1};
let App, saved, clipboard='', shared='', rejectUpload=false, scheme='light'; const posts=[],barCalls=[];
const {randomBytes,webcrypto}=require('node:crypto');
const originalFetch=global.fetch;
global.fetch=async(url,init)=>{assert.match(url,/https:\/\/ward-program-planner\.vercel\.app\/\.netlify\/functions\/program\?id=[a-f0-9]{64}/);assert.equal(init.method,'POST');assert.equal(init.headers.Origin,'https://ward-program-planner.vercel.app');posts.push(Buffer.from(init.body));return {status:rejectUpload?403:201};};
let tourSeen=0;
const mock = {
  react: React,
  "react-native": {
    useWindowDimensions: () => dims,
    useColorScheme: () => scheme,
    AccessibilityInfo:{isReduceMotionEnabled:async()=>false,addEventListener:(_,fn)=>{reducedListener=fn;return {remove(){}}}},
    AppState:{currentState:"active",addEventListener:(_,fn)=>{appListener=fn;return {remove(){}}}},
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
    useSafeAreaInsets:()=>({top:24,bottom:0,left:0,right:0}),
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
function assertClockBox(){
 const row=tree.root.findByProps({testID:"ward-live-timer-details"});
 const clock=tree.root.findByProps({testID:"ward-live-clock-box"});
 const reset=tree.root.findAllByType("Pressable").find(x=>x.props.testID==="ward-live-reset");
 assert(clock && reset);
 const style=reset.props.style({pressed:false});
 for(const key of ["minHeight","borderWidth","borderColor","borderRadius","backgroundColor","paddingHorizontal","paddingVertical"])assert.equal(clock.props.style[key],style[key],"clock/reset mismatch: "+key);
 assert.equal(row.props.style.alignItems,"stretch");assert.equal(clock.props.onPress,undefined);assert.equal(clock.props.accessibilityRole,undefined);
}
function allText(){return tree.root.findAllByType("Text").map(x=>React.Children.toArray(x.props.children).filter(y=>typeof y==="string").join("")).join(" ");}
(async()=>{
 try{
 await act(async()=>{tree=test.create(React.createElement(App));});
 if(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Skip for now"))await tap("Skip for now");else if(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Got it"))await tap("Got it");
 const nav=()=>tree.root.findAllByType("Pressable").filter(x=>/^ward-bottom-(home|list|members|settings)$/.test(x.props.testID||""));
 const selectTab=async id=>{const button=nav().find(x=>x.props.testID==="ward-bottom-"+id);assert.ok(button);await act(async()=>button.props.onPress());};
 for(const [width,height,fontScale] of [[320,740,1],[390,844,1],[768,1024,1],[1024,768,1],[768,1024,1.3],[390,844,1.4]]){
  dims={width,height,fontScale};await act(async()=>tree.update(React.createElement(App)));
  assert(tree.root.findByProps({testID:"ward-native-header-top"}));assert.equal(tree.root.findAllByProps({testID:"ward-menu-toggle"}).length,0);
  assert.deepEqual(nav().map(x=>x.props.accessibilityLabel),["Home","Programs","Members","Settings"]);
  assert.equal(nav().filter(x=>x.props.accessibilityState.selected).length,1);
  for(const b of nav()){assert.equal(b.props.accessibilityRole,"tab");assert.ok(b.props.style({pressed:false}).minHeight>=(width>=700&&height>=560?66:60));}
  const head=tree.root.findByProps({testID:"ward-native-header-top"});
  const headerButtons=head.findAllByType("Pressable");assert.equal(headerButtons.length,2,"brand + globe only");
  assert.ok(headerButtons.some(x=>x.props.testID==="ward-header-language"));assert.ok(!headerButtons.some(x=>x.props.accessibilityLabel==="Settings"));
  assert.equal(tree.root.findAllByProps({testID:"ward-native-footer-card"}).length,0,"Home no utility footer");
  await selectTab("settings");
  const footer=tree.root.findByProps({testID:"ward-native-footer-card"});assert(footer.findByProps({testID:"ward-footer-credit"}));
  const creditStyle=footer.findByProps({testID:"ward-footer-credit"}).props.style;assert.equal(Object.assign({},...creditStyle).textAlign,"center");assert.equal(footer.props.style.alignItems,"center");
  assert(footer.findByProps({testID:"ward-footer-privacy"}));assert.deepEqual(footer.findAllByType("Pressable").map(x=>x.props.accessibilityLabel),["Email angelobcaringal@gmail.com","GitHub project repository"]);
  await selectTab("home");assert.equal(nav()[0].props.accessibilityState.selected,true);
  console.log("PASS native fixed four-tab navigation and Settings utility footer",width,height,fontScale);
 }
 dims={width:390,height:844,fontScale:1};await act(async()=>tree.update(React.createElement(App)));
 for(const id of ["list","members","settings","home"]){await selectTab(id);assert.equal(nav().find(x=>x.props.testID==="ward-bottom-"+id).props.accessibilityState.selected,true);}
 const langTrigger=()=>tree.root.findAllByType("Pressable").find(x=>/Language — English/.test(x.props.accessibilityLabel||""));assert(langTrigger());await act(async()=>langTrigger().props.onPress());await tap("Cancel");assert(langTrigger());
 const headerLang=()=>tree.root.findAllByType("Pressable").find(x=>x.props.testID==="ward-header-language");
 const originalProgramData=JSON.parse(saved||"null");
 for(const [name,label] of [["Tagalog","Wika — Tagalog"],["Cebuano","Pinulongan — Cebuano"],["Bikol (Bicolano)","Wika — Bikol (Bicolano)"],["English","Language — English"]]){
  await act(async()=>headerLang().props.onPress());await tap(name);assert.equal(headerLang().props.accessibilityLabel,label);
 }
 if(originalProgramData)assert.deepEqual(JSON.parse(saved).list,originalProgramData.list);
 console.log("PASS native fixed four primary destinations, active state, language selector Cancel and preserved Settings utility links");
 await tap("Sacrament Meeting");await tap("Preview");await tap("Share");
 // The actual Share controls must remain framed and fit at phone/tablet widths.
 const flatten=style=>Array.isArray(style)?Object.assign({},...style.map(flatten)):style||{};
 for(const dark of [false,true]){
  scheme=dark?"dark":"light";
  for(const [width,height,fontScale] of [[320,740,1],[360,800,1],[390,844,1],[768,1024,1],[390,844,1.4]]){
   dims={width,height,fontScale};await act(async()=>tree.update(React.createElement(App)));
   const picker=tree.root.findAllByType("Pressable").find(n=>n.props.testID==="ward-share-language");
   assert(picker,"Share language selector missing");
   const ps=flatten(typeof picker.props.style==="function"?picker.props.style({pressed:false}):picker.props.style);
   assert.equal(ps.borderWidth,2);assert.equal(ps.width,"100%");assert.equal(ps.borderColor,dark?"#85a0b6":"#7a90a2");
   const tabs=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-share-tabs");
   assert.equal(tabs.props.style.width,"100%");
   assert.equal(tabs.props.style.flexDirection,width<330||fontScale>1.35?"column":"row");
   const buttons=tabs.findAllByType("Pressable");
   assert.equal(buttons.length,2);assert.equal(buttons[0].props.accessibilityState.selected,true);
   const sizes=buttons.map(b=>flatten(b.props.style({pressed:false})));
   if(tabs.props.style.flexDirection==="row")assert.ok(sizes[1].flex>sizes[0].flex);
   else assert.ok(sizes.every(x=>x.width==="100%"));
  }
 }
 scheme="light";dims={width:390,height:844,fontScale:1};await act(async()=>tree.update(React.createElement(App)));
 await tap("English");await tap("Tagalog");await tap("Tagalog");await tap("English");
 await tap("Conductor’s script");await tap("Program");
 console.log("PASS Share language border and responsive tabs in light/dark, including language selection");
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
 // New programs default to Reverent Classic; explicitly switch to the legacy layout for the existing legacy Conduct/night regression checks below.
 await tap("Program design");
 assert(tree.root.findAllByType("Pressable").some(x=>x.props.accessibilityLabel==="Reverent Classic"&&x.props.accessibilityState?.selected));
 await tap("Original layout");await tap("Border");await tap("Original leaves");await tap("Icon");await tap("Original symbol");await tap("Columns");await tap("One column");
 await tap("Program design");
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
  const second=shell.findAllByType("View").filter(n=>n.props.testID==="ward-conduct-secondary-actions");
  assert.equal(second.length,compact?1:0);
  if(compact)assert.deepEqual(labels(second[0]),["Decrease text size","Increase text size","Toggle night mode"]);
  for(const slot of shell.findAllByType("View").filter(n=>n.props.testID==="ward-conduct-control-slot"))assert(slot.props.style.width>=48);
  assert.equal(shell.findByProps({testID:"ward-live-timer"}).props.style.width,"100%");
  assert.deepEqual(labels(shell.findByProps({testID:"ward-live-timer-details"})),["Reset"]);
  assertClockBox();
  console.log("PASS Conduct compact top toolbar",width,height,fontScale);
 }
 dims={width:390,height:844,fontScale:1};await act(async()=>tree.update(React.createElement(App)));
 const language=()=>tree.root.findAllByType("Pressable").find(x=>x.props.testID==="ward-live-language");
 const openPicker=async()=>{await act(async()=>language().props.onPress());const modal=tree.root.findAllByType("Modal").find(x=>x.props.testID==="ward-live-language-dialog");assert(modal);assert.equal(modal.props.accessibilityLabel,"Language");const texts=modal.findAllByType("Text").map(x=>x.props.children);assert.deepEqual(texts,["English","Tagalog","Cebuano","Bikol (Bicolano)","Cancel"]);return modal;};
 assert.equal(language().props.accessibilityLabel,"Language · English");
 let picker=await openPicker();assert.equal(picker.findAllByType("Pressable").find(x=>x.props.accessibilityLabel==="English").props.accessibilityState.selected,true);
 await tap("Cancel");assert.equal(language().props.accessibilityLabel,"Language · English");
 await openPicker();await tap("Tagalog");assert.equal(language().props.accessibilityLabel,"Language · Tagalog");
 picker=await openPicker();assert.equal(picker.findAllByType("Pressable").find(x=>x.props.accessibilityLabel==="Tagalog").props.accessibilityState.selected,true);
 await tap("Cebuano");assert.equal(language().props.accessibilityLabel,"Language · Cebuano");await openPicker();await tap("Bikol (Bicolano)");assert.equal(language().props.accessibilityLabel,"Language · Bikol (Bicolano)");await openPicker();await tap("English");
 assert.equal(language().props.accessibilityLabel,"Language · English");console.log("PASS Conduct accessible language picker: no concatenated heading, selected language, four options, Cancel, all languages");
 const val=()=>tree.root.findByProps({testID:"ward-countdown-value"}).props.children;
 const endText=()=>tree.root.findByProps({testID:"ward-countdown-end"}).props.children;
 const xml=()=>tree.root.findByProps({testID:"ward-hourglass"}).findByType("SvgXml").props.xml;
 const secs=t=>t.split(":").reduce((a,b)=>60*a+Number(b),0);
 assert.match(val(),/^\d{2}:\d{2}:\d{2}$/);
 assert.match(endText(),/^Ends at /);
 const timeBefore=secs(val()),endBefore=endText(),xmlBefore=xml();
 assert(xmlBefore.includes("<circle"));
 await act(async()=>{await new Promise(r=>setTimeout(r,1300))});
 assert(secs(val())<timeBefore,"remaining countdown did not decrease");
 assert.equal(endText(),endBefore,"end time should stay fixed during countdown");
 assert.notEqual(xml(),xmlBefore,"hourglass phase/fill did not advance");
 await act(async()=>reducedListener(true));assert(!xml().includes("<circle"),"reduced motion should hide moving grains");
 await act(async()=>reducedListener(false));assert(xml().includes("<circle"));
 await act(async()=>appListener("background"));assert(!xml().includes("<circle"),"inactive app stopped grain animation");
 await act(async()=>appListener("active"));assert(xml().includes("<circle"));
 await tap("Increase text size");await tap("Decrease text size");await tap("Reset");
 assert.equal(val(),"01:00:00","Reset restores the template's actual 60-minute countdown");
 assert.match(tree.root.findByProps({testID:"ward-live-timer-clock"}).props.children[1],/00:00:00/);
 const {hourglassSvg}=require("./countdown");
 const args={remainingMs:30000,durationMs:60000,elapsedMs:30000,motion:true,night:false};
 assert.notEqual(hourglassSvg(args),hourglassSvg({...args,elapsedMs:31000,remainingMs:29000}));
 assert(!hourglassSvg({...args,motion:false}).includes("<circle"));
 assert(!hourglassSvg({...args,remainingMs:0}).includes("<circle"));
 assert(!hourglassSvg({...args,remainingMs:-1000}).includes("<circle"));
 assert(hourglassSvg({...args,remainingMs:0,night:true}).includes("#f4bd91"));
 console.log("PASS actual timer tick and Reset callbacks, fixed calculated end time, hourglass phase, reduced motion, app inactive and overtime states");
 await tap("Toggle night mode");
 assertClockBox();
 await openPicker();await tap("Cancel");
 assert.equal(tree.root.findAllByType("SafeAreaView")[0].props.style.backgroundColor,"#102d44");
 await tap("Internal agenda");
 const backing=tree.root.findByProps({testID:"ward-dark-logo-backing"});assert.equal(backing.props.style.backgroundColor,"#fffdf7");
 const logo=backing.findByType("Image");assert.equal(logo.props.resizeMode,"contain");assert.deepEqual(logo.props.style,{width:76,height:108});
 await tap("Script");
 await tap("Toggle fullscreen");assert(barCalls.some(x=>x[0]==="status"&&x[1]===true));
 await tap("Teleprompter");
 const toolbar=tree.root.findByProps({testID:"ward-prompter-toolbar"});assert.equal(toolbar.props.style.width,"100%");
 const slider=tree.root.findByType("Slider");assert.equal(slider.props.style.flex,1);assert.equal(slider.props.style.maxWidth,undefined);
 await tap("Sections");await tap("Toggle fullscreen");await tap("Toggle night mode");
 assert.equal(tree.root.findAllByType("SafeAreaView")[0].props.style.backgroundColor,"#f7f9fa");
 await tap("Internal agenda");assert.equal(tree.root.findAllByProps({testID:"ward-dark-logo-backing"}).length,0);
 await tap("Script");await tap("Edit");
 const rootScroll=tree.root.findAllByType("ScrollView")[0];assert.equal(rootScroll.props.contentContainerStyle.paddingBottom,32);
 console.log("PASS live root dark/light safe area, full-width prompter toolbar and flexible slider, fullscreen exit, restore normal root padding");
 await act(async()=>tree.unmount());
 console.log("PASS native Copy link, Share link, QR uses cached secure URL, copy text, no silent long fallback, explicit offline copy, retry on new document; OS services mocked");
 }finally{global.fetch=originalFetch;}
})().catch(e=>{console.error(e);process.exit(1);});
