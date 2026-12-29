// Android-specific in-app notification center and settings. Notification
// permissions are requested only from an explicit category toggle.
const Plan=require("./notification-plan.cjs");
module.exports=function createNotifications(R,{
 View,Text,Pressable,Switch,Dialog,Action,Glyph,NativeModules,NativeEventEmitter,
 AppState,PermissionsAndroid,Platform,Linking,Alert,base,box,heading,blue,border,ink
}){
 const h=R.createElement,{useState,useEffect,useRef,useContext}=R;
 const Context=R.createContext(null);
 const bridge=()=>NativeModules?.WardNotifications;
 const languages=["en-PH","fil-PH","ceb-PH","bcl-PH"];
 const copy={
 title:["Notifications","Mga notification","Mga pahibalo","Mga pahibalo"],
 center:["Notification center","Sentro ng mga notification","Sentro sa pahibalo","Sentro kan mga pahibalo"],
 prefs:["Notification preferences","Mga setting ng notification","Mga gusto sa pahibalo","Mga setting kan pahibalo"],
 upcoming:["Upcoming program","Paparating na programa","Umaabot nga programa","Maabot na programa"],
 ongoing:["Program start","Pagsisimula ng programa","Pagsugod sa programa","Pagpoon kan programa"],
 suggestion:["Create-program suggestion","Paalala na gumawa ng programa","Sugyot sa paghimo og programa","Suhestiyon na maggibo nin programa"],
 updates:["App update alerts","Paalala ng app update","Mga pahibalo sa app update","Mga pahibalo sa update"],
 upcomingHelp:["One day and one hour before, when possible.","Isang araw at isang oras bago kung maaari.","Usa ka adlaw ug usa ka oras sa wala pa, kon mahimo.","Sarong aldaw asin sarong oras bago, kun posible."],
 ongoingHelp:["Around the scheduled start time; does not mean the meeting has begun.","Malapit sa nakatakdang oras; hindi ibig sabihing nagsimula na ang pulong.","Duol sa gitakdang oras; dili pasabot nga nagsugod na ang miting.","Harani sa oras na itinakda; dai nangangahulugan na nagpoon na an miting."],
 suggestionHelp:["A gentle weekly suggestion when no program is upcoming.","Banayad na lingguhang paalala kung walang paparating na programa.","Hinay nga senemanang sugyot kon walay umaabot nga programa.","Malumanay na semana-semanang suhestiyon kun mayo nin maabot na programa."],
 updatesHelp:["Checks on open and when Android permits background internet checks.","Nagsusuri sa pagbukas at kapag pinapayagan ng Android ang background check.","Mosusi sa pag-abli ug kon tugotan sa Android ang background check.","Nagsusuri sa pagbukas asin kun tinutugutan kan Android an background check."],
 privacy:["Lock-screen alerts are generic. Quiet hours: 10 PM to 7 AM. Android may delay alerts; force-stopped apps cannot deliver them until reopened.","Pangkalahatan ang lock-screen alerts. Tahimik mula 10 PM hanggang 7 AM. Maaaring maantala ng Android; buksan muli ang app kung force-stopped.","Kasagarang pahibalo sa lock screen. Hilom 10 PM–7 AM. Mahimong malangan sa Android; ablihi pag-usab kon force-stopped.","Pangkagabsan an lock-screen alerts. Matoninong 10 PM–7 AM. Puwedeng maantala kan Android; bukason giraray kun force-stopped."],
 off:["Android notifications are off. Enable a category to request permission.","Naka-off ang Android notifications. Pumili ng kategorya para humingi ng pahintulot.","Naka-off ang Android notifications. Pagpili og kategoriya aron mangayo og pagtugot.","Naka-off an Android notifications. Magpili nin kategorya para maghagad nin pagtugot."],
 denied:["Permission not granted. You can enable notifications in Android settings.","Walang pahintulot. Maaari mong i-enable sa Android settings.","Walay pagtugot. Mahimo nimong i-enable sa Android settings.","Mayong pagtugot. Puwedeng i-enable sa Android settings."],
 allowed:["Android notifications permitted","Pinapayagan ang Android notifications","Gitugotan ang Android notifications","Tinutugutan an Android notifications"],
 system:["Open Android settings","Buksan ang Android settings","Ablihi ang Android settings","Bukason an Android settings"],
 scheduled:["Scheduled","Nakatakda","Gitakda","Itinakda"],
 received:["Received","Natanggap","Nadawat","Narisibi"],
 empty:["No notifications yet.","Wala pang notification.","Wala pay pahibalo.","Mayo pang pahibalo."],
 noneScheduled:["No scheduled reminders.","Walang nakatakdang paalala.","Walay gitakdang pahinumdom.","Mayong nakatakdang paalala."],
 new:["New","Bago","Bag-o","Bago"],
 open:["Open","Buksan","Ablihi","Bukason"],
 clear:["Clear history","Burahin ang history","Hawana ang kasaysayan","Burahon an history"],
 clearConfirm:["Clear received notifications? Scheduled reminders are kept.","Burahin ang natanggap na notifications? Mananatili ang nakatakdang paalala.","Hawana ang nadawat? Ang gitakdang pahinumdom magpabilin.","Burahon an narisibing pahibalo? Magdadanay an nakatakda."],
 cancel:["Cancel","Kanselahin","Kanselahon","Kanselaron"],
 close:["Close","Isara","Sirad-i","Isara"],
 unavailable:["Notification settings could not be loaded. Try again.","Hindi ma-load ang notification settings. Subukan muli.","Dili ma-load ang notification settings. Sulayi pag-usab.","Dai ma-load an notification settings. Probaron giraray."],
 retry:["Retry","Subukan muli","Sulayi pag-usab","Probaron giraray"],
 };
 const t=(key,locale)=>copy[key]?.[locale]||copy[key]?.[0]||key;
 const time=(v,locale)=>{try{return new Intl.DateTimeFormat(languages[locale]||languages[0],{dateStyle:"medium",timeStyle:"short"}).format(new Date(v))}catch{return new Date(v).toLocaleString()}};
 let onProgramSaved=null;
 const notifyProgramSaved=data=>{try{onProgramSaved?.(data)}catch{/* A notification error cannot block a saved program. */}};
 function NotificationProvider({children,data,navigation,blocked,checkUpdate}){
  const native=bridge();
  const [state,setState]=useState(()=>Plan.parseState(null)),[ready,setReady]=useState(false),[err,setError]=useState(false),[denied,setDenied]=useState(false),[busy,setBusy]=useState(false),[visible,setVisible]=useState(false);
  const prefRef=useRef(Plan.emptyPrefs()),latest=useRef(data),nav=useRef(navigation),blockedRef=useRef(blocked),checkRef=useRef(checkUpdate),stateRef=useRef(state),pendingTap=useRef(null),serial=useRef(Promise.resolve()),mounted=useRef(false),initialized=useRef(false),busyRef=useRef(false),consumeBusy=useRef(false);
  nav.current=navigation;blockedRef.current=blocked;checkRef.current=checkUpdate;stateRef.current=state;
  const commit=raw=>{
   const next=Plan.parseState(raw);prefRef.current=next.prefs;stateRef.current=next;
   if(mounted.current){setState(next);setReady(true);setError(false);}
   return next;
  };
  const enqueue=fn=>{
   const task=serial.current.catch(()=>{}).then(fn);
   serial.current=task.catch(()=>{if(mounted.current)setError(true)});
   return task;
  };
  const refresh=()=>native?enqueue(async()=>{const next=commit(await native.getState());initialized.current=true;return next}):Promise.resolve(null);
  const reconcile=()=>!native?Promise.resolve(null):enqueue(async()=>{
   if(!initialized.current){commit(await native.getState());initialized.current=true}
   return commit(await native.sync(JSON.stringify(prefRef.current),JSON.stringify(Plan.schedule(latest.current?.list,prefRef.current))));
  });
  const go=entry=>{
   if(!entry||blockedRef.current||!nav.current)return false;
   if(entry.kind==="upcoming"||entry.kind==="ongoing"){
    if(!nav.current.openProgram?.(entry.programId))nav.current.select?.("list");
   }else if(entry.kind==="suggestion"){nav.current.select?.("templates")}
   else if(entry.kind==="updates"){nav.current.select?.("settings");checkRef.current?.()}
   else return false;
   setVisible(false);return true;
  };
  const consume=async()=>{
   // Keep the native token-validated pending tap durable until real navigation
   // is registered and the first-launch/consent/modal gates are clear.
   if(!native||blockedRef.current||!nav.current||consumeBusy.current)return;
   consumeBusy.current=true;
   try{
    const entry=Plan.parseTap(await native.consumeTap());
    if(entry)pendingTap.current=entry;
    if(pendingTap.current&&go(pendingTap.current))pendingTap.current=null;
    await refresh();
   }catch{/* Invalid/stale taps never change app state. */}
   finally{consumeBusy.current=false;}
  };
  useEffect(()=>{
   if(!native)return undefined;mounted.current=true;latest.current=data;
   const observer=saved=>{latest.current=saved;reconcile().catch(()=>{});};
   onProgramSaved=observer;
   reconcile().then(consume).catch(()=>{});
   const sub=AppState?.addEventListener?.("change",current=>{if(current==="active"){reconcile().then(consume).catch(()=>{});}});
   let tapListener;
   try{if(typeof NativeEventEmitter==="function"){const emitter=new NativeEventEmitter(native);tapListener=emitter.addListener("WardNotificationTap",consume);}}catch{}
   return()=>{mounted.current=false;sub?.remove();tapListener?.remove();if(onProgramSaved===observer)onProgramSaved=null;};
  },[native]);
  useEffect(()=>{latest.current=data;if(initialized.current)reconcile().catch(()=>{});},[data]);
  useEffect(()=>{if(!blocked&&navigation){consume().catch(()=>{});}},[navigation,blocked]);
  const toggle=async(kind,value)=>{
   if(!native||busyRef.current||!Plan.KINDS.includes(kind))return;
   busyRef.current=true;setBusy(true);setDenied(false);
   try{
    const result=await enqueue(async()=>{
     let current=commit(await native.getState());
     if(value&&!current.allowed){
      if(Platform?.OS==="android"&&Number(Platform.Version)>=33&&PermissionsAndroid?.request){
       const permission=PermissionsAndroid.PERMISSIONS?.POST_NOTIFICATIONS||"android.permission.POST_NOTIFICATIONS";
       await PermissionsAndroid.request(permission);
      }
      current=commit(await native.getState());
      if(!current.allowed){setDenied(true);return current;}
     }
     const next={...current.prefs,[kind]:value===true};
     prefRef.current=next;initialized.current=true;
     return commit(await native.sync(JSON.stringify(next),JSON.stringify(Plan.schedule(latest.current?.list,next))));
    });
    return result;
   }catch{setError(true);}
   finally{busyRef.current=false;setBusy(false);}
  };
  const open=()=>{setVisible(true);refresh().catch(()=>{});};
  const openEntry=entry=>{
   if(go(entry)&&stateRef.current.history.some(x=>x.key===entry.key))native?.markRead(entry.key).then(refresh).catch(()=>{});
  };
  const clear=()=>Alert?.alert?.(t("clear",data?.ui),t("clearConfirm",data?.ui),[{text:t("cancel",data?.ui),style:"cancel"},{text:t("clear",data?.ui),onPress:()=>native?.clearHistory().then(refresh).catch(()=>{})}]);
  const ctx=native?{state,ready,err,denied,busy,toggle,open,openEntry,clear,refresh,locale:data?.ui||0,route:navigation?.route,programs:latest.current?.list||[]}:null;
  return h(Context.Provider,{value:ctx},children,ctx&&visible?h(NotificationCenter,{close:()=>setVisible(false)}):null);
 }
 function NotificationCenter({close}){
  const c=useContext(Context);if(!c)return null;
  const lang=c.locale;
  const row=(entry,history)=>{
   const program=c.programs.find(p=>p.id===entry.programId&&!p.archived);
   const detail=program?.title||entry.version||"";
   return h(Pressable,{key:entry.key,testID:"ward-notification-item",accessibilityRole:"button",accessibilityLabel:t(entry.kind,lang)+(detail?" "+detail:""),onPress:()=>c.openEntry(entry),style:[box,{padding:10,gap:5,borderColor:border,flexDirection:"row",alignItems:"center",backgroundColor:"white"}]},
    h(Glyph,{name:entry.kind==="updates"?"download":entry.kind==="suggestion"?"plus":"bell",size:20,color:blue}),
    h(View,{style:{flex:1,minWidth:0,gap:3}},h(Text,{style:[base,{fontFamily:"SourceBold"}]},t(entry.kind,lang)),detail?h(Text,{style:base},detail):null,h(Text,{style:[base,{fontSize:13,color:"#526b7d"}]},time(entry.when,lang))),
    history&&!entry.read?h(Text,{style:[base,{fontSize:12,fontFamily:"SourceBold",color:blue}]},t("new",lang)):h(Glyph,{name:"chevron-right",size:16,color:blue}));
  };
  return h(Dialog,{testID:"ward-notification-center",accessibilityLabel:t("center",lang),close},
   h(Text,{style:heading},t("center",lang)),
   h(Text,{style:[base,{fontFamily:"SourceBold"}]},t("received",lang)),
   c.state.history.length?c.state.history.map(e=>row(e,true)):h(Text,{style:base},t("empty",lang)),
   c.state.history.length?h(Action,{label:t("clear",lang),outline:true,onPress:c.clear}):null,
   h(Text,{style:[base,{fontFamily:"SourceBold"}]},t("scheduled",lang)),
   c.state.scheduled.length?c.state.scheduled.slice(0,20).map(e=>row(e,false)):h(Text,{style:base},t("noneScheduled",lang)),
   h(Action,{label:t("close",lang),onPress:close}));
 }
 function NotificationBell(){
  const c=useContext(Context);if(!c||!["home","list","members","settings"].includes(c.route))return null;
  const unread=c.state.history.filter(x=>!x.read).length;
  return h(Pressable,{testID:"ward-notification-bell",accessibilityRole:"button",accessibilityLabel:t("center",c.locale)+(unread?" "+unread:""),onPress:c.open,style:{minWidth:48,minHeight:48,alignItems:"center",justifyContent:"center",position:"relative"}},
   h(Glyph,{name:"bell",size:24,color:"white"}),unread?h(View,{style:{position:"absolute",right:5,top:5,minWidth:16,height:16,borderRadius:8,paddingHorizontal:3,backgroundColor:"#c59b51",alignItems:"center",justifyContent:"center"}},h(Text,{style:[base,{fontSize:10,lineHeight:14,color:"#153650",fontFamily:"SourceBold"}]},String(Math.min(unread,99)))):null);
 }
 function NotificationPanel({locale=0}){
  const c=useContext(Context);if(!c)return null;
  return h(View,{testID:"ward-notification-settings",style:[box,{gap:12,backgroundColor:"#f7fafb",borderColor:"#afc2ce"}]},
   h(Text,{style:[heading,{fontSize:20}]},t("title",locale)),
   h(Action,{label:t("center",locale),glyph:"bell",outline:true,onPress:c.open}),
   h(Text,{style:base},t(c.state.allowed?"allowed":c.denied?"denied":"off",locale)),
   c.err?h(View,{style:{gap:4}},h(Text,{style:base},t("unavailable",locale)),h(Action,{label:t("retry",locale),outline:true,onPress:()=>c.refresh().catch(()=>{})})):null,
   !c.state.allowed&&c.denied?h(Action,{label:t("system",locale),outline:true,onPress:()=>Linking?.openSettings?.().catch(()=>{})}):null,
   h(Text,{style:[base,{fontFamily:"SourceBold"}]},t("prefs",locale)),
   ...Plan.KINDS.map(kind=>h(View,{key:kind,style:{gap:6,paddingVertical:6,borderTopWidth:1,borderColor:border}},
      h(View,{style:{flexDirection:"row",alignItems:"center",gap:8}},
       h(Text,{style:[base,{fontFamily:"SourceSemibold",flex:1,minWidth:0}]},t(kind,locale)),
       h(Switch,{testID:"ward-notification-"+kind,accessibilityLabel:t(kind,locale),value:c.state.prefs[kind]===true,disabled:!c.ready||c.busy,onValueChange:v=>c.toggle(kind,v)})),
      h(Text,{style:[base,{fontSize:13,lineHeight:18,color:"#526b7d"}]},t(kind+"Help",locale)))),
   h(Text,{style:[base,{fontSize:13,lineHeight:19,color:"#526b7d"}]},t("privacy",locale)));
 }
 return {NotificationProvider,NotificationBell,NotificationPanel,notifyProgramSaved};
};
