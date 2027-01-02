const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let App, saved;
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
const iconNavigationSeen=new Set();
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
  if(b&&["Back","Close"].includes(label)&&b.findAllByType("SvgXml").length&&b.findAllByType("Text").length===0)
    iconNavigationSeen.add(label);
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
act(() => {
  tree = test.create(React.createElement(App));
});
if(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Skip for now"))tap("Skip for now");
else if(tree.root.findAllByType("Pressable").some(b=>b.props.accessibilityLabel==="Got it"))tap("Got it");
tap("Sacrament Meeting");
act(() =>
  tree.root
    .findAllByType("TextInput")
    .find((n) => n.props.placeholder === "Not recorded")
    .props.onChangeText("10"),
);
assert.equal(JSON.parse(saved).list[0].attendance, 10);
tap("Preview");
tap("Program design");
tap("Border");tap("Olive branch");
tap("Icon");tap("Lily");
assert.deepEqual(JSON.parse(saved).list[0].paperStyle, { frame: 4, mark: 4,header:1,columns:0,typography:0 });
tap("Share");
tap("Conductor’s script");
tap("Close");
tap("Back");
tap("Conduct");
tap("Teleprompter");
tap("Sections");
tap("Edit");
tap("Back");
assert.ok(tree.root.findAllByType("Pressable").some(n=>n.props.testID==="ward-bottom-list"&&n.props.accessibilityState.selected),"Editor Back returns to Programs");
tap("Programs");
tap("Calendar");
tap("Members");
tap("Home");
tap("Settings");
act(() => tree.unmount());
console.log("Native component tree navigation passed using mocked OS services");

assert(iconNavigationSeen.has("Back")&&iconNavigationSeen.has("Close"),"Accessible Back and Close use icons without visible text");
