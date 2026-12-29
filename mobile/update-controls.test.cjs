const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let App, saved, copied;
let viewport={width:390,height:844,fontScale:1};
let tourSeen=0;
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
        if(/Use this Bikol hymn|Replace hymn details/.test(String(args[0]))){args[2].find(x=>x.text==="OK").onPress();return;}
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
const u=require("./update-check.cjs"),{createHash}=require("node:crypto");
const sha=v=>createHash("sha256").update(v).digest("hex");
const release={schemaVersion:1,repository:u.REPO,package:u.PACKAGE,signerSha256:u.SIGNER,versionName:"0.3.0",versionCode:u.CURRENT.versionCode+1,tag:"v0.3.0-rn-preview.1",releaseUrl:u.releaseUrl("v0.3.0-rn-preview.1"),notes:{en:["Synthetic future update."]},apk:{fileName:u.APK_NAME,size:66933393,sha256:"a".repeat(64),url:u.urlFor("v0.3.0-rn-preview.1",u.APK_NAME)}};
const raw=JSON.stringify(release),manifestUrl=u.urlFor(release.tag,u.MANIFEST_NAME);
const metadata=[{tag_name:release.tag,html_url:release.releaseUrl,draft:false,prerelease:true,assets:[{name:u.APK_NAME,state:"uploaded",browser_download_url:release.apk.url,size:release.apk.size,digest:"sha256:"+release.apk.sha256},{name:u.MANIFEST_NAME,state:"uploaded",browser_download_url:manifestUrl,size:raw.length,digest:"sha256:"+sha(raw)}]}];
let metadataCalls=0;global.fetch=async(url,opts)=>{metadataCalls++;return fetchFixture(url,opts)};
const fetchFixture=async(url,opts)=>{assert.equal(opts.method,"GET");assert([u.API,manifestUrl].includes(url));return {ok:true,status:200,headers:{get:()=>null},text:async()=>url===u.API?JSON.stringify(metadata):raw};};
mock["expo-application"]={applicationId:u.PACKAGE,nativeApplicationVersion:u.CURRENT.versionName,nativeBuildVersion:String(u.CURRENT.versionCode)};
mock["expo-crypto"].CryptoDigestAlgorithm={SHA256:"SHA-256"};
mock["expo-crypto"].digestStringAsync=async(_,s)=>sha(s);
let transferMode="pending",resolveDL,rejectDL,progressListener,appStateListener,installCount=0,downloadCount=0,openedUrl="",permissionCount=0;
const installer={
 download:offer=>{downloadCount++;assert.equal(offer.apk.url,release.apk.url);assert.equal(offer.signerSha256,u.SIGNER);
   if(transferMode==="network")return Promise.reject({code:"E_NETWORK"});
   if(transferMode==="integrity")return Promise.reject({code:"E_INTEGRITY",message:"Unexpected download encoding"});
   if(transferMode==="storage")return Promise.reject({code:"E_STORAGE",message:"raw private path"});
   return new Promise((resolve,reject)=>{resolveDL=resolve;rejectDL=reject;});},
 cancel:async()=>{rejectDL?.({code:"E_CANCELLED"});},
 discard:async()=>{},
 requestInstall:async()=>{installCount++;return installCount===1?"permission-required":"installer-opened";},
 openInstallPermission:async()=>{permissionCount++;},
};
Object.assign(mock["react-native"],{NativeModules:{WardUpdateInstaller:installer},NativeEventEmitter:class{addListener(_,fn){progressListener=fn;return {remove(){}};}},AppState:{currentState:"active",addEventListener(_,fn){appStateListener=fn;return {remove(){}};}},Linking:{openURL:async url=>{openedUrl=url;}}});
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


const settle=async()=>{await act(async()=>{await new Promise(r=>setTimeout(r,0));});};
const texts=()=>tree.root.findAllByType("Text").map(n=>n.children.filter(v=>typeof v==="string"||typeof v==="number").join(""));
const button=(label)=>tree.root.findAllByType("Pressable").find(x=>x.props.accessibilityLabel===label);
const modal=id=>tree.root.findAllByType("Modal").some(x=>x.props.testID===id);
(async()=>{
 act(()=>{tree=test.create(React.createElement(App))});
 if(button("Skip for now"))tap("Skip for now");else if(button("Got it"))tap("Got it");
 assert(modal("ward-whats-new-dialog"),"installed What's New dialog missing");
 tap("Close");assert(!modal("ward-whats-new-dialog"));
 tap("Settings");
 assert(texts().some(t=>t==="App version "+u.CURRENT.versionName),"native version missing");
 assert(texts().some(t=>t==="Build "+u.CURRENT.versionCode),"native build missing");
 tap("What's new");assert(modal("ward-whats-new-dialog"));tap("Close");
 tap("Check for updates");await settle();assert(button("Update now"),"validated update missing");
 assert(texts().some(t=>t.includes("0.3.0")&&t.includes("66.9 MB")));assert(texts().includes("Update Center"));
 tap("Release notes");assert(texts().includes("Synthetic future update."));tap("Release notes");assert(!texts().includes("Synthetic future update."));
 // Cancel the native download; no installer confirmation or external navigation.
 tap("Update now");assert(texts().includes("Waiting for download progress…"));assert(!texts().some(t=>t.includes("% ·")));
 await act(async()=>{progressListener({stage:"downloading",receivedBytes:30000000,totalBytes:release.apk.size});});
 assert(button("Cancel download"));assert(texts().some(t=>t.includes("% ·")));
 tap("Cancel download");await settle();assert(texts().includes("Download cancelled."));assert.equal(installCount,0);assert.equal(openedUrl,"");
 // Network fallback is only the validated direct official APK; no other URL.
 transferMode="network";tap("Retry download");await settle();assert(button("Open official download"));assert(texts().some(t=>t.includes("N1")));
 tap("Open official download");await settle();assert.equal(openedUrl,release.apk.url);
 // Successful download invokes native installer once, OS settings only upon explicit tap.
 transferMode="pending";tap("Retry download");await act(async()=>{progressListener({stage:"verifying",receivedBytes:release.apk.size,totalBytes:release.apk.size});});
 assert(texts().includes("Verifying downloaded APK…"));assert(!texts().some(t=>t.includes("% ·")));await act(async()=>{resolveDL("ready");});await settle();
 assert(button("Install update"));assert(texts().includes("Verified update ready to install."));assert.equal(installCount,0);tap("Install update");await settle();
 assert(button("Allow installation"));assert.equal(installCount,1);assert.equal(permissionCount,0);
 tap("Allow installation");await settle();assert.equal(permissionCount,1);
 await act(async()=>{appStateListener("active");});await settle();assert.equal(installCount,2);assert(texts().some(t=>t.includes("Android installer opened")));
 tap("Later");await settle();
 // Integrity errors never expose browser fallback.
 transferMode="storage";tap("Update now");await settle();assert(texts().some(t=>t.includes("S1")));assert(!texts().some(t=>t.includes("raw private path")));assert(!button("Open official download"));
 transferMode="integrity";tap("Retry download");await settle();assert(texts().includes("The APK could not be verified. Do not install it."));assert(!button("Open official download"));
 assert(texts().some(t=>t.includes("(I5)")));assert(button("Check again"));const callsBefore=metadataCalls;tap("Check again");await settle();assert.equal(metadataCalls,callsBefore+2,"retry must perform fresh metadata validation");assert(button("Update now"));assert.equal(downloadCount,5);assert(!button("Open official download"));
 act(()=>tree.unmount());
 console.log("PASS native Settings runtime version, installed What's New reopen, validated update notes, progress/cancel, network official fallback, user-only permission, installer request and integrity failure blocks fallback");
})().catch(e=>{console.error(e);process.exitCode=1});
