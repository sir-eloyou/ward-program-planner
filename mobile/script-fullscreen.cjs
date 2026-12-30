// Ward Planner's read-only Script preview reader. The planner owns the exact
// existing Script rows and filtering. No program writes, network or printing.
const MIN_TEXT=0.85,MAX_TEXT=1.6,STEP=0.15;
const textScale=(value,delta=0)=>Math.round(Math.max(MIN_TEXT,Math.min(MAX_TEXT,(Number.isFinite(value)?value:1)+delta))*100)/100;
const COLORS={
 light:{bg:"#f5f8fa",panel:"#ffffff",text:"#173750",muted:"#537183",accent:"#1c6388",gold:"#80601c",border:"#cbd9e2"},
 dark:{bg:"#142536",panel:"#203448",text:"#eef4f8",muted:"#b5c8d8",accent:"#9fd4f7",gold:"#ead19b",border:"#496277"}
};
function createScriptFullscreenReader(React,{View,Text,Pressable,ScrollView,Modal,SafeAreaView,ThemeContext,Action,useWindowDimensions}){
 const h=React.createElement;
 const {useState,useContext,useRef}=React;
 return function ScriptFullscreenReader({children,t,title,details,unit,attendance,notice,language,uiLanguage,rows}){
  const tr=s=>uiLanguage===3?(s.split('|')[3]||t(s)):t(s);
  const theme=useContext(ThemeContext),{width,fontScale=1}=useWindowDimensions();
  const colors=COLORS[theme?.resolved==="dark"?"dark":"light"];
  const [open,setOpen]=useState(false),[scale,setScale]=useState(1);
  const scrollRef=useRef(null),offset=useRef(0);
  const show=()=>{offset.current=0;setScale(1);setOpen(true)};
  const close=()=>setOpen(false);
  const change=delta=>setScale(n=>textScale(n,delta));
  const wide=width>=680,compact=width<355||fontScale>1.25;
  const bodySize=Math.round((wide?23:20)*scale),headSize=Math.round((wide?35:29)*scale);
  const text={fontFamily:"Source",includeFontPadding:false,color:colors.text,flexShrink:1,minWidth:0};
  const bold={...text,fontFamily:"SourceBold"};
  const small={...text,fontSize:Math.max(14,Math.round(14*scale)),lineHeight:Math.max(20,Math.round(20*scale)),color:colors.muted};
  const control=(id,label,visual,action,disabled=false)=>h(Pressable,{key:id,testID:id,accessibilityRole:"button",accessibilityLabel:label,accessibilityState:{disabled},disabled,onPress:action,style:({pressed})=>({minWidth:44,minHeight:44,paddingHorizontal:10,borderWidth:1,borderColor:colors.border,borderRadius:8,backgroundColor:colors.bg,justifyContent:"center",alignItems:"center",opacity:disabled ? 0.45 : pressed ? 0.78 : 1})},h(Text,{style:{...bold,fontSize:16,color:colors.accent,textAlign:"center"}},visual));
  const controls=h(View,{style:{flexDirection:"row",gap:6,alignItems:"center",flexWrap:"wrap"}},
   control("ward-script-text-smaller",tr("Decrease text size|Liitan ang teksto|Gamay nga teksto|Paliiton an teksto"),"A−",()=>change(-STEP),scale<=MIN_TEXT),
   h(Text,{testID:"ward-script-text-size",accessibilityLabel:tr("Text size|Laki ng teksto|Gidak-on sa teksto|Kadakulon kan teksto")+" "+Math.round(scale*100)+"%",style:{...text,fontSize:14,color:colors.muted}},Math.round(scale*100)+"%"),
   control("ward-script-text-larger",tr("Increase text size|Palakihin ang teksto|Dako nga teksto|Padakuon an teksto"),"A+",()=>change(STEP),scale>=MAX_TEXT)
  );
  const headerTitle=h(View,{style:{flexDirection:"row",gap:8,alignItems:"center",flex:1,minWidth:0}},
   control("ward-script-back",tr("Back|Bumalik|Balik|Balik"),"‹",close),
   h(Text,{accessibilityRole:"header",style:{...bold,fontSize:20,minWidth:0}},tr("Script|Iskrip|Iskrip|Iskrip")));
  const closeButton=control("ward-script-close",tr("Close|Isara|Sirad-i|Isara"),"× "+tr("Close|Isara|Sirad-i|Isara"),close);
  const rowList=Array.isArray(rows)?rows:[];
  return h(View,{style:{gap:8}},
   h(Action,{label:tr("Fullscreen script|Buong screen na iskrip|Tibuok screen nga iskrip|Bilog na screen na iskrip"),glyph:"maximize",onPress:show}),
   children,
   open&&h(Modal,{visible:true,animationType:"none",transparent:false,presentationStyle:"fullScreen",testID:"ward-script-fullscreen",onRequestClose:close,supportedOrientations:["portrait","landscape","landscape-left","landscape-right"]},
    h(SafeAreaView,{style:{flex:1,backgroundColor:colors.bg},accessibilityViewIsModal:true,onAccessibilityEscape:close},
     h(View,{style:{padding:10,gap:8,backgroundColor:colors.panel,borderBottomWidth:1,borderColor:colors.border}},
      h(View,{style:{flexDirection:"row",gap:8,alignItems:"center",justifyContent:"space-between",flexWrap:"wrap"}},
       headerTitle,!compact&&controls,closeButton),
      compact&&controls),
     h(ScrollView,{ref:scrollRef,testID:"ward-script-scroll",style:{flex:1,minHeight:0},contentContainerStyle:{flexGrow:1,alignItems:"stretch",paddingHorizontal:wide?28:18,paddingTop:22,paddingBottom:34},scrollEnabled:true,nestedScrollEnabled:true,removeClippedSubviews:false,showsVerticalScrollIndicator:true,onScroll:e=>{offset.current=e.nativeEvent.contentOffset.y},scrollEventThrottle:32},
      h(View,{collapsable:false,style:{width:"100%",maxWidth:800,minWidth:0,alignSelf:"center",flexShrink:0,gap:14}},
       unit&&h(Text,{style:small},unit),
       h(Text,{accessibilityRole:"header",style:{...text,fontFamily:"Lora",includeFontPadding:true,fontSize:headSize,lineHeight:Math.round(headSize*1.22)}},title),
       details&&h(Text,{style:{...small,fontSize:Math.max(16,Math.round(16*scale))}},details),
       attendance&&h(Text,{style:small},attendance),
       notice&&h(Text,{style:small},notice),
       h(Text,{style:{...bold,color:colors.accent,fontSize:13,letterSpacing:0.8}},[tr("Reading mode|Pagbasa|Pagbasa|Pagbasa"),language].filter(Boolean).join(" · ").toUpperCase()),
       ...rowList.map((entry,index)=>h(View,{key:entry.id||index,testID:"ward-script-reading-row",style:{gap:10,borderBottomWidth:1,borderColor:colors.border,paddingVertical:14,minWidth:0}},
        h(View,{style:{flexDirection:"row",gap:10,alignItems:"flex-start"}},
         h(View,{style:{minWidth:34,minHeight:32,borderWidth:1,borderColor:colors.border,borderRadius:8,alignItems:"center",justifyContent:"center",backgroundColor:colors.panel}},h(Text,{style:{...bold,fontSize:12,color:colors.accent}},String(index+1).padStart(2,"0"))),
         h(Text,{accessibilityRole:"header",style:{...bold,fontSize:Math.max(18,bodySize-1),lineHeight:Math.round(bodySize*1.28),color:colors.gold,flex:1}},entry.label)),
        entry.cue&&h(Text,{style:{...small,fontStyle:"italic"}},entry.cue),
        h(Text,{style:{...text,fontSize:bodySize,lineHeight:Math.round(bodySize*1.48)}},entry.text),
        entry.notes&&h(Text,{style:small},entry.notes)
       ))
      )),
     h(View,{style:{paddingVertical:10,paddingHorizontal:12,alignItems:"center",borderTopWidth:1,borderColor:colors.border,backgroundColor:colors.panel}},
      h(Text,{style:{...small,textAlign:"center"}},tr("Scroll to read the full script|Mag-scroll para mabasa ang buong iskrip|I-scroll aron mabasa ang tibuok iskrip|Mag-scroll para mabasa an bilog na iskrip")))
    ))
  );
 };
}
module.exports={createScriptFullscreenReader,textScale,MIN_TEXT,MAX_TEXT,STEP};
