const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let App, saved, seen=0, scheme='light',viewport={width:390,height:844};
const mock = {
  react: React,
  "react-native": {
    useWindowDimensions: () => viewport,
    useColorScheme:()=>scheme,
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
        if(sql.includes("onboarding"))return {seen};
        return saved && { data: saved };
      },
      withTransactionSync: (fn) => fn(),
      runSync(sql, s) {
        if(sql.includes("onboarding")){seen=s;return;}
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
  const primaryId={Home:"home",Programs:"list",Members:"members",Settings:"settings"}[label];
  if(primaryId){
    for(let attempt=0;attempt<3;attempt++){
      const tab=buttons.find(b=>b.props.testID==="ward-bottom-"+primaryId);
      if(tab){act(()=>tab.props.onPress());return;}
      const back=buttons.find(b=>b.props.accessibilityLabel==="Back");
      if(!back)break;
      act(()=>back.props.onPress());buttons=tree.root.findAllByType("Pressable");
    }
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
const {PALETTE:p}=require("./appearance.cjs");
const rootBg=()=>tree.root.findAllByType("SafeAreaView")[0].props.style.backgroundColor;
const exists=id=>tree.root.findAllByProps({testID:id}).length>0;
const flatten=styles=>Object.assign({},...([styles].flat(Infinity).filter(x=>x&&typeof x==="object")));
act(()=>{tree=test.create(React.createElement(App));});
tap("Skip for now");assert.equal(rootBg(),"#f7f9fa");assert(exists("ward-hero-original-artwork"));
tap("Settings");tap("Dark");assert.equal(JSON.parse(saved).appearance,"dark");assert.equal(rootBg(),p.bg);
tap("Home");assert(exists("ward-hero-dark-artwork"));assert(!exists("ward-hero-original-artwork"));
const art=tree.root.findAllByType("SvgXml").find(x=>String(x.props.xml).includes("1372 778"));assert(art,"Full traced landscape must be rendered");
tap("Programs");const menu=tree.root.findAllByType("Pressable").find(b=>b.props.testID==="ward-program-menu");assert(menu);act(()=>menu.props.onPress());const sheet=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-program-action-sheet");assert(sheet);assert.equal(flatten(sheet.props.style).backgroundColor,p.surface);tap("Close");
tap("Calendar");
const month=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-month-calendar");assert(month);assert.equal(flatten(month.props.style).backgroundColor,p.surface);
assert.equal(rootBg(),p.bg);
tap("Home");tap("Sacrament Meeting");tap("Preview");
assert.equal(rootBg(),p.bg);
assert(tree.root.findAllByType("View").some(n=>{const s=flatten(n.props.style);return s.backgroundColor==="white"&&s.borderRadius===0}),"Paper preview must remain white in Dark");
// Actual rendered Program controls: explicit states and paper swatches.
const {palette}=require("./design-contrast.cjs"),{contrast}=require("./appearance.cjs");
const flatState=(n,pressed=false)=>flatten(typeof n.props.style==="function"?n.props.style({pressed}):n.props.style);
const nodeById=id=>tree.root.findAllByType("Pressable").find(n=>n.props.testID===id);
const renderedContrast=(n,fg,bg,pressed=false)=>{const style=flatState(n,pressed);assert.equal(style.backgroundColor,bg);const texts=n.findAllByType("Text").filter(x=>flatten(x.props.style).color===fg);assert(texts.length>0,"rendered "+(n.props.accessibilityLabel||n.props.testID)+" missing "+fg);assert(contrast(fg,bg)>=4.5)};
function pickerTheme(night){
 const c=palette(night);
 tap("Program");tap("Program design");
 const summary=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-design-summary");
 assert(summary);assert.equal(flatten(summary.props.style).backgroundColor,c.summary);
 assert(summary.findAllByType("Text").some(n=>flatten(n.props.style).color===c.text));
 for(const [category,selected] of [["header",1],["frame",7],["mark",1],["columns",0],["typography",0]]){
   const tab=nodeById("ward-design-tab-"+category);assert(tab);act(()=>tab.props.onPress());
   renderedContrast(nodeById("ward-design-tab-"+category),c.tabSelectedText,c.tabSelected);
   renderedContrast(nodeById("ward-design-tab-"+category),c.tabSelectedText,c.tabPressed,true);
   const options=tree.root.findAllByType("Pressable").filter(n=>(n.props.testID||"").startsWith("ward-design-option-"+category+"-"));
   assert(options.length>1);
   const chosen=options.find(n=>n.props.accessibilityState?.selected),other=options.find(n=>!n.props.accessibilityState?.selected);assert(chosen&&other);
   renderedContrast(chosen,c.selectedText,c.selected);renderedContrast(chosen,c.selectedText,c.selectedPressed,true);
   renderedContrast(other,c.text,c.control);renderedContrast(other,c.text,c.pressed,true);
   act(()=>other.props.onPress());assert(nodeById(other.props.testID).props.accessibilityState.selected);
 }
 tap("Program design");tap("Script");assert(!tree.root.findAllByType("Pressable").some(x=>x.props.accessibilityLabel==="Program design"));
 const actButton=tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Fullscreen script");assert(actButton);
 renderedContrast(actButton,c.solidText,c.solid);renderedContrast(actButton,c.solidText,c.solidPressed,true);
}
pickerTheme(true);
tap("Back");const conduct=tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Conduct");assert(conduct);
renderedContrast(conduct,palette(true).solidText,palette(true).solid);tap("Conduct");assert.equal(rootBg(),"#f7f9fa");
tap("Toggle night mode");assert.equal(rootBg(),"#102d44");
const nightEdit=tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Edit");assert(nightEdit);renderedContrast(nightEdit,palette(true).text,palette(true).control);
tap("Edit");assert.equal(rootBg(),p.bg);
tap("Settings");tap("Light");tap("Home");tap("Sacrament Meeting");tap("Preview");pickerTheme(false);
tap("Back");tap("Settings");tap("Dark");
console.log("PASS actual rendered Dark/Light design summary and all control state colors; Conduct and fullscreen Script controls");

act(()=>tree.unmount());act(()=>{tree=test.create(React.createElement(App));});assert.equal(rootBg(),p.bg);assert(exists("ward-hero-dark-artwork"));
tap("Settings");tap("System");assert.equal(JSON.parse(saved).appearance,"system");assert.equal(rootBg(),"#f7f9fa");
scheme="dark";act(()=>tree.update(React.createElement(App)));assert.equal(rootBg(),p.bg);
scheme="light";act(()=>tree.update(React.createElement(App)));assert.equal(rootBg(),"#f7f9fa");
scheme="dark";act(()=>tree.update(React.createElement(App)));tap("Light");assert.equal(rootBg(),"#f7f9fa");assert.equal(JSON.parse(saved).appearance,"light");
(async()=>{
 async function saveTemplate(mode,name,fg,bg){
  tap("Home");tap("Sacrament Meeting");tap("Save as template");
  const field=tree.root.findAllByType("TextInput").find(x=>x.props.testID==="ward-prompt-input");
  assert(field,"actual template name prompt missing");
  assert.equal(flatten(field.props.style).color,fg);
  assert.equal(flatten(field.props.style).backgroundColor,bg);
  assert.ok(field.props.placeholderTextColor&&field.props.cursorColor&&field.props.selectionColor);
  act(()=>field.props.onChangeText(name));
  await act(async()=>{tap("Save");await Promise.resolve()});
  assert(JSON.parse(saved).templates.some(t=>t.title===name),"template must be saved under the exact typed name");
 }
 await saveTemplate("light","QA Light Template","#173651","white");
 tap("Settings");tap("Dark");
 await saveTemplate("dark","QA Dark Template",p.text,p.field);
 viewport={width:844,height:390};act(()=>tree.update(React.createElement(App)));tap("Home");tap("Sacrament Meeting");tap("Save as template");
 let field=tree.root.findAllByType("TextInput").find(x=>x.props.testID==="ward-prompt-input");assert(field);act(()=>field.props.onFocus());
 const dialog=tree.root.findAllByType("View").find(x=>x.props.testID==="ward-dialog-box");assert(flatten(dialog.props.style).maxHeight<=125,"Short landscape prompt should fit above estimated keyboard");
 field=tree.root.findAllByType("TextInput").find(x=>x.props.testID==="ward-prompt-input");assert.equal(field.props.returnKeyType,"done");act(()=>field.props.onChangeText("QA Done Template"));
 field=tree.root.findAllByType("TextInput").find(x=>x.props.testID==="ward-prompt-input");await act(async()=>{field.props.onSubmitEditing();await Promise.resolve()});assert(JSON.parse(saved).templates.some(t=>t.title==="QA Done Template"),"Native Done must save exact typed template name");
 act(()=>tree.unmount());
 console.log("PASS actual template prompt Light and Dark text contrast, saved names, cursor and placeholder");
})().catch(e=>{console.error(e);process.exitCode=1});
console.log("PASS actual native Appearance component: local preference persistence, System device-color updates, exact dark SVG/light art, menu contrast, white paper preview and independent Conduct night mode (mocked OS).");
