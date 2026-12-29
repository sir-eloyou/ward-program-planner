"use strict";
// Shared native theme semantics. Existing Light styles remain exactly as authored.
const PALETTE=Object.freeze({bg:"#142336",surface:"#1f3145",text:"#eff4fb",muted:"#bac9d9",line:"#41576f",controlLine:"#718ba4",soft:"#293e55",date:"#2b415a",primary:"#3274a6",active:"#39536d",field:"#192b40",nav:"#10263c",gold:"#e7c575",dateText:"#f7d998",hero:"#21354c",attendance:"#183451",progress:"#79a8d2",link:"#9bc9ef",success:"#a8e1c5",warning:"#f7d998",danger:"#ffacb0",successBg:"#254938",warningBg:"#4c3924",dangerBg:"#542b36"});
const P=PALETTE;
const normalizeAppearance=value=>["light","dark","system"].includes(value)?value:"system";
const resolveAppearance=(value,scheme)=>normalizeAppearance(value)==="dark"||(normalizeAppearance(value)==="system"&&scheme==="dark")?"dark":"light";
const table=(pairs)=>Object.fromEntries(pairs.flatMap(([keys,value])=>keys.split(" ").map(k=>[k,value])));
const background=table([
 ["white #fff #ffffff",P.surface],["#f7f9fa #f4f6f7 #f7fafb",P.bg],
 ["#fff6e7",P.hero],["#153650 #173651 #173f60",P.nav],
 ["#195176 #256185",P.primary],["#e3edf3",P.date],
 ["#e7f1fb #edf3f7 #e9f1f5 #e9eef2 #dceaf1 #e2edf4 #d8e2e8 #dbe4ea #cedce5 #f5faff #e4edf2 #f5f8fa #e0e8ed #e7edf2 #f4f7fa",P.soft],
 ["#31516a",P.active],["#83aabf #82a8bf",P.progress],
 ["#fff1d4 #fff0d4 #f9efdb",P.warningBg],["#dcefe6 #e3f2ec #dff0e7",P.successBg],
 ["#efebfb","#453b61"],["#fcece5",P.dangerBg],["#fbf6ed #fffdf7",P.surface],
 ["#c5d2da #afc2ce",P.line],["#2a4154",P.date],
]);
const foreground=table([
 ["#153650 #173651 #173f60 #102c45 #192c3d #22394c #244a61",P.text],
 ["#526d7d #526b7d #526b7c #546d81 #496073 #8498a8 #36526b #796330 #afc2ce",P.muted],
 ["#195176 #256185 #275f92",P.link],
 ["#896523 #a07123 #795010 #805018 #9b6c2e #b48a42 #bb924d #be9e62",P.warning],
 ["#215b48 #22654b #307c67",P.success],
 ["#9c2c2c #934a28 #aa593e #b34d4d",P.danger],
 ["#7253a0","#d7c6ff"],["#e9c588",P.gold],
]);
const borders=table([
 ["white #fff #ffffff #c5d2da #dbe4ea #d8e2e8 #cedce5 #afc2ce #dceaf1 #e2edf4 #e0e8ed #e4edf2 #d9d4c6 #3e5a70",P.line],
 ["#195176 #256185",P.link],["#153650 #173651",P.line],
 ["#e9c588 #bb924d #be9e62 #b48a42",P.gold],["#b34d4d",P.danger],
]);
function color(value,role="foreground"){if(typeof value!=="string")return value;return (role==="background"?background:role==="border"?borders:foreground)[value.toLowerCase()]??value;}
function mapStyle(style,dark,kind){
 if(!dark||!style)return style;
 if(typeof style==="function")return state=>mapStyle(style(state),dark,kind);
 if(Array.isArray(style))return style.map(item=>mapStyle(item,dark,kind));
 if(typeof style!=="object")return style;
 let result=style;
 for(const [key,value] of Object.entries(style)){
  let role=key==="backgroundColor"?"background":key.startsWith("border")&&key.endsWith("Color")?"border":key==="color"||key==="textDecorationColor"?"foreground":null;
  if(!role)continue;
  let next=color(value,role);
  if((kind==="input"||kind==="pressable")&&role==="border"&&next===P.line)next=P.controlLine;
  if(kind==="input"&&key==="backgroundColor"&&["white","#fff","#ffffff"].includes(String(value).toLowerCase()))next=P.field;
  if(next!==value){if(result===style)result={...style};result[key]=next;}
 }
 return result;
}
function contrast(a,b){const lum=hex=>{let v=hex.slice(1).match(/.{2}/g).map(x=>parseInt(x,16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2]};const aa=lum(a),bb=lum(b);return (Math.max(aa,bb)+.05)/(Math.min(aa,bb)+.05);}
function createAppearance(React,Native){
 const ThemeContext=React.createContext({preference:"system",resolved:"light",paint:false,setPreference:()=>{}});
 const h=React.createElement;
 function wrap(Component,kind){
  return React.forwardRef(function ThemeNative(props,ref){
   const theme=React.useContext(ThemeContext),{paint}=theme;
   if(!paint){
    // Android may inherit a system-dark default text colour even when the
    // in-app theme is explicitly Light. Supply a readable default; authored
    // field colours remain authoritative.
    if(kind==="input")return h(Component,{...props,ref,style:Array.isArray(props.style)?[{color:"#173651"},...props.style]:{color:"#173651",...(props.style||{})},placeholderTextColor:props.placeholderTextColor||"#526b7d",cursorColor:props.cursorColor||"#195176",selectionColor:props.selectionColor||"#dceaf1"});
    return h(Component,{...props,ref});
   }
   const next={...props,ref,style:mapStyle(props.style,true,kind)};
   if(kind==="text")next.style=[{color:theme.dateAccent?P.dateText:P.text},next.style,theme.dateAccent&&{color:P.dateText}];
   if(kind==="view"&&props.testID==="ward-attendance-total-tile")next.style=[next.style,{backgroundColor:P.attendance}];
   if(kind==="view"&&theme.progressAccent)next.style=[next.style,{backgroundColor:P.progress}];
   if(kind==="input"){
    next.placeholderTextColor=color(props.placeholderTextColor||P.muted);
    next.selectionColor=color(props.selectionColor||P.link);
    next.cursorColor=color(props.cursorColor||P.link);
    // Fields with no explicit text style still need a legible foreground.
    next.style=[{color:P.text},next.style];
   }else if(kind==="switch"){
    next.trackColor={false:P.line,true:P.progress,...Object.fromEntries(Object.entries(props.trackColor||{}).map(([k,v])=>[k,color(v,"background")]))};
    next.thumbColor=color(props.thumbColor||P.text);
   }else if(kind==="activity")next.color=color(props.color||P.link);
   const node=h(Component,next);
   if(kind==="view"&&(props.testID==="ward-compact-date-badge"||props.testID==="ward-attendance-progress"))return h(ThemeContext.Provider,{value:{...theme,dateAccent:props.testID==="ward-compact-date-badge",progressAccent:props.testID==="ward-attendance-progress"}},node);
   return node;
  });
 }
 const View=wrap(Native.View,"view"),Text=wrap(Native.Text,"text"),Pressable=wrap(Native.Pressable,"pressable"),
  TextInput=wrap(Native.TextInput,"input"),ScrollView=wrap(Native.ScrollView,"scroll"),SafeAreaView=wrap(Native.SafeAreaView,"view"),
  Switch=wrap(Native.Switch,"switch"),ActivityIndicator=wrap(Native.ActivityIndicator,"activity");
 const PaintScope=({children,paint})=>{const context=React.useContext(ThemeContext);return h(ThemeContext.Provider,{value:{...context,paint:paint&&context.paint}},children)};
 const words=[
 {title:"Appearance",light:"Light",dark:"Dark",system:"System",help:"Choose a theme or follow your device setting."},
 {title:"Hitsura",light:"Maliwanag",dark:"Madilim",system:"Sistema",help:"Pumili ng tema o sundin ang setting ng device."},
 {title:"Panagway",light:"Hayag",dark:"Ngitngit",system:"Sistema",help:"Pilia ang tema o sundon ang setting sa device."},
 {title:"Itsura",light:"Maliwanag",dark:"Madiklom",system:"Sistema",help:"Magpili nin tema o sunudon an setting kan device."}
 ];
 function AppearancePanel({locale=0,value,onChange}){
  const context=React.useContext(ThemeContext),copy=words[locale]||words[0],current=normalizeAppearance(value??context.preference),dark=context.resolved==="dark";
  return h(View,{testID:"ward-appearance-panel",style:{width:"100%",gap:8,backgroundColor:"white",borderColor:"#c5d2da",borderWidth:1,borderRadius:10,padding:12}},
   h(Text,{accessibilityRole:"header",style:{fontFamily:"Lora",fontSize:19,color:"#173651"}},copy.title),
   h(Text,{style:{fontFamily:"Source",fontSize:14,color:"#526b7d",lineHeight:20}},copy.help),
   h(View,{style:{flexDirection:"row",flexWrap:"wrap",gap:7}},
    ...["light","dark","system"].map(mode=>h(Pressable,{key:mode,testID:"ward-appearance-"+mode,accessibilityRole:"radio",accessibilityLabel:copy[mode],accessibilityState:{selected:current===mode,checked:current===mode},
     onPress:()=>{onChange(mode);context.setPreference(mode)},
     style:{flex:1,minWidth:80,minHeight:48,borderRadius:8,borderWidth:1,padding:8,alignItems:"center",justifyContent:"center",
      borderColor:current===mode?(dark?P.progress:"#195176"):"#c5d2da",
      backgroundColor:current===mode?(dark?P.active:"#195176"):"white"}},
     h(Text,{style:{fontFamily:"SourceSemibold",fontSize:14,textAlign:"center",color:current===mode?"white":"#173651"}},copy[mode]))))
  );
 }
 return {ThemeContext,PaintScope,AppearancePanel,View,Text,Pressable,TextInput,ScrollView,SafeAreaView,Switch,ActivityIndicator};
}
module.exports={PALETTE,normalizeAppearance,resolveAppearance,color,mapStyle,contrast,createAppearance};
