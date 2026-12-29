const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let App, saved, seen=0, programWrites=0;
const mock = {
  react: React,
  "react-native": {
    useWindowDimensions: () => ({ width:Number(process.env.TOUR_QA_WIDTH||390), height:Number(process.env.TOUR_QA_HEIGHT||844), fontScale:Number(process.env.TOUR_QA_SCALE||1) }),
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
        programWrites++;saved = s;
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

const create=()=>act(()=>{tree=test.create(React.createElement(App));});
const found=id=>tree.root.findAll(n=>n.props.testID===id).length>0;
const unmount=()=>act(()=>tree.unmount());
const guideButton=label=>{
  const guide=tree.root.findAll(n=>n.type==="View"&&n.props.testID==="ward-guided-tour")[0];
  const button=guide.findAllByType("Pressable").filter(b=>b.props.accessibilityLabel===label).at(-1);
  assert.ok(button,"Guide button absent "+label);
  act(()=>button.props.onPress());
};
create();assert.ok(found("ward-tour-offer"));
assert.ok(!found("ward-native-header"),"Dashboard must not mount before first launch welcome choice");
assert.ok(found("ward-welcome-logo")&&found("ward-welcome-advisory"));
const welcome=tree.root.findAll(n=>n.type==="ScrollView"&&n.props.testID==="ward-tour-offer")[0];assert.equal(welcome.props.style.backgroundColor,"#153650");
const icon=tree.root.findAll(n=>n.type==="SvgXml").find(n=>n.props.xml?.includes("M3 42h45")||n.props.xml?.includes("M3 42h42"));assert.ok(icon);assert.ok(!icon.props.xml.includes("<rect"),"Welcome icon must have no tile or badge");
assert.equal(programWrites,0);

tap("Start tour");assert.equal(seen,1);assert.equal(programWrites,0);
const layout=tree.root.findAll(n=>n.type==="View"&&n.props.testID==="ward-tour-layout")[0];
const width=Number(process.env.TOUR_QA_WIDTH||390),height=Number(process.env.TOUR_QA_HEIGHT||844);
assert.equal(layout.props.style.flexDirection,width>=650&&width>height?"row":"column");
const side=tree.root.findAll(n=>n.type==="View"&&n.props.testID==="ward-tour-instructions")[0];
if(width>=650&&width>height){assert.ok(side.props.style.width<=380);assert.equal(side.props.style.borderLeftWidth,2);assert.equal(side.props.style.borderTopWidth,0);}
else{assert.equal(side.props.style.width,undefined);assert.equal(side.props.style.borderTopWidth,2);}

for(const target of ["new","template","assignment","share","timer","attendance"]){
  assert.ok(found("ward-tour-highlight-"+target),"Actual target missing "+target);
  if(target==="template"&&width>=650&&width>height){
    const sampleTarget=tree.root.findAll(n=>n.type==="View"&&n.props.testID==="ward-tour-highlight-template")[0];
    const tile=sampleTarget.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Sacrament Meeting");
    const tileWidth=tile.props.style({pressed:false}).findLast(v=>v&&typeof v.width==="number").width;
    assert.ok(tileWidth>160,"Practice template cards must respect the sample pane, not full screen width.");
  }
  if(target==="assignment"){guideButton("Back");assert.ok(found("ward-tour-highlight-template"));guideButton("Next");assert.ok(found("ward-tour-highlight-assignment"));}
  guideButton(target==="attendance"?"Finish":"Next");
}
assert.ok(!found("ward-guided-tour"));assert.equal(programWrites,0);
tap("Sacrament Meeting");act(()=>tree.root.findAllByType("TextInput").find(n=>n.props.placeholder==="Not recorded").props.onChangeText("17"));
const savedBefore=saved,writesBefore=programWrites;
tap("Back");tap("Settings");tap("Replay guided tour");
assert.ok(found("ward-tour-highlight-new"));guideButton("Skip");
assert.equal(saved,savedBefore);assert.equal(programWrites,writesBefore);assert.equal(JSON.parse(saved).list[0].attendance,17);
unmount();create();if(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Got it"))tap("Got it");
assert.ok(!found("ward-tour-offer"));unmount();
saved=undefined;seen=0;create();
assert.ok(found("ward-tour-offer"));assert.ok(!found("ward-native-header"));tap("Skip for now");assert.ok(found("ward-native-header"));assert.equal(seen,1);unmount();create();assert.ok(!found("ward-tour-offer"));assert.ok(found("ward-native-header"));unmount();
console.log("Native components: first-launch offer, actual six highlighted targets, Back, Finish, once, Settings replay, Skip, original record retention PASS");
