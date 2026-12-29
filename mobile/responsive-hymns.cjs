const assert = require("node:assert/strict");
const babel = require("@babel/core"),
  React = require("react"),
  test = require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT = true;
let App, saved, copied;
const footerLinkTargets=[];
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
    Linking: {openURL: async value=>{footerLinkTargets.push(value);}},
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
mock["./art"] = compile("art.js");
compile("index.js");
let tree;
const act = test.act;
const nodeMock=element=>{
 const style=Object.assign({},...([element.props?.style].flat(Infinity).filter(v=>v&&typeof v==="object")));
 const root=element.type==="View"&&style.flex===1&&style.position==="relative";
 return {measureInWindow:cb=>root?cb(0,0,viewport.width,viewport.height):cb(12,100,viewport.width-24,48),isFocused:()=>true,
 getInnerViewNode:()=>null,scrollTo:()=>{}};
};
const makeTree=()=>test.create(React.createElement(App),{createNodeMock:nodeMock});
const flushOverlay=()=>act(async()=>{await new Promise(resolve=>setTimeout(resolve,85))});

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

// Test exact native entry and text structure at four viewport widths, plus
// accessible text scaling. These are component-level checks; real device
// screen capture is a separate gate.
const allText=()=>tree.root.findAllByType("Text").map(n=>n.children.filter(v=>typeof v==="string"||typeof v==="number").join(""));
const input=(label)=>tree.root.findAllByType("TextInput").find(n=>n.props.accessibilityLabel===label||n.props.placeholder===label);
const search=label=>tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityState?.expanded!==undefined&&String(n.props.accessibilityLabel).includes(label));
const tapNode=n=>{assert.ok(n,"missing targeted control");act(()=>n.props.onPress())};
const tapModal=label=>{const modal=tree.root.findAllByType("Modal").at(-1);assert.ok(modal,"missing open modal");tapNode(modal.findAllByType("Pressable").find(n=>n.props.accessibilityLabel===label))};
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

// All viewports use the full painted crop. The copy never overlays it and
// the illustration has no inset; only outer card corners clip bottom pixels.
function assertChurchFocus(width,fontScale){
 const get=id=>tree.root.findAllByType("View").find(n=>n.props.testID===id);
 const hero=get("ward-home-hero"),copy=get("ward-hero-copy"),art=get("ward-hero-artwork"),text=get("ward-hero-text"),action=get("ward-hero-action");
 assert(hero&&copy&&art&&text&&action,"Home welcome retains original Create Program CTA and full artwork");
 const stacked=true; // Home CTA remains directly under its introduction on tablet as well.
 assert.equal(hero.props.style.flexDirection,"column");
 assert.equal(hero.props.style.alignItems,"stretch");
 assert.equal(hero.props.style.overflow,"hidden");
 assert.ok(hero.props.style.borderRadius>=18);
 for(const k of ["padding","paddingHorizontal","paddingVertical","paddingBottom","gap"])assert.equal(hero.props.style[k],undefined,"no outer illustration inset "+k);
 assert.equal(copy.props.style.flexDirection,stacked?"column":"row");
 assert.equal(copy.props.style.minWidth,0);
 assert.equal(text.props.style.minWidth,0,"long locale wraps");
 assert.equal(art.props.style.width,"100%");
 assert.equal(art.props.style.aspectRatio,1372/778);
 assert.equal(art.props.style.borderRadius,undefined,"no secondary artwork corners");
 assert.equal(art.props.importantForAccessibility,"no-hide-descendants");
 assert.ok(!hero.findAllByType("View").some(n=>n.props.style?.position==="absolute"),"copy never overlays artwork");
 const image=art.findAllByType("Image").find(n=>n.props.testID==="ward-hero-original-artwork");
 assert(image,"ridge artwork missing");
 assert.equal(image.props.resizeMode,"contain");
 assert.equal(image.props.style.width,"100%");
 assert.equal(image.props.style.height,"100%");
 const title=text.findAllByType("Text").find(n=>n.props.accessibilityRole==="header");assert(title);
 const titleStyle=flatStyle(title.props.style);
 assert.equal(titleStyle.includeFontPadding,true,"preserve Lora descenders");
 assert.ok(titleStyle.lineHeight>=titleStyle.fontSize*1.38,"safe title line height at accessibility text sizes");
 const locale=saved?Number(JSON.parse(saved).ui)||0:0;
 const expectedCTA=["New program","Bagong programa","Bag-ong programa",require("./bikol-ui-draft.json")["New program"]][locale];
 const cta=action.findAllByType("Pressable").find(n=>n.props.accessibilityLabel===expectedCTA);
 assert.ok(cta,"Home CTA preserved with exact localized label: "+expectedCTA);
 assert.ok(flatStyle(cta.props.style({pressed:false})).minHeight>=48,"Home CTA retains touch target");
 assert.ok(!get("ward-compact-programs"),"Home must not contain My programs");
 assert.equal(tree.root.findAllByType("Pressable").filter(n=>n.props.accessibilityLabel==="View all templates").length,0);
}
// Explicitly cover the narrowest viewport with large accessibility text.
(async()=>{
viewport={width:320,height:740,fontScale:1.3};saved=undefined;
act(()=>{tree=makeTree()});
if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Skip for now"))tap("Skip for now");else if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Got it"))tap("Got it");
assertChurchFocus(320,1.3);assertCentered("New program");
for(const [from,language,ui] of [["Language — English","Tagalog",1],["Wika — Tagalog","Cebuano",2],["Pinulongan — Cebuano","Bikol (Bicolano)",3]]){
 tap(from);tapModal(language);assert.equal(JSON.parse(saved).ui,ui);assertChurchFocus(320,1.3);
 const heroAction=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-hero-action");const cta=heroAction.findAllByType("Pressable").find(n=>n.props.accessibilityLabel===["New program","Bagong programa","Bag-ong programa",require("./bikol-ui-draft.json")["New program"]][ui]);tapNode(cta);
 assert.ok(tree.root.findAllByType("View").some(n=>n.props.testID==="ward-home-template-anchor"),"Localized CTA returns to Home template anchor");
}
act(()=>tree.unmount());
console.log("PASS edge-to-edge artwork and localized Home CTA in all four UI languages at 320dp large text");
for(const [width,height] of [[844,390],[1024,600],[1366,900]]){viewport={width,height,fontScale:1};saved=undefined;act(()=>{tree=makeTree()});if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Skip for now"))tap("Skip for now");assertChurchFocus(width,1);tap("Programs");tap("New program");assert.ok(allText().includes("Quick start"));assert.ok(allText().includes("Fireside"));act(()=>tree.unmount());}
console.log("PASS large-screen Home full artwork and Programs New program navigates to all 11 Home templates");
for(const [width,fontScale] of [[320,1],[360,1],[390,1],[768,1],[360,1.3]]){
 viewport={width,height:844,fontScale};saved=undefined;
 act(()=>{tree=makeTree()});
 if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Skip for now"))tap("Skip for now");else if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Got it"))tap("Got it");
 assert.ok(!tree.root.findAllByType("Pressable").some(n=>/Download Android app/.test(n.props.accessibilityLabel||"")));
 assert.ok(!tree.root.findAllByType("Pressable").some(n=>/GitHub project repository/.test(n.props.accessibilityLabel||"")),"utility links now belong to Settings");
 tap("Settings");assert.ok(tree.root.findAllByType("Pressable").some(n=>/GitHub project repository/.test(n.props.accessibilityLabel||"")));
 const footer=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-native-footer-card");
 assert(footer,"compact footer card");
 assert.equal(footer.props.style.alignItems,"center");
 const privacy=footer.findAllByType("Text").find(n=>n.props.testID==="ward-footer-privacy");
 const credit=footer.findAllByType("Text").find(n=>n.props.testID==="ward-footer-credit");
 assert.equal(privacy.children.join(""),"Stored locally · Unofficial app");
 assert.equal(credit.children.join(""),"Vibecoded by Angelo Caringal");
 const icons=footer.findAllByType("View").find(n=>n.props.testID==="ward-footer-icons");
 assert.equal(icons.props.style.justifyContent,"center");
 const links=icons.findAllByType("Pressable");assert.equal(links.length,2);
 for(const link of links){
  assert.equal(link.props.accessibilityRole,"link");
  assert.ok(link.props.accessibilityLabel);
  const style=link.props.style({pressed:false});assert.equal(style.width,48);assert.equal(style.height,48);
  assert.equal(style.alignItems,"center");assert.equal(style.justifyContent,"center");
  assert.equal(link.findAllByType("Text").length,0,"icon-only actions");
 }
 footerLinkTargets.length=0;
 act(()=>{links[0].props.onPress();links[1].props.onPress();});
 assert.deepEqual(footerLinkTargets,["mailto:angelobcaringal@gmail.com","https://github.com/sir-eloyou/ward-program-planner"]);

 tap("Home");
 assertChurchFocus(width,fontScale);assertCentered("New program");
 for(const name of ["Sacrament Meeting","Fast & Testimony","Ward Activity","Devotional","Custom Program","Baptismal Service","Youth Activity","Relief Society","Elders Quorum","Primary","Fireside"])assert.ok(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel===name),name+" missing from Home");
 tap("Programs");
 assert.ok(!tree.root.findAllByType("View").some(n=>n.props.testID==="ward-attendance-summary"),"aggregate attendance panel must not render");
 assert.ok(!allText().some(t=>t.includes("Total attendances")||t.includes("programs recorded")),"aggregate replaced by card attendance strips");
 const card=tree.root.findAllByType("View").find(n=>n.props.testID==="ward-compact-program-list");assert.ok(card,"compact list card missing");
 const cardOpen=card.findAllByType("Pressable").find(n=>n.props.testID==="ward-program-open");assert.ok(cardOpen);
 assert.ok(cardOpen.props.accessibilityLabel.includes("Sacrament Meeting")&&cardOpen.props.accessibilityLabel.includes("Draft")&&cardOpen.props.accessibilityLabel.includes("09:00 AM"));
 assert.ok(cardOpen.props.accessibilityLabel.includes("Attendance"),cardOpen.props.accessibilityLabel);
 assert.ok(card.findAllByType("View").some(n=>n.props.testID==="ward-program-attendance-strip"));
 assert.equal(card.findAllByType("Text").find(n=>n.props.testID==="ward-program-attendance-count").children.join(""),"—");
 const menu=card.findAllByType("Pressable").find(n=>n.props.testID==="ward-program-menu");assert.ok(menu);assert.ok(flatStyle(menu.props.style({pressed:false})).minHeight>=44);
 tapNode(menu);
 for(const action of ["share","edit","conduct","duplicate","archive","delete"]){const option=tree.root.findAllByType("Pressable").find(n=>n.props.testID==="ward-program-action-"+action);assert.ok(option,"Missing "+action);assert.ok(flatStyle(option.props.style({pressed:false})).minHeight>=44);}
 tap("Close");
 tap("Calendar");
 assertCentered("Calendar");
 const pickNode=id=>tree.root.findAllByType("View").find(n=>n.props.testID===id);
 assert.ok(!pickNode("ward-program-list-actions"),"Members shortcut must not render in Programs");
 assert.ok(!tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Members"&&n.props.testID!=="ward-bottom-members"),"No inline Members shortcut");
 const viewSegment=pickNode("ward-program-view-segment");assert.ok(viewSegment);
 assert.deepEqual(viewSegment.findAllByType("Pressable").map(n=>n.props.accessibilityLabel),["List","Grid","Calendar"]);
 for(const button of viewSegment.findAllByType("Pressable"))assert.equal(button.findAllByType("Text").length,0);
 assert.equal(viewSegment.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Calendar").props.accessibilityState.selected,true);
 assert.ok(pickNode("ward-month-calendar")&&pickNode("ward-selected-date-agenda"),"full month calendar and selected-date agenda required");
 const monthDays=tree.root.findAllByType("Pressable").filter(n=>String(n.props.testID).startsWith("ward-month-day-"));
 const now=new Date();assert.equal(monthDays.length,new Date(now.getFullYear(),now.getMonth()+1,0).getDate(),"full real month");
 for(const id of ["ward-month-prev","ward-month-next","ward-month-today","ward-month-add-program"]){assert.ok(tree.root.findAllByType("Pressable").some(n=>n.props.testID===id),"Missing "+id)}
 tap("Members");
 assert.ok(allText().includes("Member directory"),"Member directory must open from actual hamburger destination");
 assert.ok(!pickNode("ward-program-view-segment"),"Dedicated Members page must not include the programs toolbar");
 assert.ok(input("Search or add a name"),"Directory input preserved");
 type("Search or add a name","Synthetic Member");tap("Save");assert.ok(JSON.parse(saved).members.includes("Synthetic Member"));
 tap("Home");
 assert.ok(!tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Members"&&n.props.testID!=="ward-bottom-members"),"No dashboard Members shortcut");
 tap("Sacrament Meeting");
 for(const label of ["Edit","Preview","Conduct"])assertCentered(label);
 const nameInputs=()=>tree.root.findAllByType("TextInput").filter(n=>n.props.testID==="ward-member-input");
 assert.ok(nameInputs().length>0,"program name picker missing");assert.ok(nameInputs().every(n=>n.props.disableFullscreenUI===true),"Name picker must prevent Android fullscreen IME extract editor");
 const anchorsBefore=tree.root.findAllByType("View").filter(n=>n.props.testID==="ward-member-anchor").length;
 act(()=>nameInputs()[0].props.onFocus());await flushOverlay();
 assert.ok(pickNode("ward-member-suggestions"),"anchored member popup must open");
 act(()=>nameInputs()[0].props.onChangeText("Syn"));await flushOverlay();
 tap("Synthetic Member");await flushOverlay();assert.equal(nameInputs()[0].props.value,"Synthetic Member");assert.ok(JSON.parse(saved).list[0].roles.includes("Synthetic Member"));assert.ok(!pickNode("ward-member-suggestions"));
 act(()=>nameInputs()[0].props.onFocus());await flushOverlay();assert.ok(tree.root.findAllByType("Pressable").some(n=>n.props.testID==="ward-member-selected"&&n.props.accessibilityState.selected));
 act(()=>nameInputs()[0].props.onChangeText("Manually typed name"));await flushOverlay();tap("Use as typed: Manually typed name");assert.equal(nameInputs()[0].props.value,"Manually typed name");assert.ok(!JSON.parse(saved).members.includes("Manually typed name"));
 act(()=>nameInputs()[0].props.onFocus());await flushOverlay();tap("Clear name");assert.equal(nameInputs()[0].props.value,"");assert.equal(tree.root.findAllByType("View").filter(n=>n.props.testID==="ward-member-anchor").length,anchorsBefore);assert.ok(!pickNode("ward-member-suggestions"));
 console.log("PASS member picker: selected checkmark, custom name, clear and fixed anchor",width,fontScale);
 const ws=pickNode("ward-workspace-toolbar"),tabs=pickNode("ward-workspace-tabs");assert(ws&&tabs);
 assert.equal(tabs.findAllByType("Pressable").length,2);assert.equal(tabs.findAllByType("View").filter(n=>n.props.testID==="ward-workspace-tab-slot").length,2);
 assert.equal(tabs.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Edit").props.accessibilityState.selected,true);
 assert.equal(ws.findAllByType("Pressable").some(n=>["Share","Print / PDF"].includes(n.props.accessibilityLabel)),false);
 type("Title","Synthetic draft preserved");assert.equal(JSON.parse(saved).list[0].title,"Synthetic draft preserved");
 tap("Preview");assert.ok(pickNode("ward-preview-format-tabs"));assertCentered("Share");assertCentered("Print / PDF");assertCentered("Conduct");
 const tools=pickNode("ward-preview-tools");assert(tools,"compact preview toolbar");
 const rows=tools.findAllByType("View").filter(n=>n.props.testID==="ward-preview-tool-row");
 const expectedCols=width>=680&&fontScale<=1.15?6:width<350||fontScale>1.2?2:3;
 assert.equal(rows.length,6/expectedCols);
 for(const row of rows)assert.equal(row.findAllByType("View").filter(n=>n.props.testID==="ward-preview-tool-slot").length,expectedCols);
 assert.equal(tools.findAllByType("Pressable").filter(n=>["Share","Print / PDF","Program design"].includes(n.props.accessibilityLabel)).length,3);
 assertCentered("Program design");
 tap("Paper size · A4");tap("Letter");assert(tools.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Paper size · Letter"));
 tap("Paper size · Letter");tap("A4");
 const half=()=>tree.root.findAllByType("Switch").find(n=>n.props.testID==="ward-preview-half");
 assert.equal(half().props.value,false);act(()=>half().props.onValueChange(true));assert.equal(half().props.value,true);act(()=>half().props.onValueChange(false));
 tap("Program design");for(const tab of ["Header","Border","Icon","Columns"])assert.ok(allText().includes(tab));tap("Border");assert.ok(allText().includes("Woven corners"));tap("Icon");assert.ok(allText().includes("Peace dove"));tap("Program design");

 assert.equal(pickNode("ward-workspace-tabs").findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Preview").props.accessibilityState.selected,true);
 tap("Script");assert.equal(pickNode("ward-preview-format-tabs").findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Script").props.accessibilityState.selected,true);
 tap("Edit");assert.equal(input("Title").props.value,"Synthetic draft preserved");assert.equal(JSON.parse(saved).list[0].title,"Synthetic draft preserved");
 assert.equal(tree.root.findAllByType("Pressable").some(n=>["Share","Print / PDF"].includes(n.props.accessibilityLabel)),false);
 tap("Preview");assert.equal(pickNode("ward-preview-format-tabs").findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Script").props.accessibilityState.selected,true,"preview selection must persist on tab return");
 tap("Edit");type("Title","");
 if(width>=720)assert.ok(tree.root.findAllByType("View").some(n=>n.props.testID==="ward-field-grid"),"explicit tablet grid rows unavailable");
 assert.ok(allText().some(t=>/^7 incomplete · 0 min$/.test(t)), "fragmented program count: "+allText().filter(t=>t.includes("incomplete")));
 tap("+ Add item"); const modalScroll=tree.root.findAllByType("ScrollView").find(n=>n.props.testID==="ward-dialog-scroll");assert.ok(modalScroll,"long native picker missing");assert.equal(modalScroll.props.style.flexShrink,1);assert.ok(modalScroll.props.style.maxHeight<=viewport.height-60,"unbounded modal scroll");
 tap("Custom item");assert.ok(JSON.parse(saved).list[0].items.some(i=>i.k===15),"last custom option not saved");
 const acc=search("Opening hymn");assert.ok(acc);tapNode(acc);
 const label="Search hymns by number or title";
 type(label,"a");await flushOverlay();
 assert.ok(resultButtons().length>0&&resultButtons().length<=20,"unbounded results "+resultButtons().length);
 assert.ok(allText().some(t=>/Matches: \d+ · Page 1\//.test(t)));
 tap("Next page");await flushOverlay();assert.ok(allText().some(t=>/Page 2\//.test(t)));
 tap("Previous page");await flushOverlay();assert.ok(allText().some(t=>/Page 1\//.test(t)));
 for(const v of ["am","ama","amaz","amazi","amazin","amazing","","zzzz999999","1"])
  {type(label,v);await flushOverlay();}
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
const p=require("./planner")({React,jsx:{},icon:()=>()=>null,crypto:require("node:crypto")});
const sampleAttendance=[{attendance:null},{attendance:0},{attendance:7},{attendance:undefined},{attendance:-1},{attendance:1000000}];
const attendanceOriginal=JSON.stringify(sampleAttendance);
assert.deepEqual(p.attendanceStats(sampleAttendance),{headcount:7,recorded:2,total:6,unrecorded:4,ratio:2/6});
assert.deepEqual(p.attendanceStats([]),{headcount:0,recorded:0,total:0,unrecorded:0,ratio:0});
assert.deepEqual(p.attendanceStats([{attendance:0}]),{headcount:0,recorded:1,total:1,unrecorded:0,ratio:1});
assert.equal(JSON.stringify(sampleAttendance),attendanceOriginal);
assert.equal(p.bikolText("Total attendances"),"Kabuuang bilang kan nagtambong");
assert.equal(p.bikolText("programs not recorded"),"programang mayo pang rekord");
console.log("PASS attendance blank/invalid vs actual zero/nonzero, empty filter, ratio, source immutability and Bikol labels");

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


// Explicit hymn edition is independent of the program's language. Catalogue
// numbers differ between editions, so verify number AND title with real data.
const editions=["English","Tagalog","Cebuano"];
const exact=p.hymns.find(e=>e[0][0]==="4"&&e[1]?.[0]==="11"&&e[2]);
assert.ok(exact);
let mixedCases=0;
for(const k of [2,5,10])for(let programLang=0;programLang<3;programLang++)for(let edition=0;edition<3;edition++){
 const item=p.item(k);
 item.num=exact.map(e=>e?.[0]||"");item.text=exact.map(e=>e?.[1]||"");item.hymnEdition=edition;
 const program=p.create(0);program.items=[item];
 const restored=JSON.parse(JSON.stringify(program));const copy=JSON.parse(JSON.stringify(restored.items[0]));
 const resolved=p.hymnOutput(copy,programLang);
 assert.equal(resolved.number,exact[edition][0]);assert.equal(resolved.title,exact[edition][1]);assert.equal(resolved.edition,editions[edition]);assert.equal(resolved.fallback,"");
 assert.ok(p.itemOutput(copy,programLang).includes("#"+exact[edition][0]+" · "+exact[edition][1]));
 const generated=p.script(restored,[copy],programLang,"QA",p.labels.map(x=>x.split("|")[programLang]))[0].text;
 assert.ok(generated.includes(exact[edition][0]+", “"+exact[edition][1]+"”"),generated);
 assert.ok(generated.includes(["hymn number ","himno bilang ","himno numero "][programLang]),generated);
 mixedCases++;
}
const legacyItem=p.item(2);legacyItem.num=exact.map(e=>e?.[0]||"");legacyItem.text=exact.map(e=>e?.[1]||"");
assert.equal(p.hymnOutput(legacyItem,0).title,exact[0][1]);
assert.equal(p.hymnOutput(legacyItem,1).number,exact[1][0]);
const missing=p.hymns.find(e=>!e[1]&&!e[2]);
legacyItem.num=missing.map(e=>e?.[0]||"");legacyItem.text=missing.map(e=>e?.[1]||"");legacyItem.hymnEdition=1;
assert.equal(p.hymnOutput(legacyItem,0).title,missing[0][1]);
assert.equal(p.hymnOutput(legacyItem,0).fallback,"English");
legacyItem.hymnEdition=99;assert.equal(p.hymnOutput(legacyItem,0).title,missing[0][1]);assert.equal(p.hymnOutput(legacyItem,0).explicit,false);
console.log("PASS",mixedCases,"mixed hymn-edition script/agenda outputs, legacy records, JSON preservation and unavailable-edition fallback");


 viewport={width:390,height:844,fontScale:1};saved=undefined;
 act(()=>{tree=makeTree()});
 if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Skip for now"))tap("Skip for now");else if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Got it"))tap("Got it");
 tap("Sacrament Meeting");tapNode(search("Opening hymn"));
 // Search using the Tagalog hymn catalogue tab while output remains English.
 tap("Hymn edition · Match program language");tapModal("Tagalog");type("Search hymns by number or title","katotohanan ng diyos");await flushOverlay();
 let chosen=resultButtons().find(n=>/Katotohanan ng Diyos/.test(n.props.accessibilityLabel));
 assert.ok(chosen,"Tagalog hymn result unavailable; rendered "+resultButtons().map(n=>n.props.accessibilityLabel).join(" | ")+" text "+allText().join(" ").slice(-1800));
 tapNode(chosen);
 let selected=JSON.parse(saved).list[0].items.find(i=>i.k===2);
 assert.equal(selected.hymnEdition,1);
 assert.equal(selected.num[1],"11");assert.equal(selected.text[1],"Katotohanan ng Diyos");
 tap("Preview");tap("Script");
 assert.ok(allText().join(" ").includes("hymn number 11, “Katotohanan ng Diyos”"),"English script changed selected hymn edition");
 for(const mode of ["Agenda","Handout"]){
  tap(mode);assert.ok(allText().join(" ").includes("#11 · Katotohanan ng Diyos"),mode+" changed selected hymn edition");
 }
 // Only the exact catalogue-selected number/title is a safe direct official link.
 let handoutSaved=JSON.stringify(JSON.parse(saved)),hymnLink=tree.root.findAllByType("Text").find(n=>n.props.accessibilityRole==="link"&&n.props.accessibilityLabel.includes("#11 · Katotohanan ng Diyos"));
 assert(hymnLink,"actual Handout hymn hyperlink absent");
 await act(async()=>hymnLink.props.onPress());assert.equal(footerLinkTargets.at(-1),"https://www.churchofjesuschrist.org/study/manual/hymns/truth-eternal?lang=tgl");
 const paper=()=>tree.root.findAllByType("View").find(n=>n.props.testID==="ward-handout-paper");
 act(()=>paper().props.onLayout({nativeEvent:{layout:{width:340,height:900}}}));
 const touch={nativeEvent:{touches:[{pageX:50,pageY:120}]}},endTouch={nativeEvent:{touches:[],changedTouches:[{pageX:50,pageY:120}]}};
 act(()=>{paper().props.onTouchStart(touch);paper().props.onTouchEnd(endTouch);paper().props.onTouchStart(touch);paper().props.onTouchEnd(endTouch);});
 const fsModal=()=>tree.root.findAllByType("Modal").find(n=>n.props.testID==="ward-handout-fullscreen");
 assert(fsModal(),"double-tap must open full-screen handout");
 const canvas=()=>tree.root.findAllByType("View").find(n=>n.props.testID==="ward-handout-canvas");
 act(()=>canvas().props.onLayout({nativeEvent:{layout:{width:360,height:500}}}));
 const fitPaper=()=>tree.root.findAllByType("View").find(n=>n.props.testID==="ward-handout-fit-paper");
 assert.equal(fitPaper().props.style.transform[0].scale,500/900);assert.equal(fitPaper().props.style.width,340);assert.equal(fitPaper().props.style.height,900);
 tap("Zoom in");assert(fitPaper().props.style.transform[0].scale>500/900);tap("Fit");assert.equal(fitPaper().props.style.transform[0].scale,500/900);
 act(()=>fsModal().props.onRequestClose());assert(!fsModal());assert(paper());
 tap("Fullscreen handout");assert(fsModal());tap("Close");assert(!fsModal());assert.equal(JSON.stringify(JSON.parse(saved)),handoutSaved,"fullscreen, zoom and hymn link mutated stored program");
 tap("Share");copied=undefined;
 await act(async()=>{tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Copy text").props.onPress();});
 assert.ok(copied.includes("#11 · Katotohanan ng Diyos"),"handout share changed selected hymn edition");
 tap("Conductor’s script");
 await act(async()=>{tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Copy text").props.onPress();});
 assert.ok(copied.includes("hymn number 11, “Katotohanan ng Diyos”"),"script share changed selected hymn edition");
 tap("Close");act(()=>tree.unmount());
 console.log("PASS exact native Tagalog catalogue selection preserves English program's selected hymn in preview, script, agenda, handout and copied share text");

 // Regression: Bikol globe no longer leaves untouched program output in English.
 const legacyBikol={ui:3,read:0,print:0};
 const before=JSON.stringify(legacyBikol);
 assert.equal(p.resolveOutputLanguage(legacyBikol,{},'read'),3);
 assert.equal(p.resolveOutputLanguage(legacyBikol,{},'print'),3);
 assert.equal(p.resolveOutputLanguage({...legacyBikol,read:1},null,'read'),1);
 assert.equal(p.resolveOutputLanguage({...legacyBikol,outputLanguagePreferences:{read:true}},null,'read'),0);
 assert.equal(p.resolveOutputLanguage({...legacyBikol,outputLanguagePreferences:{read:true}},null,'print'),3);
 assert.equal(p.resolveOutputLanguage(legacyBikol,{programLanguage:0},'read'),0);
 assert.equal(p.resolveOutputLanguage({ui:0,read:0,print:0},{programLanguage:3},'print'),3);
 assert.equal(JSON.stringify(legacyBikol),before);
 for(let k=0;k<11;k++){
   const program=p.create(k);program.roles=['QA Presider','QA Conductor','QA Music','QA Piano','QA Guest'];
   program.title='QA Meeting';program.ward='QA Ward';
   const items=Array.from({length:17},(_,i)=>p.item(i));
   for(const item of items){if([2,5,10].includes(item.k))p.selectBikol(item,p.bikolManifest.entries[0]);if([3,7,11].includes(item.k))item.name='QA Person';if([1,4,8,9,13,15].includes(item.k))item.text[0]='QA original user text';}
   const before=JSON.stringify([program,items]);
   const rows=p.bikolScript(program,items,p.labels.map(v=>p.bikolText(v.split('|')[0])),true);
   assert.equal(rows.length,17);assert(rows.find(x=>x.k===0).text.includes('QA Presider'));assert(rows.find(x=>x.k===0).text.includes('QA Music'));
   assert(rows.find(x=>x.k===1).text.includes('QA original user text'));assert(rows.find(x=>x.k===1).cue.includes('dating wika'));
   assert.equal(rows.find(x=>x.k===6).label,'Sakramento');assert.equal(rows.find(x=>x.k===6).text,'');
   assert(!rows.some(x=>/\(English\)/.test(x.label)),JSON.stringify(rows.map(x=>x.label)));
   assert.equal(JSON.stringify([program,items]),before,'generated translation mutated saved record');
 }
 assert.equal(p.bikolDate("2027-01-03"),"Domingo, 3 Enero 2027");
 assert.equal(p.bikolDate("2027-01-03","month"),"Ene");assert.equal(p.bikolDate("2027-01-03","weekday"),"Domingo");
 assert.equal(p.bikolDate(""),"—");
 console.log("PASS legacy implicit Bikol defaults, explicit output/program precedence, all 11 program types × 17 labels, dates, custom text/hymn identity preserved");
 assert.equal(p.bikolManifest.entries.length,45);
 assert.equal(new Set(p.bikolManifest.entries.map(x=>x.id)).size,45);
 assert.equal(new Set(p.bikolManifest.entries.map(x=>x.number)).size,45);
 const b16=p.bikolSearch("#16").find(x=>x.number===16);
 assert.equal(b16.title,"An Paratubos Nagadan");
 let sidecarCases=0;
 for(const k of [2,5,10])for(const entry of p.bikolManifest.entries){
  const item=p.item(k);item.num=["16","19","20"];item.text=["Original English","Original Tagalog","Original Cebuano"];item.script=["Original custom","",""];
  const retained=JSON.stringify([item.num,item.text,item.script]);
  p.selectBikol(item,entry);
  assert.equal(JSON.stringify([item.num,item.text,item.script]),retained);
  for(let language=0;language<4;language++){
   const restored=JSON.parse(JSON.stringify(item));
   const resolved=p.hymnOutput(restored,language);
   assert.equal(resolved.number,String(entry.number));assert.equal(resolved.title,entry.title);
   assert.equal(resolved.editionIndex,3);assert.equal(resolved.source,entry.source);
   assert.ok(p.itemOutput(restored,language).includes("#"+entry.number+" · "+entry.title));
   sidecarCases++;
  }
  item.hymnEdition=0;
  assert.equal(p.hymnOutput(item,3).title,"Original English");
  assert.equal(p.bikolScript({k:0,roles:[]},[item],p.labels.map(v=>p.bikolText(v.split("|")[0])))[0].text,"Original custom");
 }
 assert.equal(sidecarCases,540);
 saved=undefined;act(()=>{tree=makeTree()});
 if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Skip for now"))tap("Skip for now");else if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Got it"))tap("Got it");
 tap("Sacrament Meeting");
 tap("Program language · Use app defaults");tapModal("Bikol (Bicolano)");
 assert.equal(JSON.parse(saved).list[0].programLanguage,3);
 assert.ok(allText().join(" ").includes("Bikol program wording — draft, native-speaker review needed"));
 tapNode(search("Sacrament hymn"));
 tap("Hymn edition · Match program language");tapModal("Bikol (Bicolano)");
 type("Search Bikol hymns by number or title","#16");await flushOverlay();
 const official=tree.root.findAllByType("Pressable").find(n=>/^#16 An Paratubos Nagadan/.test(n.props.accessibilityLabel||""));
 assert.ok(official,"official Bikol result missing");
 await act(async()=>{official.props.onPress()});
 let record=JSON.parse(saved).list[0];let hymn=record.items.find(v=>v.k===5);
 assert.equal(hymn.hymnIdentity.entryId,"bik-hcs-16");assert.equal(hymn.hymnEdition,3);
 assert.deepEqual(hymn.num,["","",""],"did not invent English numbering");
 tap("Preview");tap("Script");
 assert.ok(allText().join(" ").includes("An Paratubos Nagadan, numero 16"));
 assert.ok(allText().join(" ").includes("Bikol wording draft"));
 tap("Agenda");assert.ok(allText().join(" ").includes("Himno para sa Sakramento"));
 tap("Handout");assert.ok(allText().join(" ").includes("#16 · An Paratubos Nagadan"));
 tap("Share");
 const copylink=tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Copy link");
 assert.equal(copylink.props.disabled,false,"Bikol output must use existing verified compatible encrypted reader");
 copied=undefined;await act(async()=>{tree.root.findAllByType("Pressable").find(n=>n.props.accessibilityLabel==="Copy text").props.onPress()});
 assert.ok(copied.includes("An Paratubos Nagadan")&&copied.includes("Bikol wording draft"));
 tap("Close");tap("Edit");tap("Program language · Bikol (Bicolano)");tapModal("English");
 tap("Preview");tap("Script");assert.ok(allText().join(" ").includes("hymn number 16, “An Paratubos Nagadan”"));
 tap("Back");
 // Four global languages are opt-in; switching UI must preserve all program data.
 tap("Home");tap("Language — English");tapModal("Bikol (Bicolano)");
 assert.equal(JSON.parse(saved).ui,3);act(()=>tree.root.findAllByType("Pressable").find(n=>n.props.testID==="ward-bottom-list").props.onPress());assert.ok(allText().includes("Mga programa ko"));
 tap("Wika — Bikol (Bicolano)");tapModal("English");assert.equal(JSON.parse(saved).ui,0);
 assert.equal(JSON.parse(saved).list[0].items.find(v=>v.k===5).hymnIdentity.entryId,"bik-hcs-16");
 act(()=>tree.unmount());
 // New locale visual: longer Half-page word uses intentional two lines, no hidden text.
 saved=undefined;act(()=>{tree=makeTree()});
 if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Skip for now"))tap("Skip for now");else if(tree.root.findAllByType("Pressable").some(n=>n.props.accessibilityLabel==="Got it"))tap("Got it");
 tap("Language — English");tapModal("Bikol (Bicolano)");tap("Pagtipon para sa Sakramento");tap("Hilingon");
 assert.equal(tree.root.findAllByType("Text").find(n=>n.props.testID==="ward-preview-half-label").children.join(""),"½\npahina");
 assert(tree.root.findAllByType("Switch").some(n=>n.props.accessibilityLabel==="Kabangang pahina"));
 act(()=>tree.unmount());
 console.log("PASS 540 exact official Bikol sidecar cases, 4 output language indices, legacy/custom preservation, actual native selector and #16, script/agenda/handout/copy, compatible Bikol link control");
})().catch(e=>{console.error(e);process.exitCode=1;});
