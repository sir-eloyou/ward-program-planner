/* Deterministic component-state and exact integration contract; no device I/O. */
const assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path");
const {createScriptFullscreenReader,textScale,MIN_TEXT,MAX_TEXT}=require("../script-fullscreen.cjs");
assert.equal(textScale(1,-.15),.85);assert.equal(textScale(1,.15),1.15);assert.equal(textScale(1.6,.15),MAX_TEXT);assert.equal(textScale(.85,-.15),MIN_TEXT);assert.equal(textScale(NaN),1);
function harness(width,scale,appearance){
 const slots=[];let cursor=0;
 const React={createElement:(type,props,...children)=>({type,props:props||{},children:children.flat(Infinity).filter(x=>x!==null&&x!==undefined&&x!==false)}),
  useState:init=>{const i=cursor++;if(!(i in slots))slots[i]=typeof init==="function"?init():init;return[slots[i],v=>{slots[i]=typeof v==="function"?v(slots[i]):v}]},
  useRef:init=>{const i=cursor++;if(!(i in slots))slots[i]={current:init};return slots[i]},useContext:()=>({resolved:appearance})};
 const Reader=createScriptFullscreenReader(React,{View:"View",Text:"Text",Pressable:"Pressable",ScrollView:"ScrollView",Modal:"Modal",SafeAreaView:"SafeAreaView",ThemeContext:{},Action:"Action",useWindowDimensions:()=>({width,height:800,fontScale:scale})});
 const rows=Object.freeze([Object.freeze({id:"first",label:"Welcome",cue:"Read first",text:"Exact private line\nSecond line",notes:"Existing notes"}),Object.freeze({id:"second",label:"Closing prayer",text:"Last line",notes:""})]);
 const preview={type:"OriginalPaper",props:{},children:["Existing preview"]},props={children:preview,t:s=>s.split("|")[0],title:"Synthetic program",details:"January 3 · 09:00",unit:"Example ward",attendance:"Attendance: 17",notice:"Bikol wording draft",language:"Bikol",rows};
 const render=()=>{cursor=0;return Reader(props)};
 const flatten=n=>[n,...(n?.children||[]).flatMap(x=>typeof x==="object"?flatten(x):[x])];
 const get=(n,id)=>flatten(n).find(x=>x?.props?.testID===id);
 const txt=n=>flatten(n).filter(x=>typeof x==="string").join("\n");
 let tree=render();assert.ok(!get(tree,"ward-script-fullscreen"));assert.ok(flatten(tree).includes(preview));
 flatten(tree).find(x=>x?.type==="Action").props.onPress();tree=render();
 let modal=get(tree,"ward-script-fullscreen");assert.ok(modal.props.onRequestClose);assert.ok(flatten(tree).includes(preview));
 assert.match(txt(modal),/Synthetic program/);assert.match(txt(modal),/Attendance: 17/);assert.match(txt(modal),/Bikol wording draft/);assert.match(txt(modal),/Read first\nExact private line\nSecond line\nExisting notes/);
 assert.match(txt(modal),/Last line/);assert.equal(flatten(modal).filter(n=>n?.props?.testID==="ward-script-reading-row").length,2);
 const scroller=get(modal,"ward-script-scroll");assert.equal(scroller.props.showsVerticalScrollIndicator,true);assert.equal(scroller.props.scrollEnabled,true);assert.equal(scroller.props.nestedScrollEnabled,true);assert.equal(scroller.props.removeClippedSubviews,false);assert.equal(scroller.props.style.flexGrow,0);assert.equal(scroller.props.style.flexShrink,0);assert.ok(scroller.props.style.height>0&&scroller.props.style.height<800);assert.equal(scroller.props.style.minHeight,0);assert.equal(scroller.props.contentContainerStyle.flexGrow,1);assert.equal(scroller.children[0].props.style.flexShrink,0);
 const safe=flatten(modal).find(x=>x?.type==="SafeAreaView");
 assert.equal(safe.props.accessibilityViewIsModal,true);assert.equal(safe.props.style.height,800);assert.equal(safe.props.style.maxHeight,800);const inner=safe.children[0];inner.props.onLayout({nativeEvent:{layout:{height:760}}});inner.children[0].props.onLayout({nativeEvent:{layout:{height:65}}});inner.children[2].props.onLayout({nativeEvent:{layout:{height:42}}});modal=get(render(),"ward-script-fullscreen");assert.equal(get(modal,"ward-script-scroll").props.style.height,653);assert.equal(safe.props.style.backgroundColor,appearance==="dark"?"#142536":"#f5f8fa");
 assert.equal(get(modal,"ward-script-text-size").children[0],"100%");
 let larger=get(modal,"ward-script-text-larger"),smaller=get(modal,"ward-script-text-smaller");
 larger.props.onPress();tree=render();modal=get(tree,"ward-script-fullscreen");assert.equal(get(modal,"ward-script-text-size").children[0],"115%");
 for(let i=0;i<9;i++){get(modal,"ward-script-text-larger").props.onPress();modal=get(render(),"ward-script-fullscreen")}
 assert.equal(get(modal,"ward-script-text-size").children[0],"160%");assert.equal(get(modal,"ward-script-text-larger").props.disabled,true);
 for(let i=0;i<20;i++){get(modal,"ward-script-text-smaller").props.onPress();modal=get(render(),"ward-script-fullscreen")}
 assert.equal(get(modal,"ward-script-text-size").children[0],"85%");assert.equal(get(modal,"ward-script-text-smaller").props.disabled,true);
 // Android system Back is modal onRequestClose; underlying preview identity stays mounted.
 modal.props.onRequestClose();tree=render();assert.ok(!get(tree,"ward-script-fullscreen"));assert.ok(flatten(tree).includes(preview));
 flatten(tree).find(x=>x?.type==="Action").props.onPress();tree=render();modal=get(tree,"ward-script-fullscreen");assert.equal(get(modal,"ward-script-text-size").children[0],"100%");
 get(modal,"ward-script-back").props.onPress();tree=render();assert.ok(!get(tree,"ward-script-fullscreen"));
 flatten(tree).find(x=>x?.type==="Action").props.onPress();modal=get(render(),"ward-script-fullscreen");get(modal,"ward-script-close").props.onPress();tree=render();assert.ok(!get(tree,"ward-script-fullscreen"));assert.ok(flatten(tree).includes(preview));
 assert.equal(rows[0].text,"Exact private line\nSecond line");assert.equal(rows[1].label,"Closing prayer");
 console.log("PASS native Script reader state, exact rows, theme, size, scroll, back/close",width,scale,appearance);
}
for(const width of [320,390,768,1024])for(const a of ["light","dark"])harness(width,width===320?1.5:1,a);
const planner=fs.readFileSync(path.join(__dirname,"../planner.js"),"utf8"),index=fs.readFileSync(path.join(__dirname,"../index.js"),"utf8");
const preview=planner.slice(planner.indexOf('className: `preview`'),planner.indexOf('L &&',planner.indexOf('className: `preview`')));
assert.match(preview,/se===0&&runtime.ScriptFullscreenReader/);assert.match(preview,/language:r\[be\],uiLanguage:t\.ui,rows:bt,children:on\(\)/);assert.match(preview,/R&&runtime.HandoutPreview/);
assert.equal((planner.match(/runtime.ScriptFullscreenReader/g)||[]).length,2);
assert.match(index,/createScriptFullscreenReader\(React/);assert.match(index,/ScriptFullscreenReader,/);
console.log("PASS integration is limited to existing Script Preview and the exact script rows.");
