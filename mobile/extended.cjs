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
(async()=>{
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
tap("Programs");
tap("Calendar");
tap("Members");

const data=()=>JSON.parse(saved)
const field=label=>tree.root.findAllByType("TextInput").find(n=>n.props.placeholder===label||n.props.accessibilityLabel===label)
function enter(label,value){const f=field(label);assert.ok(f,'Missing '+label);act(()=>f.props.onChangeText(value))}
function accordion(text){
 const el=tree.root.findAllByType('Pressable').find(el=>el.props.accessibilityState?.expanded!==undefined&&el.findAllByType('Text').some(t=>t.children.join('').includes(text)))
 assert.ok(el,'missing '+text)
 act(()=>el.props.onPress())
}
enter('Search or add a name','Synthetic Member')
tap('Save')
assert.equal(data().members[0],'Synthetic Member')
tap('Programs')
tap('List') // Return to the dedicated program browser.
async function programAction(key){
 const menu=tree.root.findAllByType("Pressable").find(n=>n.props.testID==="ward-program-menu");
 assert.ok(menu,"Missing accessible program menu");
 act(()=>menu.props.onPress());
 const action=tree.root.findAllByType("Pressable").find(n=>n.props.testID==="ward-program-action-"+key);
 assert.ok(action,"Missing program menu action "+key);
 await act(async()=>{action.props.onPress();await new Promise(resolve=>setTimeout(resolve,300))});
}
await programAction('archive')
assert.ok(data().list[0].archived)
tap('Archived')
await programAction('restore');tap('Upcoming')
assert.ok(!data().list[0].archived)
await programAction('duplicate')
assert.equal(data().list[0].attendance,null)
assert.equal(data().list[1].attendance,10)
accordion('Welcome')
tap('Edit this line')
enter('Custom script','Private synthetic wording')
assert.equal(data().list[0].items[0].script[0],'Private synthetic wording')
tap('arrow-down')
assert.equal(data().list[0].items[1].k,0)
tap('arrow-up')
accordion('Opening hymn')
enter('Search hymns by number or title','1')
tap('Conduct')
assert.ok(tree.root.findAllByType('Text').some(t=>t.children.join('').includes('Private synthetic wording')))
tap('Teleprompter');tap('Sections');tap('Edit');tap('Back')
act(()=>tree.unmount())
act(()=>{tree=test.create(React.createElement(App))})
tap('Programs')
assert.ok(tree.root.findAllByType('Text').some(t=>t.props.testID==='ward-program-attendance-count'&&t.children.join('')==='10'))
act(()=>tree.unmount())
console.log('Extended interactions passed')

})().catch(error=>{console.error(error);process.exitCode=1});
