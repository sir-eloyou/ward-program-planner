import React, { useState, useEffect, useContext, useRef } from "react";
import { registerRootComponent } from "expo";
import {
  View as NativeView,
  Text as NativeText,
  Pressable as NativePressable,
  TextInput as NativeTextInput,
  Keyboard,
  ScrollView as NativeScrollView,
  Modal,
  Switch as NativeSwitch,
  Image,
  Linking,
  Alert,
  BackHandler,
  StatusBar,
  Share,
  useWindowDimensions,
  useColorScheme,
  ActivityIndicator as NativeActivityIndicator,
  AccessibilityInfo,
  Animated,
  AppState,
  NativeModules,
  NativeEventEmitter,
  PermissionsAndroid,
  Platform,
} from "react-native";
import { SafeAreaProvider, SafeAreaView as NativeSafeAreaView, useSafeAreaInsets } from "react-native-safe-area-context";
import { useFonts } from "expo-font";
import { SvgXml } from "react-native-svg";

import { DateTimePickerAndroid } from "@react-native-community/datetimepicker";
import Slider from "@react-native-community/slider";
import * as Crypto from "expo-crypto";
import * as Application from "expo-application";
import * as Clipboard from "expo-clipboard";
import * as Awake from "expo-keep-awake";
import * as Nav from "expo-navigation-bar";
import * as DB from "expo-sqlite";
import * as FS from "expo-file-system/legacy";
import * as Pick from "expo-document-picker";
import * as Sharing from "expo-sharing";
import * as Print from "expo-print";
import { serializeDocument, offlineLink, secureProgramLink } from "./share-link";
import { hourglassSvg } from "./countdown";
import QR from "react-native-qrcode-svg";
import { symbols, logo, original } from "./art";
const {tabletScale,dp}=require("./responsive-scale.cjs");
const {createAppearance,normalizeAppearance,resolveAppearance,color:appearanceColor,PALETTE:appearancePalette}=require("./appearance.cjs");
const {ThemeContext,PaintScope,AppearancePanel,View,Text,Pressable,TextInput,ScrollView,SafeAreaView,Switch,ActivityIndicator}=createAppearance(React,{
  View:NativeView,Text:NativeText,Pressable:NativePressable,TextInput:NativeTextInput,ScrollView:NativeScrollView,
  SafeAreaView:NativeSafeAreaView,Switch:NativeSwitch,ActivityIndicator:NativeActivityIndicator,
});
const {ProgramBrowser,MonthBrowser}=require("./program-browser")(React,{View,Text,TextInput,Pressable,Modal,ScrollView,useWindowDimensions,Glyph,Keyboard});
const UpdateCheck=require("./update-check.cjs");
const UpdateDiagnostics=require("./update-diagnostics.cjs");
const UpdatePresentation=require("./update-presentation.cjs");
const HandoutGeometry=require("./handout-geometry.cjs");
const PrintFrame=require("./print-frame.cjs");
const {saveDocument}=require("./document-save.cjs");
const DownloadCount=require("./download-count.cjs");
const OfficialHymns=require("./hymn-official.cjs");
const GuidedTour=require("./guided-tour.cjs");
const TourContext=React.createContext(null);
function usePlannerDimensions(){
  const dimensions=useWindowDimensions(),tour=useContext(TourContext);
  return tour?.viewportWidth?{...dimensions,width:tour.viewportWidth}:dimensions;
}
const InstalledNotes=require("./update-notes.json");
const UPDATE_RUNTIME=UpdateCheck.runtimeCurrent(Application);
const navy = "#153650",
  ink = "#173651",
  blue = "#195176",
  gold = "#e9c588",
  paper = "#f7f9fa",
  border = "#c5d2da";
const box = {
  backgroundColor: "white",
  borderRadius: 12,
  borderWidth: 1,
  borderColor: border,
  padding: 14,
  gap: 10,
};
const row = {
  flexDirection: "row",
  flexWrap: "wrap",
  alignItems: "center",
  gap: 8,
};
const base = { fontFamily: "Source", fontSize: 16, color: ink, flexShrink: 1, minWidth: 0, includeFontPadding: false };
function nativeTextStyle(style) {
  if (style.fontFamily !== "Source") return PaperTypefaces.resolveBold(style);
  const w = style.fontWeight === "bold" ? 700 : Number(style.fontWeight || 400);
  return {...style,fontFamily:w>=700?"SourceBold":w>=500?"SourceSemibold":"Source",fontWeight:"normal"};
}
const heading = {
  ...base,
  fontFamily: "Lora",
  // Lora has tall native descent metrics; preserve them in serif titles only.
  includeFontPadding: true,
  fontSize: 22,
  letterSpacing: -0.6,
};
const {NotificationProvider,NotificationBell,NotificationPanel,notifyProgramSaved}=require("./notifications-ui")(React,{
  View,Text,Pressable,Switch,Dialog,Action,Glyph,NativeModules,NativeEventEmitter,
  AppState,PermissionsAndroid,Platform,Linking,Alert,base,box,heading,blue,border,ink
});
function NotificationLayer({children,data,navigation,blocked}){
  const updates=useContext(UpdateContext);
  return <NotificationProvider data={data} navigation={navigation} blocked={blocked} checkUpdate={()=>updates?.check(false)}>{children}</NotificationProvider>;
}
const buttonCenter={ flexWrap:"nowrap", alignItems:"center", alignContent:"center", justifyContent:"center" };
const primary = {
  ...buttonCenter,
  backgroundColor: blue,
  paddingHorizontal: 14,
  paddingVertical: 10,
  borderRadius: 8,
  minHeight: 48,
  maxWidth: "100%",
  justifyContent: "center",
  alignItems: "center",
};
const Night = React.createContext(false),
  Record = React.createContext(null),
  Submit = React.createContext(null),
  LiveLayout = React.createContext({mode:null,setMode:()=>{}});
let root,
  notifyAdvisoryAccepted,
  notifyNavigation,
  quickStartAnchor,
  quickStartTimer,
  goBack,
  reload,
  ask,
  session = {},
  people = [],
  store;
const expand = new Map();
const top = () => root?.scrollTo({ y: 0, animated: false });
const goToTemplates=()=>{clearTimeout(quickStartTimer);let attempts=0;const tryScroll=()=>{const inner=root?.getInnerViewNode?.();if(inner!=null&&quickStartAnchor?.measureLayout){quickStartAnchor.measureLayout(inner,(_x,y)=>root?.scrollTo({y:Math.max(0,y-8),animated:true}),()=>{if(++attempts<6)quickStartTimer=setTimeout(tryScroll,90)});}else if(++attempts<6)quickStartTimer=setTimeout(tryScroll,90);};quickStartTimer=setTimeout(tryScroll,100)};
const onError = (e) => Alert.alert("Ward Planner", String(e.message || e));
const askYes = (title) =>
  new Promise((done) =>
    Alert.alert(title, undefined, [
      { text: "Cancel", onPress: () => done(false) },
      { text: "OK", onPress: () => done(true) },
    ]),
  );
function Action({ label, onPress, disabled = false, outline = false, glyph, layout, selected, iconOnly=false }) {
  const scale=tabletScale(usePlannerDimensions()),theme=useContext(ThemeContext),night=useContext(Night);
  const palette=DesignContrast.palette(night||theme.paint),foreground=disabled?palette.disabledText:outline?palette.text:palette.solidText;
  return (
    <PaintScope paint={false}><Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{...(selected===undefined?{}:{selected}),disabled}}
      disabled={disabled}
      onPress={onPress}
      style={({ pressed }) => [
        primary,
        scale>1&&{minHeight:dp(48,scale),paddingHorizontal:dp(14,scale),paddingVertical:dp(10,scale)},
        glyph && { flexDirection: "row", gap: dp(8,scale) },
        iconOnly&&{width:dp(48,scale),height:dp(48,scale),paddingHorizontal:0,paddingVertical:0},
        layout,
        {backgroundColor:disabled?palette.disabled:outline?(pressed?palette.pressed:palette.control):(pressed?palette.solidPressed:palette.solid),borderWidth:1,borderColor:outline||disabled?palette.controlBorder:palette.solid},
      ]}
    >
      {glyph && <View accessible={false} importantForAccessibility="no"><Glyph name={glyph} size={dp(20,scale)} color={foreground} /></View>}
      {!iconOnly&&<Text
        style={[base, { color:foreground, fontFamily: "SourceSemibold", fontSize:dp(16,scale),lineHeight:dp(22,scale), textAlign:"center", textAlignVertical:"center" }]}
      >
        {label}
      </Text>}
    </Pressable></PaintScope>
  );
}
function Dialog({ children, close, accessibilityLabel, testID, keyboardAware=false, keyboardExpected=false }) {
  const {height}=useWindowDimensions();
  const [keyboardTop,setKeyboardTop]=useState(null);
  useEffect(()=>{
    if(!keyboardAware)return;
    const show=Keyboard?.addListener?.('keyboardDidShow',e=>setKeyboardTop(e.endCoordinates?.screenY??null));
    const hide=Keyboard?.addListener?.('keyboardDidHide',()=>setKeyboardTop(null));
    const current=Keyboard?.metrics?.();if(current?.screenY!=null)setKeyboardTop(current.screenY);
    return()=>{show?.remove?.();hide?.remove?.()};
  },[keyboardAware]);
  // Prompt-only: a full-height transparent Android Modal may stay behind IME
  // even when the root window reports its original height. Keep input visible
  // above the measured keyboard, and leave other dialogs exactly unchanged.
  const measured=Number.isFinite(keyboardTop), avoiding=keyboardAware&&(measured||keyboardExpected&&height<500), available=avoiding?Math.max(64,Math.min(height,measured?keyboardTop-24:Math.round(height*.31))):height;
  const compact=avoiding&&available<220;
  // Percent maxHeight alone does not bound a Yoga ScrollView inside a
  // transparent Modal. Long pickers previously extended under system bars.
  const safeHeight=avoiding?Math.max(60,available-12):Math.max(140,height-64);
  return (
    <Modal
      visible
      transparent
      testID={testID}
      accessibilityLabel={accessibilityLabel}
      animationType="none"
      onRequestClose={close || (() => {})}
    >
      <View
        style={{
          flex: 1,
          backgroundColor: "#102c45aa",
          justifyContent: "center",
          alignItems: "center",
          padding: avoiding?6:16,
          ...(avoiding?{flex:0,height:available,justifyContent:compact?"flex-start":"center"}:{})
        }}
      >
        <View
          testID="ward-dialog-box"
          accessibilityViewIsModal={!!accessibilityLabel}
          style={[
            box,
            { width: "100%", maxWidth: 540, maxHeight: safeHeight, flexShrink: 1, padding: compact?8:18 },
          ]}
        >
          <ScrollView
            testID="ward-dialog-scroll"
            style={{flexGrow:0,flexShrink:1,maxHeight:Math.max(compact?44:100,safeHeight-(compact?16:36))}}
            keyboardShouldPersistTaps="handled"
            showsVerticalScrollIndicator
            contentContainerStyle={{ gap: compact?5:12, paddingBottom:4 }}
          >
            {children}
          </ScrollView>
        </View>
      </View>
    </Modal>
  );
}
// Saved templates are actual local records, not sample program cards. Actions
// call the same planner storage operations, without recreating a saved template.
function SavedTemplateCard({title,locale=0,onUse,onRename,onDelete}){
  const {paint:dark}=useContext(ThemeContext),scale=tabletScale(usePlannerDimensions());
  const [mode,setMode]=useState(null),[name,setName]=useState(""),[renameFocused,setRenameFocused]=useState(false);
  useEffect(()=>{if(mode!=="rename")return;const hide=Keyboard?.addListener?.("keyboardDidHide",()=>setRenameFocused(false));return()=>hide?.remove?.();},[mode]);
  const words=[
    ["Saved template","Use template","Template actions","Rename","Delete","Cancel","Save","Template name"],
    ["Naka-save na template","Gamitin ang template","Mga aksyon sa template","Palitan ang pangalan","Burahin","Kanselahin","I-save","Pangalan ng template"],
    ["Gitipig nga template","Gamita ang template","Mga aksyon sa template","Usba ang ngalan","Papasa","Kanselahon","Tipigi","Ngalan sa template"],
    ["Naka-save na template","Gamiton an template","Mga aksyon sa template","Salidahon an ngaran","Haleon","Kanselahon","I-save","Ngaran kan template"]
  ][locale]||["Saved template","Use template","Template actions","Rename","Delete","Cancel","Save","Template name"];
  const [kind,use,menu,rename,remove,cancel,save,label]=words;
  const colors=dark?{card:"#1c2d3e",line:"#607e92",divider:"#32485a",title:"#eff4fb",muted:"#bac9d9",accent:"#dcb779",badge:"#4b3a28",icon:"#f5d492",menu:"#283f51",button:"#a9c9dc",buttonInk:"#173650"}:
    {card:"#fff",line:"#b7cbd6",divider:"#e3edf3",title:"#173651",muted:"#526b7d",accent:"#ba8a38",badge:"#f5e7cb",icon:"#996523",menu:"#e7eff4",button:"#185775",buttonInk:"#fff"};
  const size=n=>dp(n,scale),close=()=>{setRenameFocused(false);setMode(null);},saveRename=()=>{const next=name.trim();if(next){onRename(next);close();}};
  return <View testID="ward-saved-template-card" style={{backgroundColor:colors.card,borderWidth:1,borderColor:colors.line,borderRadius:size(14),padding:size(12),gap:size(12)}}>
    <View style={{position:"absolute",left:0,top:size(17),height:size(34),width:size(3),borderRadius:2,backgroundColor:colors.accent}}/>
    <View style={{flexDirection:"row",alignItems:"center",gap:size(12),minWidth:0}}>
      <View accessible={false} importantForAccessibility="no" style={{width:size(48),height:size(54),borderRadius:size(10),alignItems:"center",justifyContent:"center",flexShrink:0,backgroundColor:colors.badge}}>
        <SvgXml width={size(32)} height={size(38)} color={colors.icon} xml={'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 28" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="2" width="18" height="24" rx="2"/><path d="M7 9h6M7 13h10M7 17h6M15 2v9l3-2 3 2V2" fill="none"/></svg>'}/>
      </View>
      <View style={{flex:1,minWidth:0,gap:3}}>
        <Text testID="ward-saved-template-title" style={[base,{fontFamily:"SourceBold",fontSize:size(18),color:colors.title}]}>{title}</Text>
        <Text style={[base,{fontSize:size(13),color:colors.muted}]}>{kind}</Text>
      </View>
      <Pressable testID="ward-saved-template-menu" accessibilityRole="button" accessibilityLabel={menu+": "+title} onPress={()=>setMode("menu")}
        style={({pressed})=>({width:size(48),minHeight:size(48),borderRadius:size(10),borderWidth:1,borderColor:colors.line,backgroundColor:colors.menu,alignItems:"center",justifyContent:"center",flexShrink:0,opacity:pressed?.8:1})}>
        <Glyph name="ellipsis-vertical" size={size(22)} color={colors.muted}/>
      </Pressable>
    </View>
    <View style={{height:1,backgroundColor:colors.divider}}/>
    <Pressable testID="ward-use-template" accessibilityRole="button" accessibilityLabel={use+": "+title} onPress={onUse}
      style={({pressed})=>({backgroundColor:colors.button,borderRadius:size(8),minHeight:size(48),flexDirection:"row",alignItems:"center",paddingHorizontal:size(12),paddingVertical:size(9),gap:size(8),opacity:pressed?.82:1})}>
      <Glyph name="plus" size={size(22)} color={colors.buttonInk}/>
      <Text style={[base,{flex:1,color:colors.buttonInk,fontFamily:"SourceBold",textAlign:"center",fontSize:size(16)}]}>{use}</Text>
      <Glyph name="chevron-right" size={size(20)} color={colors.buttonInk}/>
    </Pressable>
    {mode==="menu"&&<Dialog testID="ward-template-actions" accessibilityLabel={menu} close={close}>
      <Text style={heading}>{title}</Text>
      <Action label={rename} outline onPress={()=>{setName(title);setMode("rename");}}/>
      <Action label={remove} outline glyph="trash" onPress={()=>{close();setTimeout(()=>onDelete(),100);}}/>
      <Action label={cancel} outline onPress={close}/>
    </Dialog>}
    {mode==="rename"&&<Dialog keyboardAware keyboardExpected={renameFocused} testID="ward-template-rename" accessibilityLabel={rename} close={close}>
      <Text style={heading}>{rename}</Text>
      <TextInput testID="ward-template-rename-name" accessibilityLabel={label} value={name} onChangeText={setName} autoCapitalize="sentences" disableFullscreenUI={true} returnKeyType="done" onFocus={()=>setRenameFocused(true)} onBlur={()=>setRenameFocused(false)} onSubmitEditing={saveRename} style={[box,{minHeight:size(48),fontSize:size(16),fontFamily:"Source",color:ink}]}/>
      <Action label={save} disabled={!name.trim()} onPress={saveRename}/>
      <Action label={cancel} outline onPress={close}/>
    </Dialog>}
  </View>;
}
// Update state is isolated from the user's program database and backups.
const UpdateContext=React.createContext(null);
const updateStrings={
 title:["Update Center","Update Center","Update Center","Update Center"],
  downloadStep:["Download","Download","Download","Download"],verifyStep:["Verify","I-verify","I-verify","Patunayan"],installStep:["Install","I-install","I-install","I-install"],
  waitingProgress:["Waiting for download progress…","Naghihintay sa download progress…","Naghulat sa download progress…","Naghahalat sa download progress…"],
  releaseNotes:["Release notes","Mga pagbabago","Mga kausaban","Mga pagbabago"],retryDownload:["Retry download","I-download muli","I-download pag-usab","Mag-download giraray"],retryInstall:["Try installer again","Subukang mag-install muli","Sulayi pag-usab ang installer","Probaron giraray an installer"],reference:["Support reference","Support reference","Support reference","Support reference"],
 version:["App version","Bersyon ng app","Bersyon sa app","Bersyon kan app"],
 build:["Build","Build","Build","Build"],
 check:["Check for updates","Tingnan ang mga update","Susiha ang mga update","Hilingon an mga update"],
 checking:["Checking for updates…","Tinitingnan ang mga update…","Gisusi ang mga update…","Hinihiling an mga update…"],
 none:["You're up to date.","Napapanahon ang app mo.","Bag-o ang bersyon sa imong app.","Bago na an bersyon kan app mo."],
 offline:["Couldn't check. Check your connection and try again.","Hindi makapag-check. Suriin ang internet at subukan muli.","Wala masusi. Susiha ang internet ug sulayi pag-usab.","Dai nakapag-check. Hilingon an internet asin probaron giraray."],
 "rate-limited":["Update service is busy. Try again later.","Abala ang update service. Subukan muli mamaya.","Busy ang update service. Sulayi unya.","Busy an update service. Probaron giraray sa maabot na oras."],
 unavailable:["Update information is unavailable right now.","Hindi available ang impormasyon ng update.","Dili magamit ang impormasyon sa update karon.","Dai pa makukua an impormasyon kan update."],
 invalid:["Update information could not be verified.","Hindi ma-verify ang impormasyon ng update.","Wala makumpirma ang impormasyon sa update.","Dai napatunayan an impormasyon kan update."],
 available:["Update available","May bagong update","Adunay bag-ong update","May bag-ong update"],
 newVersion:["New version","Bagong bersyon","Bag-ong bersyon","Bag-ong bersyon"],
 download:["Update now","I-update ngayon","I-update karon","I-update ngunyan"],
 browser:["Open official download","Buksan ang opisyal na download","Ablihi ang opisyal nga download","Buksan an opisyal na download"],
 downloading:["Downloading update…","Dina-download ang update…","Gi-download ang update…","Dina-download an update…"],
 verifying:["Verifying downloaded APK…","Bine-verify ang APK…","Gisusi ang APK…","Pinapatunayan an APK…"],
 cancelled:["Download cancelled.","Kinansela ang download.","Gikansela ang download.","Kinansela an download."],
 cancelling:["Cancelling…","Kinakansela…","Gikansela…","Kinakansela…"],
 cancel:["Cancel download","Kanselahin ang download","Kanselahon ang download","Kanselahon an download"],
 permission:["Allow installation","Payagan ang installation","Tugoti ang pag-install","Tugutan an pag-install"],
 permissionHelp:["Android requires permission to install updates from this app. Tap Allow installation, then choose Allow from this source.","Kailangan ng pahintulot ng Android para mag-install mula sa app na ito. Piliin ang Allow installation, pagkatapos ay Allow from this source.","Kinahanglan sa Android ang permiso sa pag-install gikan sa app. Pindota ang Allow installation ug Allow from this source.","Kaipuhan nin tugot sa Android para mag-install hali sa app na ini. Pindoton an Allow installation, tapos Allow from this source."],
 ready:["Verified update ready to install.","Na-verify na ang update at handa nang i-install.","Na-verify na ang update ug andam i-install.","Napatunayan na an update asin andam nang i-install."],
 install:["Install update","I-install ang update","I-install ang update","I-install an update"],
 installer:["Android installer opened. Confirm installation on your device.","Bukas na ang Android installer. Kumpirmahin ang installation sa device.","Naablihan ang Android installer. Kumpirmaha ang pag-install sa device.","Bukas na an Android installer. Kumpirmahon an pag-install sa device."],
 network:["Couldn't download the update. Try again or use the official browser download.","Hindi ma-download ang update. Subukan muli o gamitin ang opisyal na browser download.","Wala ma-download ang update. Sulayi pag-usab o gamita ang opisyal nga browser download.","Dai na-download an update. Probaron giraray o gamiton an opisyal na browser download."],
 integrityI0:["Verification failed (reference I0).","Hindi na-verify (reference I0).","Wala ma-verify (reference I0).","Dai na-verify (reference I0)."],
 integrityI1:["Installed app identity could not be confirmed (I1).","Hindi nakumpirma ang identity ng naka-install na app (I1).","Wala makumpirma ang identity sa app (I1).","Dai nakumpirma an identity kan app (I1)."],
 integrityI2:["Update metadata could not be confirmed (I2).","Hindi nakumpirma ang update metadata (I2).","Wala makumpirma ang update metadata (I2).","Dai nakumpirma an update metadata (I2)."],
 integrityI3:["The update version does not match the installed app (I3).","Hindi tugma ang bersyon ng update (I3).","Dili motakdo ang bersyon sa update (I3).","Dai magkapareho an bersyon kan update (I3)."],
 integrityI4:["The download destination could not be verified (I4).","Hindi na-verify ang download destination (I4).","Wala ma-verify ang download destination (I4).","Dai na-verify an download destination (I4)."],
 integrityI5:["Downloaded data did not match the verified release (I5).","Hindi tumugma ang download sa verified release (I5).","Dili motakdo ang download sa verified release (I5).","Dai magkapareho an download asin verified release (I5)."],
 integrityI6:["APK package or signature could not be confirmed (I6).","Hindi nakumpirma ang APK package o signature (I6).","Wala makumpirma ang APK package o signature (I6).","Dai nakumpirma an APK package o signature (I6)."],
 integrityI7:["The verified update file is missing or changed (I7).","Nawala o nagbago ang verified update file (I7).","Nawala o nausab ang verified update file (I7).","Nawala o nagbago an verified update file (I7)."],
 retryIntegrity:["Check again","Suriin muli","Susihon pag-usab","Suriin giraray"],
 integrity:["The APK could not be verified. Do not install it.","Hindi ma-verify ang APK. Huwag itong i-install.","Wala ma-verify ang APK. Ayaw kini i-install.","Dai napatunayan an APK. Dai ini i-install."],
 storage:["Not enough space for the verified update. Free some storage and try again.","Kulang ang storage para sa update. Magbakante at subukan muli.","Kulang ang storage para sa update. Pagbakante ug sulayi pag-usab.","Kulang an storage para sa update. Magbakante asin probaron giraray."],
 installerError:["Android installer unavailable. Use the official browser download.","Hindi available ang Android installer. Gamitin ang opisyal na browser download.","Dili magamit ang Android installer. Gamita ang opisyal nga browser download.","Dai magamit an Android installer. Gamiton an opisyal na browser download."],
 later:["Later","Mamaya","Unya","Sa maabot na oras"],
 close:["Close","Isara","Sirad-i","Isara"],
 notes:["What's new","Mga bagong pagbabago","Bag-ong mga kausaban","Bag-ong mga pagbabago"],
 installed:["You're using the new version","Naka-install na ang bagong bersyon","Naka-install na ang bag-ong bersyon","Naka-install na an bag-ong bersyon"],
 details:["The APK is downloaded and verified first. Android asks you to confirm installation.","Dina-download at bine-verify muna ang APK. Hihingi ang Android ng kumpirmasyon bago mag-install.","Gi-download ug gi-verify una ang APK. Mangayo ang Android og kumpirmasyon sa pag-install.","Dina-download asin pinapatunayan muna an APK. Mahagad an Android nin kumpirmasyon bago mag-install."],
 fallback:["English release notes","English na release notes","English nga release notes","English na release notes"],
 cached:["Previously verified update","Na-verify na update dati","Na-verify na update kaniadto","Dating na-verify na update"],
 openFailed:["Couldn't open the download link.","Hindi mabuksan ang download link.","Dili maablihan ang download link.","Dai mabuksan an download link."],
};
const updateLanguages=["en","tl","ceb","bik"];
const ulabel=(key,locale)=>updateStrings[key]?.[locale]||updateStrings[key]?.[0]||"";
let updateDb;
function loadUpdatePrefs(current){
 if(!current||process.env.NODE_ENV==="test")return UpdateCheck.emptyPrefs();
 try{
  updateDb??=DB.openDatabaseSync("ward-update-preferences.db");
  updateDb.execSync("CREATE TABLE IF NOT EXISTS prefs (id INTEGER PRIMARY KEY,data TEXT NOT NULL)");
  const row=updateDb.getFirstSync("SELECT data FROM prefs WHERE id=1");
  return UpdateCheck.readPrefs(row?.data,current);
 }catch{return UpdateCheck.emptyPrefs();}
}
function saveUpdatePrefs(value){
 if(process.env.NODE_ENV==="test")return;
 try{
  updateDb??=DB.openDatabaseSync("ward-update-preferences.db");
  updateDb.execSync("CREATE TABLE IF NOT EXISTS prefs (id INTEGER PRIMARY KEY,data TEXT NOT NULL)");
  updateDb.runSync("INSERT OR REPLACE INTO prefs (id,data) VALUES (1,?)",JSON.stringify(value));
 }catch{/* Update checking must never block or damage the planner. */}
}
function NoteList({notes,locale}){
 if(!notes)return null;
 const lang=updateLanguages[locale]||"en",items=notes[lang]||notes.en||[];
 return <View style={{gap:8,width:"100%"}}>
   {lang!=="en"&&!notes[lang]&&<Text style={[base,{fontSize:13,color:"#526d7d"}]}>{ulabel("fallback",locale)}</Text>}
   {items.map((item,i)=><View key={i} style={{flexDirection:"row",alignItems:"flex-start",gap:8}}><Text accessible={false} style={[base,{color:blue}]}>•</Text><Text style={[base,{flex:1,lineHeight:22}]}>{item}</Text></View>)}
 </View>;
}
function UpdateStages({stage,locale}){
 const phase=UpdatePresentation.phase(stage);
 return <View testID="ward-update-stages" style={{flexDirection:"row",alignItems:"stretch",gap:5}}>
   {["downloadStep","verifyStep","installStep"].map((key,i)=>{
      const done=i<phase,active=i===phase;
      return <View key={key} testID={"ward-update-stage-"+i} style={{flex:1,minWidth:0,borderWidth:1,borderRadius:8,borderColor:active?blue:border,backgroundColor:done?"#dcefe6":active?"#e2edf4":"white",padding:7,alignItems:"center",gap:3}}>
       <Text accessible={false} style={[base,{fontFamily:"SourceBold",fontSize:13,color:done?"#215b48":active?blue:"#526d7d"}]}>{done?"✓":String(i+1)}</Text>
       <Text style={[base,{fontSize:13,lineHeight:17,textAlign:"center",fontFamily:"SourceSemibold",color:done?"#215b48":ink}]}>{ulabel(key,locale)}</Text>
      </View>
   })}
 </View>;
}
function UpdateOffer({offer,locale,download,insideModal=false,cached=false}){
 const controller=useContext(UpdateContext);const transfer=controller?.transfer?.tag===offer?.tag?controller.transfer:null;
 const [notesOpen,setNotesOpen]=useState(false);
 useEffect(()=>setNotesOpen(false),[offer?.tag]);
 if(!offer)return null;
 const stage=transfer?.stage,progress=UpdatePresentation.progress(transfer);
 const problem=["network","storage","installerError","integrity"].includes(stage),working=["downloading","verifying","cancelling"].includes(stage);
 const support=UpdatePresentation.support(stage,transfer?.integrityReason);
 return <View testID="ward-update-offer" style={insideModal?{gap:10,width:"100%"}:[box,{gap:10,padding:12,borderColor:"#82a8bf",backgroundColor:"#f5faff"}]}>
  <View style={{flexDirection:"row",alignItems:"center",gap:8}}>
   <View accessible={false} importantForAccessibility="no-hide-descendants" style={{backgroundColor:"#e2edf4",borderRadius:10,padding:9}}><Glyph name="download" color={blue} size={22}/></View>
   <View style={{flex:1,minWidth:0,gap:2}}>
    <Text style={[base,{fontFamily:"SourceBold",fontSize:18,lineHeight:23}]}>{ulabel(cached?"cached":"available",locale)}</Text>
    <Text style={[base,{fontFamily:"SourceSemibold",fontSize:15}]}>{ulabel("newVersion",locale)} {offer.versionName} · {(offer.apk.size/1000000).toFixed(1)} MB</Text>
   </View>
  </View>
  <UpdateStages stage={stage} locale={locale}/>
  {working?<View testID="ward-update-transfer" style={{gap:8}}>
    <View style={{flexDirection:"row",alignItems:"center",gap:6}}><ActivityIndicator color={blue}/><Text accessibilityLiveRegion="polite" style={[base,{fontFamily:"SourceBold"}]}>{ulabel(stage,locale)}</Text></View>
    {stage==="downloading"&&(progress!==null?<>
      <Text testID="ward-update-progress-text" style={[base,{fontFamily:"SourceSemibold",color:blue}]}>{progress}% · {(transfer.received/1000000).toFixed(1)} / {(transfer.total/1000000).toFixed(1)} MB</Text>
      <View testID="ward-update-progress" accessibilityRole="progressbar" accessible accessibilityValue={{min:0,max:100,now:progress}} style={{height:8,borderRadius:4,backgroundColor:"#dbe4ea",overflow:"hidden"}}><View style={{height:8,width:progress+"%",backgroundColor:blue}}/></View>
    </>:<Text style={[base,{fontSize:14,color:"#526d7d"}]}>{ulabel("waitingProgress",locale)}</Text>)}
    <Action outline label={ulabel("cancel",locale)} disabled={stage==="cancelling"} onPress={controller.cancelDownload}/>
  </View>:stage==="permission"?<View style={{gap:8}}><Text accessibilityLiveRegion="polite" style={[base,{fontFamily:"SourceBold",color:"#215b48"}]}>{ulabel("ready",locale)}</Text><Text style={[base,{fontSize:14,lineHeight:20}]}>{ulabel("permissionHelp",locale)}</Text><Action label={ulabel("permission",locale)} onPress={controller.allowInstallation}/><Action outline label={ulabel("later",locale)} onPress={controller.discardDownload}/></View>:
  ["ready","installer"].includes(stage)?<View testID="ward-update-ready" style={{gap:8}}><Text accessibilityLiveRegion="polite" style={[base,{fontFamily:"SourceBold",color:"#215b48"}]}>{ulabel(stage,locale)}</Text><Action label={ulabel("install",locale)} onPress={controller.installReady}/><Action outline label={ulabel("later",locale)} onPress={controller.discardDownload}/></View>:
  problem?<View testID={stage==="integrity"?"ward-update-integrity":"ward-update-problem"} style={{gap:8}}>
    <View style={{borderRadius:8,padding:9,gap:5,backgroundColor:"#fcece5"}}>
      <Text accessibilityLiveRegion="polite" style={[base,{color:"#9c2c2c",fontFamily:"SourceBold"}]}>{ulabel(stage,locale)}</Text>
      {stage==="integrity"&&<Text style={[base,{fontSize:14,lineHeight:20}]}>{ulabel("integrity"+(transfer.integrityReason||"I0"),locale)}</Text>}
      {!!support&&<Text style={[base,{fontSize:13,color:"#9c2c2c",fontFamily:"SourceSemibold"}]}>{ulabel("reference",locale)} · {support}</Text>}
    </View>
    {stage==="integrity"?<Action outline label={ulabel("retryIntegrity",locale)} disabled={controller.checking} onPress={controller.retryIntegrity}/>:
     <Action label={ulabel(stage==="installerError"&&transfer?.verified?"retryInstall":"retryDownload",locale)} glyph="download" onPress={stage==="installerError"&&transfer?.verified?controller.installReady:()=>download(offer,locale)}/>}
    {["network","installerError"].includes(stage)&&<Action outline label={ulabel("browser",locale)} onPress={()=>controller.browserDownload(offer,locale)}/>}
  </View>:
  <View style={{gap:8}}>{stage==="cancelled"&&<Text accessibilityLiveRegion="polite" style={base}>{ulabel("cancelled",locale)}</Text>}
    <Action label={ulabel(stage==="cancelled"?"retryDownload":"download",locale)} glyph="download" onPress={()=>download(offer,locale)}/>
  </View>}
  <Text style={[base,{fontSize:13,lineHeight:18,color:"#526d7d"}]}>{ulabel("details",locale)}</Text>
  <Pressable testID="ward-update-release-notes" accessibilityRole="button" accessibilityLabel={ulabel("releaseNotes",locale)} accessibilityState={{expanded:notesOpen}} onPress={()=>setNotesOpen(v=>!v)} style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",minHeight:44,borderTopWidth:1,borderTopColor:border,gap:6,paddingTop:4}}>
    <Text style={[base,{fontFamily:"SourceSemibold",fontSize:15,color:blue}]}>{ulabel("releaseNotes",locale)}</Text><Glyph name={notesOpen?"chevron-down":"chevron-right"} size={18} color={blue}/>
  </Pressable>
  {notesOpen&&<NoteList notes={offer.notes} locale={locale}/>}
 </View>;
}
function DownloadCountPanel({locale}){
 const [count,setCount]=useState(()=>DownloadCount.parseCount(DownloadCount.snapshot)),[state,setState]=useState("loading"),[attempt,retry]=useState(0);
 useEffect(()=>{
  let live=true;
  if(process.env.NODE_ENV==="test"){setState("stale");return ()=>{live=false};}
  const read=()=>{try{
   const db=DB.openDatabaseSync("ward-update-preferences.db");
   db.execSync("CREATE TABLE IF NOT EXISTS prefs (id INTEGER PRIMARY KEY,data TEXT NOT NULL)");
   return {db,value:DownloadCount.parseCount(JSON.parse(db.getFirstSync("SELECT data FROM prefs WHERE id=2")?.data||"null"))};
  }catch{return {db:null,value:null};}};
  const stored=read(),db=stored.db,value=stored.value?DownloadCount.mergeCount(DownloadCount.snapshot,stored.value):DownloadCount.parseCount(DownloadCount.snapshot);
  if(value)setCount(value);
  if(!attempt&&DownloadCount.fresh(value)){setState("ready");return ()=>{live=false};}
  setState("loading");
  DownloadCount.fetchCount().then(result=>{
   if(!live)return;
   const merged=DownloadCount.mergeCount(value,result);
   if(merged){setCount(merged);try{db?.runSync("INSERT OR REPLACE INTO prefs (id,data) VALUES (2,?)",JSON.stringify(merged));}catch{}}
   setState(merged?.status==="ok"?"ready":"stale");
  }).catch(()=>{if(live)setState("stale");});
  return ()=>{live=false};
 },[attempt]);
 const labels=[
  ["Total app downloads","Kabuuang downloads ng app","Kinatibuk-ang app downloads","Kabuuan na downloads kan app"],
  ["All versions · Includes repeat downloads, not unique installs.","Lahat ng bersyon · Kasama ang paulit-ulit na download, hindi bilang ng natatanging install.","Tanang bersyon · Apil ang balik nga download, dili ihap sa lahi nga install.","Gabos na bersyon · Kaiba an paurout na download, bako an bilang nin install."],
  ["Last known count","Huling naitalang bilang","Kataposang ihap","Huring bilang"],
  ["Refresh","I-refresh","I-refresh","I-refresh"],
  ["Count unavailable","Hindi makuha ang bilang","Dili makuha ang ihap","Dai makua an bilang"],
  ["Checking downloads…","Tinitingnan ang downloads…","Gitan-aw ang downloads…","Hinihiling an downloads…"]
 ];
 const l=i=>labels[i][locale]||labels[i][0];
 return <View testID="ward-download-count" style={{gap:5,padding:10,borderWidth:1,borderColor:border,borderRadius:8,backgroundColor:"white"}}>
  <Text style={[base,{fontFamily:"SourceSemibold",fontSize:15}]}>{l(0)}</Text>
  <Text accessibilityLiveRegion="polite" style={[base,{fontFamily:"SourceBold",fontSize:22,color:blue}]}>{count?new Intl.NumberFormat().format(count.totalDownloads):state==="loading"?l(5):l(4)}</Text>
  {!!count&&state==="stale"&&<Text style={[base,{fontSize:13}]}>{l(2)}</Text>}
  <Text style={[base,{fontSize:13,lineHeight:19}]}>{l(1)}</Text>
  <Action outline label={l(3)} glyph="globe" disabled={state==="loading"} onPress={()=>retry(n=>n+1)}/>
 </View>;
}
function UpdatePanel({locale}){
 const updates=useContext(UpdateContext);
 if(!updates)return null;
 const {current,prefs,status,checking,check,showNotes,download,installedNotes}=updates;
 const message=status==="update"||status==="idle"?null:ulabel(status,locale);
 return <View testID="ward-update-settings" style={[box,{gap:10,padding:12,backgroundColor:"#f7fafb",borderColor:"#afc2ce"}]}>
   <Text style={[heading,{fontSize:20}]} accessibilityRole="header">{ulabel("title",locale)}</Text>
   <View style={{flexDirection:"row",flexWrap:"wrap",alignItems:"center",justifyContent:"space-between",gap:6,padding:10,borderRadius:8,borderWidth:1,borderColor:border,backgroundColor:"white"}}>
    <Text testID="ward-installed-version" style={[base,{fontFamily:"SourceBold",fontSize:17}]}>{ulabel("version",locale)} {current?.versionName||"—"}</Text>
    {!!current&&<Text style={[base,{fontSize:14,color:"#526d7d"}]}>{ulabel("build",locale)} {current.versionCode}</Text>}
   </View>
   <DownloadCountPanel locale={locale}/>
   <Action label={ulabel(checking?"checking":"check",locale)} glyph="globe" outline disabled={checking||!current||["downloading","verifying","cancelling","permission","ready","installer"].includes(updates.transfer?.stage)} onPress={()=>check(false)}/>
   {checking?<View style={row}><ActivityIndicator color={blue}/><Text style={base}>{ulabel("checking",locale)}</Text></View>:!!message&&<Text accessibilityLiveRegion="polite" style={[base,{fontSize:14,lineHeight:20,color:status==="none"?"#215b48":"#526d7d"}]}>{message}</Text>}
   {prefs.offer&&<UpdateOffer offer={prefs.offer} locale={locale} download={download} cached={status!=="update"}/>}
   {!!installedNotes&&<Action label={ulabel("notes",locale)} glyph="book-open" outline onPress={showNotes}/>}
 </View>;
}
function UpdateProvider({children,localeSource,advisoryAccepted,conducting,promptActive}){
 const current=UPDATE_RUNTIME;
 const installedNotes=UpdateCheck.validInstalledNotes(InstalledNotes,current);
 const [prefs,setPrefs]=useState(()=>loadUpdatePrefs(current));
 const prefsRef=useRef(prefs),inFlight=useRef(false),active=useRef(true);
 const [status,setStatus]=useState("idle"),[checking,setChecking]=useState(false);
 const [showInstalled,setShowInstalled]=useState(()=>!!installedNotes&&prefs.seenWhatsNewCode<current.versionCode);
 const [offerPending,setOfferPending]=useState(null),[showOffer,setShowOffer]=useState(false);
 const installer=NativeModules?.WardUpdateInstaller;
 const [transfer,setTransfer]=useState(null),transferRef=useRef(null),permissionReturn=useRef(false),installInFlight=useRef(false),conductingRef=useRef(conducting);
 conductingRef.current=conducting;
 const updateTransfer=next=>{transferRef.current=next;setTransfer(next);};
 const locale=localeSource?.ui||0;
 const writePrefs=next=>{prefsRef.current=next;setPrefs(next);saveUpdatePrefs(next);};
 const dismissInstalled=()=>{if(current)writePrefs({...prefsRef.current,seenWhatsNewCode:current.versionCode});setShowInstalled(false);};
 const check=async(automatic)=>{
  if(!current||inFlight.current)return;
  inFlight.current=true;setChecking(true);
  // Set attempt timestamp before the network request, including rate limits/offline.
  writePrefs({...prefsRef.current,lastAttemptAt:Date.now()});
  const result=await UpdateCheck.checkForUpdate({current,digestText:text=>Crypto.digestStringAsync(Crypto.CryptoDigestAlgorithm.SHA256,text)});
  if(!active.current){inFlight.current=false;return;}
  const applied=UpdateCheck.applyCheck(prefsRef.current,result,{automatic:false});
  writePrefs(applied.prefs);setStatus(result.status);setChecking(false);inFlight.current=false;
  // Only the existing verified updater result can request an OS update alert.
  if(result.status==="update")NativeModules?.WardNotifications?.notifyUpdate?.(result.offer.versionName,result.offer.versionCode)?.catch?.(()=>{});
  if(automatic&&result.status==="update"&&result.offer.versionCode>prefsRef.current.lastPromptedCode)setOfferPending(result.offer);
 };
 useEffect(()=>{
  active.current=true;
  // Actual native startup only; tests inject a fake transport on manual check.
  const timer=process.env.NODE_ENV==="test"||!current||!UpdateCheck.startupDue(prefsRef.current)?null:setTimeout(()=>check(true),1800);
  return ()=>{active.current=false;if(timer)clearTimeout(timer);};
 },[]);
 const allowNotice=advisoryAccepted&&!conducting&&!promptActive;
 useEffect(()=>{
  if(allowNotice&&!showInstalled&&offerPending&&!showOffer){
   // Mark this version as shown only when it can actually be displayed.
   writePrefs({...prefsRef.current,lastPromptedCode:offerPending.versionCode});
   setOfferPending(null);setShowOffer(true);
  }
 },[allowNotice,showInstalled,offerPending,showOffer]);
 const errorStage=error=>error?.code==="E_INTEGRITY"?"integrity":error?.code==="E_STORAGE"?"storage":error?.code==="E_CANCELLED"?"cancelled":error?.code==="E_INSTALLER"?"installerError":"network";
 const installReady=async()=>{
  const previous=transferRef.current;if(!previous?.verified||!installer||installInFlight.current||!["ready","permission","installer","installerError"].includes(previous.stage))return;
  if(conductingRef.current||AppState?.currentState==="background"){updateTransfer({...previous,stage:"ready"});return;}
  installInFlight.current=true;
  try{
   const result=await installer.requestInstall();
   if(result==="permission-required")updateTransfer({...previous,stage:"permission"});
   else if(result==="installer-opened"){updateTransfer({...previous,stage:"installer"});setShowOffer(false);}
   else updateTransfer({...previous,stage:"installerError"});
  }catch(e){const stage=errorStage(e);updateTransfer({...previous,stage,verified:stage==="installerError"&&previous.verified,integrityReason:UpdateDiagnostics.reason(e)});}finally{installInFlight.current=false;}
 };
 const download=async(offer,language)=>{
  const valid=UpdateCheck.validManifest(offer,current);
  if(!valid||Date.now()-prefsRef.current.cachedAt>UpdateCheck.CACHE_MAX_AGE_MS){await discardDownload();writePrefs({...prefsRef.current,offer:null,cachedAt:0});setStatus("invalid");await check(false);return;}
  if(transferRef.current&&["downloading","verifying","cancelling","permission","ready","installer"].includes(transferRef.current.stage))return;
  const next={tag:valid.tag,stage:"downloading",received:null,total:valid.apk.size,verified:false};
  if(!installer){updateTransfer({...next,stage:"installerError"});return;}
  updateTransfer(next);
  try{await installer.download(valid);if(transferRef.current?.stage==="cancelling"){await installer.discard();updateTransfer({...next,stage:"cancelled"});return;}
   updateTransfer({...next,received:next.total,stage:"ready",verified:true});
  }catch(e){updateTransfer({...next,stage:errorStage(e),integrityReason:UpdateDiagnostics.reason(e)});}
 };
 const cancelDownload=async()=>{
  const p=transferRef.current;if(!p||!installer)return;
  updateTransfer({...p,stage:"cancelling"});
  try{await installer.cancel();}catch{updateTransfer({...p,stage:"cancelled"});}
 };
 const discardDownload=async()=>{
  permissionReturn.current=false;
  if(installer)try{await installer.discard();}catch{}
  updateTransfer(null);setShowOffer(false);
 };
 const retryIntegrity=async()=>{
  if(transferRef.current?.stage!=="integrity"||inFlight.current)return;
  // Never reuse a rejected cache or offer. The user must explicitly choose
  // Update again only after an entirely fresh metadata verification.
  await discardDownload();
  writePrefs({...prefsRef.current,offer:null,cachedAt:0});
  setStatus("idle");
  await check(false);
 };
 const allowInstallation=async()=>{
  const p=transferRef.current;if(!p||p.stage!=="permission"||!installer)return;
  permissionReturn.current=true;
  try{await installer.openInstallPermission();}catch(e){permissionReturn.current=false;updateTransfer({...p,stage:errorStage(e)});}
 };
 const browserDownload=async(offer,language)=>{
  const valid=UpdateCheck.validManifest(offer,current);
  if(!valid||Date.now()-prefsRef.current.cachedAt>UpdateCheck.CACHE_MAX_AGE_MS||transferRef.current?.stage==="integrity")return;
  try{await Linking.openURL(valid.apk.url);setShowOffer(false);}catch{Alert.alert(ulabel("openFailed",language));}
 };
 useEffect(()=>{
  if(!installer||typeof NativeEventEmitter!=="function")return;
  const e=new NativeEventEmitter(installer);
  const sub=e.addListener("WardUpdateProgress",event=>{
    const p=transferRef.current;if(!p||!["downloading","verifying"].includes(p.stage))return;
    const next=UpdatePresentation.nextProgress(p,event);
    if(next)updateTransfer(next);
  });
  const appSub=AppState?.addEventListener?.("change",state=>{
    if(state==="active"&&permissionReturn.current){permissionReturn.current=false;installReady();}
  });
  return ()=>{sub.remove();appSub?.remove();};
 },[]);
 const ctx={current,prefs,status,checking,check,showNotes:()=>setShowInstalled(true),download,installedNotes,transfer,cancelDownload,discardDownload,allowInstallation,installReady,browserDownload,retryIntegrity};
 return <UpdateContext.Provider value={ctx}>
  {children}
  {allowNotice&&showInstalled&&installedNotes&&<Dialog testID="ward-whats-new-dialog" accessibilityLabel={ulabel("notes",locale)} close={dismissInstalled}>
    <Text style={heading}>{ulabel("notes",locale)}</Text>
    <Text style={[base,{fontFamily:"SourceSemibold",color:blue}]}>{ulabel("installed",locale)} · {current.versionName}</Text>
    <NoteList notes={installedNotes} locale={locale}/>
    <Action label={ulabel("close",locale)} glyph="x" iconOnly outline onPress={dismissInstalled}/>
  </Dialog>}
  {allowNotice&&!showInstalled&&showOffer&&prefs.offer&&<Dialog testID="ward-update-notice-dialog" accessibilityLabel={ulabel("available",locale)} close={()=>{if(!transferRef.current||!["downloading","verifying","cancelling"].includes(transferRef.current.stage))setShowOffer(false);}}>
    <UpdateOffer offer={prefs.offer} locale={locale} download={download} insideModal/>
    {!(transfer&&["downloading","verifying","cancelling","permission","ready","installer"].includes(transfer.stage))&&<Action label={ulabel("later",locale)} outline onPress={()=>setShowOffer(false)}/> }
  </Dialog>}
 </UpdateContext.Provider>;
}
function Lang({ value, label, onSelect }) {
  const scale=tabletScale(usePlannerDimensions());
  const [show, set] = useState(false),
    langs = ["English", "Tagalog", "Cebuano", "Bikol (Bicolano)"];
  return (
    <>
      <Pressable testID="ward-header-language" accessibilityLabel={label + " — " + langs[value]} accessibilityRole="button" accessibilityState={{expanded:show}} onPress={() => set(true)}
        style={({pressed})=>({width:dp(48,scale),minHeight:dp(48,scale),flexShrink:0,alignItems:"center",justifyContent:"center",borderRadius:8,opacity:pressed ? .72 : 1})}>
        <View accessible={false} importantForAccessibility="no-hide-descendants"><Glyph name="globe" size={dp(24,scale)} color="white"/></View>
      </Pressable>
      {show && (
        <Dialog close={() => set(false)} accessibilityLabel={label}>
          {langs.map((l, i) => (
            <Action
              key={i}
              label={l}
              outline={i !== value}
              selected={i===value}
              onPress={() => {
                onSelect(i);
                set(false);
              }}
            />
          ))}
          <Action label={["Cancel","Kanselahin","Kanselahon","Kanselahon"][value]||"Cancel"} outline onPress={()=>set(false)}/>
        </Dialog>
      )}
    </>
  );
}
function Glyph({ name, size = 18, color }) {
  const night = useContext(Night),theme=useContext(ThemeContext);
  return (
    <SvgXml
      width={size}
      height={size}
      xml={symbols[name]}
      color={theme.paint?appearanceColor(color||blue):color || (night ? "white" : blue)}
    />
  );
}
const icon = (name) =>
  Object.assign((props) => <Glyph {...props} name={name} />, { glyph: name });
function Input(p) { return p.list==='members'?<MemberNameInput {...p}/>:<BasicInput {...p}/>; }
function BasicInput(p) {
  const scale=tabletScale(usePlannerDimensions());
  const [, focus] = useState(false);
  const submitDirectory=useContext(Submit);
  const inputRef=useRef(null);
  const revealTimer=useRef(null),latestSearchProps=useRef(p);
  latestSearchProps.current=p;
  const revealFocusedSearch=()=>{
    clearTimeout(revealTimer.current);
    revealTimer.current=setTimeout(()=>{
      if(!inputRef.current?.isFocused?.())return;
      const inner=root?.getInnerViewNode?.();
      if(inner!=null)inputRef.current?.measureLayout?.(inner,(_x,y)=>root?.scrollTo({y:Math.max(0,y-64),animated:true}),()=>{});
    },180);
  };
  // Android Back can hide the IME while leaving the search input focused.
  // When a picker changes the edition and the same input is tapped again,
  // onFocus need not fire a second time. Reveal on actual keyboard show too.
  useEffect(()=>{
    if(p.type!=="search")return;
    const subscription=Keyboard?.addListener?.("keyboardDidShow",()=>{
      if(inputRef.current?.isFocused?.()){
        focus(true);
        latestSearchProps.current.onFocus?.();
        revealFocusedSearch();
      }
    });
    return()=>{subscription?.remove();clearTimeout(revealTimer.current)};
  },[p.type]);
  const revealSearch=()=>{
    focus(true);
    p.onFocus?.();
    if(p.type==="search")revealFocusedSearch();
  };
  const change = (value, checked) =>
    p.onChange?.({
      target: { value, checked, setCustomValidity() {}, reportValidity() {} },
    });
  if (p.type === "checkbox")
    return (
      <Switch accessibilityLabel={p["aria-label"] || p.caption} value={!!p.checked} trackColor={{false:"#c5d2da", true:"#83aabf"}} thumbColor={p.checked ? blue : "#f4f7fa"} onValueChange={(v) => change(String(v), v)} />
    );
  if (p.type === "file")
    return (
      <Action
        label="Restore backup"
        onPress={async () => {
          try {
            const r = await Pick.getDocumentAsync({
              copyToCacheDirectory: true,
            });
            if (!r.canceled) {
              const uri = r.assets[0].uri;
              await p.onChange({
                target: { files: [{ text: () => FS.readAsStringAsync(uri) }] },
              });
            }
          } catch (e) {
            onError(e);
          }
        }}
      />
    );
  if (["date", "time"].includes(p.type))
    return (
      <Action
        outline
        label={p.value || p.type}
        onPress={() => {
          const d = new Date(
            p.type === "date"
              ? p.value + "T12:00:00"
              : "2000-01-01T" + p.value + ":00",
          );
          DateTimePickerAndroid.open({
            value: isNaN(+d) ? new Date() : d,
            mode: p.type,
            onChange: (event, x) => {
              if (event.type === "set")
                change(
                  new Date(+x - x.getTimezoneOffset() * 60000)
                    .toISOString()
                    .slice(...(p.type === "date" ? [0, 10] : [11, 16])),
                );
            },
          });
        }}
      />
    );
  const area = p.tag === "textarea",
    num = p.type === "number" || p.inputMode === "numeric";
  return (
    <View style={{ flexGrow: 1, flexShrink: 1, minWidth: 100, gap: 4 }}>
      <TextInput
        ref={inputRef}
        accessibilityLabel={p["aria-label"] || p.caption || p.placeholder}
        placeholder={p.placeholder}
        placeholderTextColor="#526b7c"
        value={String(p.value ?? "")}
        maxLength={p.maxLength}
        multiline={area}
        disableFullscreenUI={true}
        editable={!p.readOnly}
        onFocus={revealSearch}
        onBlur={() => {setTimeout(() => focus(false), 180);p.onBlur?.()}}
        onSubmitEditing={p["data-directory-input"]?()=>submitDirectory?.({preventDefault(){}}):undefined}
        onChangeText={(v) => change(num ? v.replace(/[^0-9]/g, "") : v)}
        keyboardType={num ? "numeric" : "default"}
        autoCorrect={p.type === "search" ? false : undefined}
        returnKeyType={p.type === "search" ? "search" : "done"}
        style={[
          base,
          box,
          {
            padding: 10,
            minHeight: dp(area ? 104 : 48,scale),
            fontSize:dp(16,scale),
            textAlignVertical: area ? "top" : "center",
            borderRadius: 8,
          },
        ]}
      />

    </View>
  );
}
function Details({ p, items }) {
  const id = useContext(Record),
    advanced = p.className === "advanced";
  const [open, set] = useState(false);
  useEffect(() => {
    if (advanced) {
      expand.set(id, () => set(true));
      return () => expand.delete(id);
    }
  }, [id, advanced]);
  return (
    <Record.Provider value={p.itemId || id}>
      <View style={[box, { padding: 12 }]}>
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={textOf(items[0])}
          accessibilityState={{ expanded: open }}
          onPress={() => set(!open)}
          style={[row, { flexWrap: "nowrap", minHeight: 48 }]}
        >
          <Glyph name={open ? "chevron-down" : "chevron-right"} />
          {items[0]}
        </Pressable>
        {open && items.slice(1)}
      </View>
    </Record.Provider>
  );
}
const textOf = (v) =>
  Array.isArray(v)
    ? v.map(textOf).join("")
    : React.isValidElement(v)
      ? textOf(v.props.children)
      : typeof v === "string" || typeof v === "number"
        ? String(v)
        : "";
const children = (v) => React.Children.toArray(v).filter((i) => i !== "");
// DOM inline content must not be translated into separate vertical native
// Views. Adjacent raw fragments become one Text and inline emphasis stays
// nested in it, keeping counters, labels, dates and names readable.
const INLINE = new Set(["span","strong","b","em","small","i"]);
function inlineTextOnly(x) {
  if (typeof x === "string" || typeof x === "number") return true;
  return React.isValidElement(x) && x.type === Host &&
    INLINE.has(x.props.tag) && !["editions","draft","ready"].includes(x.props.className) &&
    !String(x.props.className||"").startsWith("tone") &&
    children(x.props.children).every(inlineTextOnly);
}
function inlineParts(items, style) {
  return items.map((x,i) => {
    if (!React.isValidElement(x)) return x;
    const tag=x.props.tag;
    const nested=tag==="strong" || tag==="b" ? {fontWeight:"700"} :
      tag==="em" ? {fontStyle:"italic"} :
      tag==="small" ? {fontSize:Math.max(13,(style.fontSize||16)-2)} : {};
    return <Text key={x.key??i} style={nativeTextStyle({...style,...nested})}>{inlineParts(children(x.props.children), {...style,...nested})}</Text>;
  });
}
function mix(items, style, parent, extra = {}) {
  const output=[];
  let raw=[];
  const flush=()=>{if(raw.length){const group=raw;raw=[];
    output.push(<Text key={"text-"+output.length} style={nativeTextStyle(style)}>{inlineParts(group,style)}</Text>);
  }};
  for(const x of items){
    if(!React.isValidElement(x)){raw.push(x);continue;}
    // Inline siblings are kept together only with surrounding text. Standalone
    // spans in bars/summary can still occupy deliberate layout slots.
    if(raw.length && inlineTextOnly(x)){raw.push(x);continue;}
    flush();
    output.push(x.type===Host?React.cloneElement(x,{key:x.key??output.length,parent,...extra}):
      x.type.glyph?React.cloneElement(x,{key:x.key??output.length,color:style.color}):x);
  }
  flush();
  return output;
}
// Native-only navigation shell. The original planner still owns route
// callbacks and language state; the compact menu merely exposes them.
function Header({items,activeIndex,bottomNav=false,menuLabel="Navigation menu",navLabel="Go to",closeLabel="Close menu"}) {
  const [brand,nav,tools]=items;
  const {width,height,fontScale=1}=usePlannerDimensions();
  const insets=useSafeAreaInsets?.()||{top:0,bottom:0};
  const [headerHeight,setHeaderHeight]=useState(56);
  const menuTop=Math.min(Math.max(0,height-145),Math.ceil((insets.top||0)+Math.max(headerHeight,56)+4));
  const [open,setOpen]=useState(false);
  const entries=children(nav?.props?.children),toolEntries=children(tools?.props?.children);
  const settings=toolEntries[1], options=settings?[...entries.slice(0,3),settings,...entries.slice(3)]:entries;
  const txt={...base,color:"white"};
  const current=Number.isInteger(activeIndex)?activeIndex:entries.findIndex(a=>a?.props?.className==="on");
  const menuIcon='<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round"><path d="M3 5h18M3 12h18M3 19h18"/></svg>';
  const hamburger=<Pressable testID="ward-menu-toggle" accessibilityRole="button" accessibilityLabel={menuLabel} accessibilityState={{expanded:open}} onPress={()=>setOpen(true)}
    style={({pressed})=>({width:48,minHeight:48,flexShrink:0,alignItems:"center",justifyContent:"center",borderRadius:8,opacity:pressed ? 0.72 : 1})}>
    <SvgXml width={25} height={25} xml={menuIcon}/>
  </Pressable>;
  const languageControl=<View testID="ward-header-language-only" style={{flexDirection:"row",alignItems:"center",flexShrink:0}}>{toolEntries[0]}</View>;
  const close=()=>setOpen(false);
  const choose=entry=>{close();try{Promise.resolve(entry?.props?.onClick?.({stopPropagation(){}})).catch(onError)}catch(error){onError(error)}};
  return <View testID="ward-native-header" onLayout={({nativeEvent:{layout}})=>setHeaderHeight(old=>Math.abs(old-layout.height)>1?layout.height:old)} style={{backgroundColor:navy,paddingHorizontal:width<360?8:12,paddingVertical:4,gap:2}}>
    <View testID="ward-native-header-top" style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:4,minHeight:48}}>
      <View style={{flex:1,minWidth:0,flexShrink:1}}>{brand}</View>
      {bottomNav&&<NotificationBell/>}
      {languageControl}
      {!bottomNav&&hamburger}
    </View>
    {!bottomNav&&open&&<Modal testID="ward-native-menu-modal" visible transparent animationType="none" onRequestClose={close} accessibilityLabel={navLabel}>
      <View style={{flex:1,backgroundColor:"#102c4577"}}>
        <Pressable accessibilityRole="button" accessibilityLabel={closeLabel} onPress={close} style={{position:"absolute",left:0,right:0,top:0,bottom:0}} />
        <View testID="ward-native-menu-panel" accessibilityViewIsModal style={{alignSelf:"flex-end",marginTop:menuTop,marginRight:12,width:Math.min(310,width-24),maxHeight:Math.max(120,height-menuTop-(insets.bottom||0)-12),backgroundColor:"white",borderWidth:1,borderColor:border,borderRadius:14,padding:10,shadowColor:"#102c45",shadowOpacity:.13,shadowRadius:8,elevation:5}}>
          <ScrollView style={{flexGrow:0}} contentContainerStyle={{gap:4}} keyboardShouldPersistTaps="handled">
            <Text style={[base,{color:"#526b7d",fontFamily:"SourceSemibold",fontSize:14,paddingHorizontal:7,paddingVertical:4}]}>{navLabel}</Text>
            {options.map((entry,i)=>{
              const active=current===i,label=entry?.props?.["aria-label"]||textOf(children(entry?.props?.children)).trim();
              return <View key={i} style={i===3?{borderTopWidth:1,borderTopColor:"#d8e2e8",marginTop:5,paddingTop:5}:undefined}>
                <Pressable testID={"ward-menu-option-"+i} accessibilityRole="button" accessibilityLabel={label} accessibilityState={{selected:active}} onPress={()=>choose(entry)}
                  style={({pressed})=>({minHeight:48,flexDirection:"row",alignItems:"center",paddingHorizontal:9,paddingVertical:8,gap:9,borderRadius:10,backgroundColor:active?"#dceaf1":pressed?"#edf3f7":"white"})}>
                  <View style={{width:4,minHeight:25,borderRadius:3,backgroundColor:active?"#195176":"transparent"}}/>
                  <Text style={[base,{flex:1,minWidth:0,fontSize:17,lineHeight:23,color:ink,fontFamily:active?"SourceBold":"Source"}]}>{label}</Text>
                  {active&&<Glyph name="check" size={20} color={blue}/>}
                </Pressable>
              </View>
            })}
          </ScrollView>
        </View>
      </View>
    </Modal>}
  </View>;
}
function FooterGlyph({name,color=blue,size=21}){
  const paths=name==="mail"?'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 6 10 7 10-7"/>':'<path d="m8 6-6 6 6 6M16 6l6 6-6 6M14 4l-4 16"/>';
  const github='<path d="M12 .297a12 12 0 0 0-3.79 23.39c.6.11.82-.26.82-.58v-2.24c-3.34.73-4.04-1.42-4.04-1.42-.55-1.39-1.33-1.76-1.33-1.76-1.09-.75.08-.73.08-.73 1.2.08 1.84 1.23 1.84 1.23 1.07 1.83 2.81 1.3 3.49.99.11-.78.42-1.3.76-1.6-2.67-.3-5.47-1.33-5.47-5.93 0-1.31.47-2.39 1.24-3.23-.12-.31-.54-1.52.12-3.17 0 0 1.01-.32 3.3 1.23a11.52 11.52 0 0 1 6 0c2.29-1.55 3.3-1.23 3.3-1.23.66 1.65.24 2.86.12 3.17.77.84 1.24 1.92 1.24 3.23 0 4.61-2.81 5.62-5.49 5.92.43.37.82 1.1.82 2.22v3.3c0 .32.22.7.83.58A12 12 0 0 0 12 .297Z"/>';
  const xml=name==="github"?'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="'+color+'">'+github+'</svg>':'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="'+color+'" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">'+paths+'</svg>';
  return <View accessible={false} importantForAccessibility="no-hide-descendants"><SvgXml width={size} height={size} xml={xml}/></View>
}
function NativeFooter({items,feedbackLabel="Questions or suggestions?"}){
  const {width}=usePlannerDimensions(),night=useContext(Night);
  const contact=items.find(x=>x?.props?.className==="planner-footer-contact"),parts=children(contact?.props?.children);
  const originalPrivacy=textOf(parts[0]);
  const privacy=originalPrivacy==="Stored on this device · Unofficial planning tool"?"Stored locally · Unofficial app":originalPrivacy;
  const credit=textOf(parts[1]),mail=children(parts[2]?.props?.children).find(x=>x?.props?.href?.startsWith("mailto:"));
  const repository=parts.find(x=>x?.props?.href?.startsWith("https://github.com/"));
  const color=night?"#f4f7fa":ink,muted=night?"#c4d4df":"#526b7d",edge=night?"#3e5a70":border,pill=night?"#2a4154":"#e9f1f5";
  const activate=item=>()=>Promise.resolve(link(item.props)).catch(onError);
  const iconStyle=({pressed})=>({width:48,height:48,borderRadius:10,borderWidth:1,borderColor:edge,backgroundColor:pill,alignItems:"center",justifyContent:"center",opacity:pressed ? 0.72 : 1});
  return <View testID="ward-native-footer" style={{width:"100%",paddingHorizontal:width<=360?12:16,marginTop:16,paddingBottom:6}}>
    <View testID="ward-native-footer-card" style={{width:"100%",maxWidth:540,alignSelf:"center",borderWidth:1,borderColor:edge,borderRadius:14,backgroundColor:night?"#192f42":"white",padding:10,gap:7,alignItems:"center"}}>
      <Text testID="ward-footer-privacy" style={[base,{fontFamily:"SourceSemibold",fontSize:13,lineHeight:18,color:muted,textAlign:"center"}]}>{privacy}</Text>
      <Text testID="ward-footer-credit" style={[base,{fontFamily:"SourceBold",fontSize:15,lineHeight:22,color,textAlign:"center"}]}>{credit}</Text>
      <View testID="ward-footer-icons" style={{flexDirection:"row",alignItems:"center",justifyContent:"center",gap:10,flexWrap:"wrap"}}>
        {mail&&<Pressable testID="ward-footer-email" accessibilityRole="link" accessibilityLabel={"Email "+textOf(mail)} accessibilityHint={feedbackLabel} onPress={activate(mail)} style={iconStyle}>
          <FooterGlyph name="mail" color={night?gold:blue}/>
        </Pressable>}
        {repository&&<Pressable testID="ward-footer-github" accessibilityRole="link" accessibilityLabel={textOf(repository)} onPress={activate(repository)} style={iconStyle}>
          <FooterGlyph name="github" color={night?gold:blue}/>
        </Pressable>}
      </View>
    </View>
  </View>;
}
// Approved original-artwork cutout: the pale western 800 source pixels are
// omitted; the 1372×778 derivative adds a small approved watercolor leaf canopy above the complete painted height and
// exact mountain/chapel skyline. The card owns the only outer clipping.
const HERO_FOCUS_WIDTH=1372,HERO_SOURCE_HEIGHT=778;
function Hero({ items }) {
  const {width,height,fontScale=1}=usePlannerDimensions(),
    wideCta=width>=1000||(width>=768&&width>height),
    stacked=true; // Keep Create Program directly under the intro on every orientation.
  const cta=wideCta&&React.isValidElement(items[3])?React.cloneElement(items[3],{"data-native-wide-cta":true}):items[3];
  const theme=useContext(ThemeContext);
  if(theme.paint)return <View testID="ward-home-hero" style={{width:"100%",borderRadius:18,overflow:"hidden",backgroundColor:appearancePalette.hero}}>
    <View testID="ward-hero-copy" style={{width:"100%",paddingHorizontal:20,paddingTop:20,paddingBottom:16,alignItems:"flex-start",gap:8}}>
      <View style={row}><Glyph name="calendar-days" size={16} color={appearancePalette.gold}/><Text style={[base,{fontFamily:"SourceBold",color:appearancePalette.gold,letterSpacing:.7,fontSize:11}]}>{textOf(items[0]).toUpperCase()}</Text></View>
      <Text accessibilityRole="header" style={[heading,{width:"100%",fontSize:stacked?31:33,letterSpacing:-1.65,lineHeight:stacked?44:46,marginTop:4}]}>{textOf(items[1])}</Text>
      <Text style={[base,{width:"100%",lineHeight:22,color:appearancePalette.muted,marginBottom:5}]}>{textOf(items[2])}</Text>
      {cta&&<TourTarget target="new">{cta}</TourTarget>}
    </View>
    <View testID="ward-hero-dark-artwork" accessible={false} accessibilityElementsHidden importantForAccessibility="no-hide-descendants"
      style={{width:"100%",alignSelf:"stretch",aspectRatio:1372/778,flexShrink:0,overflow:"hidden"}}>
      <SvgXml xml={require("./theme-landscape-dark.cjs").replace(/<title>[\s\S]*?<\/title>/,"")} width="100%" height="100%"/>
    </View>
  </View>;
  return <View testID="ward-home-hero" style={{
    width:"100%",borderRadius:18,overflow:"hidden",backgroundColor:"#fff6e7",
    flexDirection:"column",alignItems:"stretch",
  }}>
    <View testID="ward-hero-copy" style={{
      width:"100%",paddingHorizontal:20,paddingTop:stacked?20:24,
      paddingBottom:stacked?16:20,minWidth:0,
      flexDirection:stacked?"column":"row",alignItems:stacked?"flex-start":"center",
      gap:stacked?16:18,
    }}>
      <View testID="ward-hero-text" style={{flex:stacked?undefined:1,width:stacked?"100%":undefined,minWidth:0}}>
        <View style={row}>
          <Glyph name="calendar-days" size={16} color="#896523"/>
          <Text style={[base,{fontFamily:"SourceBold",color:"#896523",letterSpacing:.7,fontSize:11}]}>
            {textOf(items[0]).toUpperCase()}
          </Text>
        </View>
        <Text accessibilityRole="header" style={[heading,{
          width:"100%",fontSize:stacked?31:33,letterSpacing:-1.65,
          lineHeight:stacked?44:46,marginTop:13,marginBottom:8,
        }]}>
          {textOf(items[1])}
        </Text>
        <Text style={[base,{width:"100%",lineHeight:22,color:"#496073"}]}>
          {textOf(items[2])}
        </Text>
      </View>
      {cta&&<View testID="ward-hero-action" style={{alignSelf:stacked?"flex-start":"center",maxWidth:stacked?"100%":"38%",flexShrink:0}}>
        <TourTarget target="new">{cta}</TourTarget>
      </View>}
    </View>
    <View testID="ward-hero-artwork" accessible={false}
      accessibilityElementsHidden importantForAccessibility="no-hide-descendants"
      style={{
        width:"100%",aspectRatio:HERO_FOCUS_WIDTH/HERO_SOURCE_HEIGHT,
        flexShrink:0,alignSelf:"stretch",
      }}>
      <Image testID="ward-hero-original-artwork" accessible={false}
        source={require("./valley-ridge.webp")} resizeMode="contain"
        style={{width:"100%",height:"100%"}}
      />
    </View>
  </View>;
}
function Tiles({ items }) {
  const dims=usePlannerDimensions(),{width:w,fontScale}=dims,scale=tabletScale(dims),
    cols = fontScale > 1.45 && w < 450 ? 1 : w > 1000 ? 5 : w >= 720 ? 3 : 2;
  const [width, set] = useState(w - (w <= 360 ? 20 : 28));
  return (
    <View
      onLayout={(e) => set(e.nativeEvent.layout.width)}
      style={[row, { gap: dp(12,scale), alignItems: "stretch" }]}
    >
      {items.map((x, i) => {
        const a = children(x.props.children),
          wide = cols === 2 && items.length % 2 === 1 && i === items.length - 1;
        return (
          <Pressable
            key={i}
            accessibilityRole="button"
            accessibilityLabel={textOf(a[1])}
            onPress={x.props.onClick}
            style={({pressed})=>[
              pressed && {opacity:0.82},
              box,
              {
                width: wide
                  ? "100%"
                  : Math.floor((width - dp(12,scale) * (cols - 1)) / cols),
                minHeight: dp(wide ? 92 : 104,scale),
                padding: dp(w <= 360 ? 12 : 14,scale),
                flexDirection: wide ? "row" : "column",
                alignItems: wide ? "center" : "flex-start",
                gap: dp(13,scale),
              },
            ]}
          >
            <View style={scale>1?{transform:[{scale}]}:undefined}>{a[0]}</View>
            <Text style={[base, { fontSize:dp(16,scale),fontFamily: "SourceSemibold", letterSpacing: -0.3 }]}>
              {textOf(a[1])}
            </Text>
            <View style={{ position: "absolute", top: 15, right: 12 }}>
              <Glyph name="chevron-right" size={16} color="#8498a8" />
            </View>
          </Pressable>
        );
      })}
    </View>
  );
}
function Picker({
  children: options,
  selectedValue,
  onValueChange,
  enabled = true,
  accessibilityLabel,
  testID,
  hideTitle = false,
  compact = false,
  framed = false,
  cancelLabel = "Cancel",
}) {
  const [open, set] = useState(false);
  const theme=useContext(ThemeContext),night=useContext(Night);
  const palette=DesignContrast.palette(night||theme.paint);
  const list = React.Children.toArray(options).map((item) => item.props);
  const current = list.find((item) => item.value === selectedValue) || list[0];
  return (
    <>
      <Pressable
        disabled={!enabled}
        testID={testID}
        accessibilityRole="button"
        accessibilityState={{expanded:open,disabled:!enabled}}
        accessibilityLabel={[accessibilityLabel, current?.label]
          .filter(Boolean)
          .join(" · ")}
        onPress={() => set(true)}
        style={[
          row,
          {
            flexWrap: "nowrap",
            justifyContent: "space-between",
            minHeight: 48,
            padding: 10,
          },
          compact&&{width:"100%",flexGrow:1,minWidth:0,minHeight:50,paddingHorizontal:6,paddingVertical:7,gap:3},
          framed&&{width:"100%",minWidth:0,minHeight:52,paddingHorizontal:14,paddingVertical:10,
            borderWidth:2,borderColor:palette.controlBorder,borderRadius:10,backgroundColor:palette.control},
        ]}
      >
        <Text style={[base,compact&&{fontFamily:"SourceSemibold",textAlign:"center",flex:1,lineHeight:20}]}>{compact&&current?.displayLabel?current.displayLabel:current?.label}</Text>
        <Glyph name="chevron-down" size={compact?15:18} color={framed?palette.link:blue} />
      </Pressable>
      {open && (
        <Dialog close={() => set(false)} accessibilityLabel={hideTitle?accessibilityLabel:undefined} testID={hideTitle?"ward-live-language-dialog":undefined}>
          {!hideTitle && !!accessibilityLabel && (
            <Text style={heading}>{accessibilityLabel}</Text>
          )}
          {list.map((item, i) => (
            <Action
              key={i}
              disabled={item.enabled === false}
              outline={item.value !== selectedValue}
              selected={hideTitle?item.value===selectedValue:undefined}
              label={item.label}
              onPress={() => {
                set(false);
                onValueChange(item.value);
              }}
            />
          ))}
          <Action label={cancelLabel} outline onPress={() => set(false)} />
        </Dialog>
      )}
    </>
  );
}
Picker.Item = () => null;
// Explicit responsive action rows keep all controls aligned; no orphaned
// Conduct button or percentage-basis Yoga wrapping. A measured first row
// gives the full-width second action the same natural height.
function WorkspaceToolbar({items,txt}) {
  const {fontScale=1}=usePlannerDimensions();
  const nav=children(items[0]?.props?.children),tabs=children(items[1]?.props?.children);
  return <View testID="ward-workspace-toolbar" style={{width:"100%",gap:12}}>
    <View testID="ward-workspace-top" style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:8}}>
      <View style={{flex:1,minWidth:0}}>{mix(nav.slice(0,1),txt,"workspace-back")}</View>
      <View style={{flexShrink:0,maxWidth:"70%"}}>{mix(nav.slice(1,2),txt,"workspace-conduct")}</View>
    </View>
    <View testID="ward-workspace-tabs" style={{width:"100%",flexDirection:"row",backgroundColor:"#e9f1f5",borderWidth:1,borderColor:border,borderRadius:11,padding:3,gap:3,alignItems:"stretch"}}>
      {tabs.map((item,i)=><View key={i} testID="ward-workspace-tab-slot" style={{flex:1,minWidth:0,minHeight:fontScale>1.25?56:48}}>{mix([item],txt,"workspace-tab")}</View>)}
    </View>
  </View>;
}
function PreviewControls({items,txt}) {
  const tabs=children(items[0]?.props?.children);
  return <View testID="ward-preview-controls" style={{width:"100%",gap:8}}>
    <View testID="ward-preview-format-tabs" style={{flexDirection:"row",alignItems:"stretch",gap:5,width:"100%"}}>
      {tabs.map((item,i)=><View key={i} testID="ward-preview-format-slot" style={{flex:1,minWidth:0}}>{mix([item],txt,"preview-format")}</View>)}
    </View>
    {items.length>1&&<View style={{alignSelf:"flex-start",maxWidth:"100%"}}>{mix(items.slice(1),txt,"preview-language")}</View>}
  </View>;
}
// All six controls are relevant to every printable output (Script, Agenda,
// Handout). Keep them outside the actual paper article/print markup.

// Display the same native handout tree (no raster/export, no data mutations).
// Freeze its measured page size at open; fit against the actual modal viewport.
// Pinch/pan and explicit zoom controls share the same bounded geometry.
function HandoutPreview({children:paper,t}){
 const [size,setSize]=useState(null),[page,setPage]=useState(null),[canvas,setCanvas]=useState({width:0,height:0});
 const [pose,setPose]=useState({zoom:1,x:0,y:0});const poseRef=useRef(pose),gesture=useRef(null),touch=useRef(null),lastTap=useRef(null);
 const updatePose=next=>{poseRef.current=next;setPose(next)};
 const open=()=>{if(!size?.width||!size?.height)return;lastTap.current=null;gesture.current=null;setCanvas({width:0,height:0});updatePose({zoom:1,x:0,y:0});setPage({...size});};
 const close=()=>{gesture.current=null;lastTap.current=null;setPage(null);updatePose({zoom:1,x:0,y:0});};
 const point=e=>HandoutGeometry.point(e?.nativeEvent?.touches?.[0]||e?.nativeEvent?.changedTouches?.[0]||e?.nativeEvent);
 const start=e=>{touch.current={point:point(e),moved:(e.nativeEvent?.touches?.length||1)!==1};};
 const move=e=>{if(touch.current&&HandoutGeometry.distance(touch.current.point,point(e))>12)touch.current.moved=true;};
 const end=e=>{const s=touch.current;touch.current=null;if(!s||s.moved||!s.point||HandoutGeometry.distance(s.point,point(e))>12){lastTap.current=null;return;}const tap={time:Date.now(),point:s.point};if(HandoutGeometry.doubleTap(lastTap.current,tap)){lastTap.current=null;open();}else lastTap.current=tap;};
 const fit=HandoutGeometry.fit(page,canvas);
 const setZoom=zoom=>updatePose(HandoutGeometry.clampPose({...poseRef.current,zoom},page,canvas));
 const gesturePoints=e=>(e.nativeEvent?.touches||[]).map(HandoutGeometry.point).filter(Boolean);
 const begin=e=>{const points=gesturePoints(e);gesture.current={count:points.length,start:points,pose:{...poseRef.current}};};
 const pan=e=>{const pts=gesturePoints(e),g=gesture.current;if(!g||!pts.length||g.count!==pts.length){begin(e);return;}
  if(pts.length>=2){const oldDist=HandoutGeometry.distance(g.start[0],g.start[1]),newDist=HandoutGeometry.distance(pts[0],pts[1]);if(oldDist>1){const before=HandoutGeometry.mid(g.start[0],g.start[1]),after=HandoutGeometry.mid(pts[0],pts[1]);updatePose(HandoutGeometry.clampPose({zoom:g.pose.zoom*newDist/oldDist,x:g.pose.x+after.x-before.x,y:g.pose.y+after.y-before.y},page,canvas));}}
  else if(g.start[0]&&poseRef.current.zoom>1)updatePose(HandoutGeometry.clampPose({...g.pose,x:g.pose.x+pts[0].x-g.start[0].x,y:g.pose.y+pts[0].y-g.start[0].y},page,canvas));
 };
 const landscapeBox=layout=>{const v={width:layout.width,height:layout.height};if(v.width!==canvas.width||v.height!==canvas.height){setCanvas(v);updatePose(HandoutGeometry.clampPose(poseRef.current,page,v));}};
 const fitLabel=t("Fit|Kasya|Ipasibo"),closeLabel=t("Close|Isara|Sirad-i");
 return <View style={{gap:6}}>
   <Action label={t("Fullscreen program|Buong screen na programa|Tibuok screen nga programa")} glyph="maximize" outline disabled={!size} onPress={open}/>
   <Text style={[base,{fontSize:13,lineHeight:18,color:"#526d7d",textAlign:"center"}]}>{t("Double-tap the program to enlarge.|I-double tap ang programa para palakihin.|Dobleha ang tap sa programa aron padak-on.")}</Text>
   <View testID="ward-handout-paper" collapsable={false} onLayout={e=>{const {width,height}=e.nativeEvent.layout;if(width>0&&height>0)setSize(old=>old?.width===width&&old?.height===height?old:{width,height});}} onTouchStart={start} onTouchMove={move} onTouchEnd={end} onTouchCancel={()=>{touch.current=null;lastTap.current=null;}}>
    {paper}
   </View>
   {!!page&&<Modal testID="ward-handout-fullscreen" visible animationType="none" transparent={false} onRequestClose={close}>
    <NativeSafeAreaView style={{flex:1,backgroundColor:"#142336"}} accessibilityViewIsModal>
      <View style={{paddingHorizontal:10,paddingTop:8,paddingBottom:5,gap:6,backgroundColor:"#153650"}}>
       <View style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:8}}>
        <Text accessibilityRole="header" style={[base,{color:"white",fontFamily:"SourceBold",fontSize:18}]}>{t("Program|Programa|Programa")}</Text>
        <Action label={closeLabel} glyph="x" iconOnly outline onPress={close}/>
       </View>
       <View style={{flexDirection:"row",flexWrap:"wrap",alignItems:"center",justifyContent:"center",gap:6}}>
        <Pressable accessibilityRole="button" accessibilityLabel={t("Zoom out|Liitan|Gamay")} disabled={pose.zoom<=1} onPress={()=>setZoom(pose.zoom/1.30)} style={{borderRadius:8,minHeight:44,minWidth:44,justifyContent:"center",alignItems:"center",backgroundColor:pose.zoom<=1?"#31516a":"white"}}><Text style={[base,{fontSize:22,color:pose.zoom<=1?"white":navy}]}>−</Text></Pressable>
        <Pressable accessibilityRole="button" accessibilityLabel={fitLabel} onPress={()=>updatePose({zoom:1,x:0,y:0})} style={{borderRadius:8,minHeight:44,minWidth:76,paddingHorizontal:10,justifyContent:"center",alignItems:"center",backgroundColor:"white"}}><Text style={[base,{fontFamily:"SourceSemibold",color:navy}]}>{fitLabel} · {Math.round(pose.zoom*100)}%</Text></Pressable>
        <Pressable accessibilityRole="button" accessibilityLabel={t("Zoom in|Palakihin|Dako")} disabled={pose.zoom>=HandoutGeometry.MAX_ZOOM} onPress={()=>setZoom(pose.zoom*1.30)} style={{borderRadius:8,minHeight:44,minWidth:44,justifyContent:"center",alignItems:"center",backgroundColor:pose.zoom>=HandoutGeometry.MAX_ZOOM?"#31516a":"white"}}><Text style={[base,{fontSize:22,color:pose.zoom>=HandoutGeometry.MAX_ZOOM?"white":navy}]}>+</Text></Pressable>
       </View>
      </View>
      <View testID="ward-handout-canvas" collapsable={false} style={{flex:1,backgroundColor:"#142336",overflow:"hidden",position:"relative"}} onLayout={e=>landscapeBox(e.nativeEvent.layout)}
       onStartShouldSetResponder={()=>false} onMoveShouldSetResponder={e=>(e.nativeEvent?.touches?.length||0)>=2||poseRef.current.zoom>1}
       onResponderGrant={begin} onResponderMove={pan} onResponderRelease={()=>gesture.current=null} onResponderTerminate={()=>gesture.current=null}>
        {fit>0&&<View testID="ward-handout-fit-paper" collapsable={false} style={{position:"absolute",width:page.width,height:page.height,left:(canvas.width-page.width)/2+pose.x,top:(canvas.height-page.height)/2+pose.y,transform:[{scale:fit*pose.zoom}],backgroundColor:"white"}}>{paper}</View>}
      </View>
    </NativeSafeAreaView>
   </Modal>}
 </View>;
}

const ScriptFullscreenReader=require("./script-fullscreen.cjs").createScriptFullscreenReader(React,{
 View:NativeView,Text:NativeText,Pressable:NativePressable,ScrollView:NativeScrollView,
 Modal,SafeAreaView:NativeSafeAreaView,ThemeContext,Action,useWindowDimensions
});
function PreviewTools({program,save,t,langs,language,setLanguage,paperSize,setPaperSize,half,setHalf,share,print,showDesign=true}) {
  const {width,fontScale=1}=usePlannerDimensions(),theme=useContext(ThemeContext),night=useContext(Night);
  const palette=DesignContrast.palette(night||theme.paint);
  const [designOpen,setDesignOpen]=useState(false);
  const columns=width>=680&&fontScale<=1.15?6:width<350||fontScale>1.2?2:3;
  const height=fontScale>1.2?60:50;
  const control={flex:1,minWidth:0,minHeight:height,alignSelf:"stretch"};
  const pickerStyle={flex:1,minHeight:height,width:"100%",backgroundColor:"white",borderWidth:1,borderColor:border,borderRadius:8,justifyContent:"center"};
  const title=t("Language|Wika|Pinulongan");
  const cancel=t("Cancel|Kanselahin|Kanselahon");
  const action=(caption,label,glyph,onPress,solid=false,expanded)=>(
    <PaintScope paint={false}><Pressable accessibilityRole="button" accessibilityLabel={label} accessibilityState={expanded===undefined?undefined:{expanded}}
      onPress={onPress} style={({pressed})=>[primary,{flex:1,minWidth:0,width:"100%",minHeight:height,paddingHorizontal:5,paddingVertical:7,flexDirection:"row",gap:4,
      backgroundColor:solid?(pressed?palette.solidPressed:palette.solid):(pressed?palette.pressed:palette.control),borderWidth:1,borderColor:solid?palette.solid:palette.controlBorder}]}>
      <View accessible={false} importantForAccessibility="no-hide-descendants"><Glyph name={glyph} color={solid?palette.solidText:palette.text} size={16}/></View>
      <Text style={[base,{fontFamily:"SourceSemibold",textAlign:"center",textAlignVertical:"center",color:solid?palette.solidText:palette.text,lineHeight:20}]}>{caption}</Text>
    </Pressable></PaintScope>
  );
  const shareLabel=t("Share|Ibahagi|Ipaambit"),printLabel=t("Print / PDF|I-print / PDF|I-print / PDF"),designLabel=t("Program design|Disenyo ng programa|Disenyo sa programa");
  const pageWord=t("page|pahina|panid");
  const halfVisual="½"+(pageWord.length>4?"\n":" ")+pageWord;
  const controls=[
    <View style={pickerStyle}><Picker accessibilityLabel={title} testID="ward-preview-language" compact hideTitle cancelLabel={cancel} selectedValue={language} onValueChange={setLanguage}>{langs.map((lang,i)=><Picker.Item key={i} label={lang} value={i} displayLabel={i===3?"Bikol":lang}/>)}</Picker></View>,
    <View style={pickerStyle}><Picker accessibilityLabel={t("Paper size|Laki ng papel|Gidak-on sa papel")} testID="ward-preview-paper-size" compact cancelLabel={cancel} selectedValue={paperSize} onValueChange={setPaperSize}><Picker.Item label="A4" value="A4"/><Picker.Item label="Letter" value="Letter"/></Picker></View>,
    <View style={[pickerStyle,{flexDirection:"row",gap:2,paddingHorizontal:4,alignItems:"center"}]}>
      <Text testID="ward-preview-half-label" accessible={false} style={[base,{fontSize:14,flex:1,minWidth:0,textAlign:"center",lineHeight:18,fontFamily:"SourceSemibold"}]}>{halfVisual}</Text>
      <Switch testID="ward-preview-half" accessibilityLabel={t("Half page|Kalahating pahina|Katunga nga panid")} value={half} onValueChange={setHalf} trackColor={{false:"#c5d2da",true:"#83aabf"}} thumbColor={half?blue:"#f4f7fa"}/>
    </View>,
    action(shareLabel,shareLabel,"upload",share),
    action(printLabel,printLabel,"printer",print,true),
    ...(showDesign?[action(t("Design|Disenyo|Disenyo"),designLabel,"settings",()=>setDesignOpen(v=>!v),false,designOpen)]:[])
  ];
  const rows=[];for(let i=0;i<controls.length;i+=columns)rows.push(controls.slice(i,i+columns));
  return <View testID="ward-preview-tools" style={{width:"100%",gap:8}}>
    {rows.map((items,rowIndex)=><View key={rowIndex} testID="ward-preview-tool-row" style={{width:"100%",flexDirection:"row",alignItems:"stretch",gap:7}}>
      {items.map((item,i)=><View key={i} testID="ward-preview-tool-slot" style={control}>{item}</View>)}
    </View>)}
    {showDesign&&designOpen&&<Design program={program} save={save} t={t} expanded hideTrigger/>}
  </View>;
}
function PreviewActions({items,txt}) {
  return <View testID="ward-preview-actions" style={{width:"100%",flexDirection:"row",alignItems:"stretch",gap:8}}>
    {items.map((item,i)=><View key={i} style={{flex:1,minWidth:0}}>{mix([item],txt,"preview-action")}</View>)}
  </View>;
}
function CalendarWeekGrid({items,txt}) {
  const {width,fontScale=1}=usePlannerDimensions();
  const columns=width>=720&&fontScale<=1.25?7:3;
  const rows=[];
  for(let i=0;i<items.length;i+=columns)rows.push(items.slice(i,i+columns));
  const minHeight=fontScale>1.25?100:84;
  return <View testID="ward-calendar-grid" style={{width:"100%",gap:8}}>
    {rows.map((r,index)=>{
      const leading=r.length<columns?Math.floor((columns-r.length)/2):0;
      const slots=Array.from({length:columns},(_,j)=>r[j-leading]||null);
      return <View key={index} testID="ward-calendar-row" style={{flexDirection:"row",alignItems:"stretch",justifyContent:"center",gap:8}}>
        {slots.map((item,j)=><View key={j} testID={item?"ward-calendar-card":"ward-calendar-spacer"} accessibilityElementsHidden={!item} importantForAccessibility={item?"auto":"no-hide-descendants"} style={{flex:1,minWidth:0,minHeight}}>{item&&mix([item],txt,"week")}</View>)}
      </View>
    })}
  </View>
}
function WeekNavigation({items,txt}) {
  return <View testID="ward-week-navigation" style={{width:"100%",flexDirection:"row",alignItems:"center",justifyContent:"center",gap:8}}>
    <View testID="ward-week-prev" style={{width:48,flexShrink:0}}>{mix(items.slice(0,1),txt,"week-arrow")}</View>
    <View testID="ward-week-date" style={{flex:1,minWidth:0}}>{mix(items.slice(1,2),txt,"week-date")}</View>
    <View testID="ward-week-next" style={{width:48,flexShrink:0}}>{mix(items.slice(2,3),txt,"week-arrow")}</View>
  </View>
}
// Keep the filtered attendance aggregate read-only. 0 is a recorded count;
// a blank/missing value is not. Empty filters have a zero-width progress bar.
function AttendanceSummary({stats,t}) {
  const {width,fontScale=1}=usePlannerDimensions();
  const wide=width>=680&&fontScale<=1.2;
  const {headcount,recorded,total,unrecorded,ratio}=stats;
  const percent=Math.round(Math.max(0,Math.min(1,ratio))*100);
  const totalLabel=t("Total attendances|Kabuuang pagdalo|Kinatibuk-ang pagtambong");
  const completion=recorded+"/"+total+" "+t("programs recorded|programang naitala|programang natala");
  const remaining=total===0?t("No programs to record.|Walang programang itatala.|Walay programa nga irekord."):
    unrecorded===0?t("All programs recorded.|Naitala na ang lahat ng programa.|Natala na ang tanang programa."):
      unrecorded+" "+t(unrecorded===1?"program not recorded|programang hindi pa naitala|programa nga wala pa matala":"programs not recorded|programang hindi pa naitala|mga programa nga wala pa matala");
  return <View testID="ward-attendance-summary" style={[box,{width:"100%",gap:10,padding:12}]}>
    <Text style={[heading,{fontSize:20,lineHeight:28}]}>{t("Attendance summary|Buod ng dumalo|Sumada sa mitambong")}</Text>
    <View testID="ward-attendance-layout" style={{flexDirection:wide?"row":"column",gap:12,alignItems:"stretch"}}>
      <View testID="ward-attendance-total-tile" accessibilityLabel={totalLabel+": "+headcount} accessible
        style={{backgroundColor:navy,borderRadius:10,minHeight:100,padding:14,flexDirection:"row",alignItems:"center",gap:12,flex:wide?1:undefined,minWidth:0}}>
        <View accessible={false} importantForAccessibility="no-hide-descendants" style={{width:48,height:48,borderRadius:24,backgroundColor:"#31516a",alignItems:"center",justifyContent:"center"}}><Glyph name="users" size={25} color={gold}/></View>
        <View style={{flex:1,minWidth:0,gap:1}}>
          <Text testID="ward-attendance-total" style={[base,{fontFamily:"SourceBold",fontSize:34,lineHeight:39,color:"white",fontVariant:["tabular-nums"]}]}>{headcount}</Text>
          <Text style={[base,{fontSize:14,lineHeight:19,color:"#e7edf2"}]}>{totalLabel}</Text>
        </View>
      </View>
      <View style={{flex:wide?1.12:undefined,minWidth:0,gap:8,justifyContent:"center",paddingHorizontal:2,paddingVertical:wide?4:0}}>
        <Text testID="ward-attendance-completion" style={[base,{fontFamily:"SourceBold",fontSize:16,lineHeight:22}]}>{completion}</Text>
        <View testID="ward-attendance-progress" accessible accessibilityRole="progressbar" accessibilityLabel={completion} accessibilityValue={{min:0,max:100,now:percent}}
          style={{width:"100%",height:8,borderRadius:4,backgroundColor:"#dbe4ea",overflow:"hidden"}}>
          <View style={{height:8,width:percent+"%",backgroundColor:blue,borderRadius:4}}/>
        </View>
        <Text testID="ward-attendance-unrecorded" style={[base,{fontSize:14,lineHeight:19,color:"#526d7d"}]}>{remaining}</Text>
      </View>
    </View>
  </View>;
}
function ProgramListToolbar({items,txt}) {
  const controls=children(items[1]?.props?.children).filter(Boolean);
  const {width,fontScale=1}=usePlannerDimensions();
  return <View testID="ward-program-list-toolbar" style={{width:"100%",flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:8,marginTop:6}}>
    <View style={{flex:1,minWidth:0}}>{mix(items.slice(0,1),txt,"program-list-heading")}</View>
    <View testID="ward-program-list-actions" style={{flexDirection:"row",alignItems:"stretch",flexShrink:0,maxWidth:"48%",width:width<375||fontScale>1.2?112:132,gap:6}}>
      {controls.map((a,index)=><View key={index} style={{flex:1,minWidth:0}}>{mix([a],txt,"compact-toolbar-action")}</View>)}
    </View>
  </View>
}

function ProgramEntryCard({items,txt}) {
  const {width,fontScale=1}=usePlannerDimensions(),night=useContext(Night);
  const compact=width<=375||fontScale>1.2,controls=children(items[2]?.props?.children),date=children(items[0]?.props?.children),description=children(items[1]?.props?.children),meta=children(description[1]?.props?.children);
  const clock=meta.findIndex(x=>x?.type?.glyph==="clock"),weekday=clock>=0?textOf(meta.slice(0,clock)).trim():"",time=clock>=0?textOf(meta[clock+1]).trim():"",ward=clock>=0?textOf(meta.slice(clock+2)).trim().replace(/^·\s*/,""):"";
  const [hours,minutes]=time.split(":");const humanTime=/^\d{1,2}$/.test(hours||"")&&/^\d{2}$/.test(minutes||"")?String((Number(hours)%12)||12).padStart(2,"0")+":"+minutes+(Number(hours)<12?" AM":" PM"):time;
  const actionRows=compact?[controls.slice(0,2),controls.slice(2)]:[controls],edge=night?"#3e5a70":border,muted=night?"#cee2ed":"#526b7d";
  const actionStyle=(index,isCompact)=>index===3?{width:48,minWidth:48,flexShrink:0}:isCompact?{flex:1,minWidth:0}:{flex:index===2?1.55:index===0?1.05:.9,minWidth:0};
  return <View testID="ward-program-entry" style={[box,{gap:12,width:"100%",padding:compact?11:14,backgroundColor:night?"#192f42":"white"}]}>
    <View testID="ward-entry-main" style={{flexDirection:"row",alignItems:"flex-start",gap:compact?10:15}}>
      <View testID="ward-entry-large-date" style={{width:compact?77:width>=720?98:88,minHeight:compact?105:113,backgroundColor:night?"#2a4154":"#e3edf3",borderRadius:12,paddingHorizontal:4,paddingVertical:9,alignItems:"center",justifyContent:"center",gap:5,flexShrink:0}}>
        <Text testID="ward-entry-month" style={[base,{fontFamily:"SourceBold",fontSize:12,lineHeight:16,color:night?gold:blue,textAlign:"center",letterSpacing:.4}]}>{textOf(date[0]).toUpperCase()}</Text>
        <Text testID="ward-entry-date-number" style={[heading,{fontSize:compact?31:38,lineHeight:compact?40:47,color:night?"#f4f7fa":ink,textAlign:"center"}]}>{textOf(date[1])}</Text>
        {!!weekday&&<Text testID="ward-entry-weekday" style={[base,{fontFamily:"SourceSemibold",fontSize:compact?10:11,lineHeight:15,color:night?"#cee2ed":blue,textAlign:"center"}]}>{weekday.toUpperCase()}</Text>}
      </View>
      <View testID="ward-entry-description" style={{flex:1,minWidth:0,gap:9,paddingTop:2}}>
        {mix(description.slice(0,1),txt,"desc")}
        <View testID="ward-entry-meta" style={{flexDirection:"row",alignItems:"center",gap:6,flexWrap:"nowrap",minWidth:0}}><Glyph name="clock" size={18} color={night?gold:blue}/><Text style={[base,{fontFamily:"SourceSemibold",fontSize:15,lineHeight:20,color:night?"#f4f7fa":ink,minWidth:0,flexShrink:1}]}>{humanTime||"—"}</Text></View>
        {!!ward&&<Text style={[base,{fontSize:14,lineHeight:19,color:muted}]}>{ward}</Text>}
      </View>
    </View>
    <View testID="ward-entry-attendance-row" style={{flexDirection:"row",alignItems:"center",gap:8,borderTopWidth:1,borderBottomWidth:1,borderColor:edge,paddingVertical:11,minWidth:0}}>
      <Glyph name="users" size={19} color={muted}/><View style={{flex:1,minWidth:0}}>{mix(description.slice(2,3),txt,"entry-attendance")}</View>
    </View>
    <View testID="ward-entry-actions" style={{width:"100%",gap:7}}>
      {actionRows.map((actions,i)=><View key={i} testID="ward-entry-action-row" style={{flexDirection:"row",alignItems:"stretch",gap:7}}>
        {actions.map((item,j)=>{const index=compact?i*2+j:j;return <View key={j} testID="ward-entry-action-slot" style={actionStyle(index,compact)}>{mix([item],txt,index===3?"entry-action":"entry-action-labeled")}</View>})}
      </View>)}
    </View>
    {mix(items.slice(3),txt,"entry")}
  </View>;
}
// Native Conduct chrome: keep fullscreen reachable at the very top; never
// squeeze a timed live screen into Yoga's wrapping generic web bar.
function LiveConductToolbar({items,txt}) {
  const {width,fontScale=1}=usePlannerDimensions();
  const compact=width<360||fontScale>1.2;
  const actions=children(items[2]?.props?.children);
  const slot=Math.min(56,Math.max(48,Math.ceil(48*fontScale)));
  const controls=(list)=>list.map((action,j)=><View key={j} testID="ward-conduct-control-slot" style={{width:slot,minHeight:48,flexShrink:0}}>{mix([action],txt,"conduct-toolbar-action")}</View>);
  return <View testID="ward-live-toolbar" style={{width:"100%",gap:4}}>
    <View testID="ward-live-toolbar-header" style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:6}}>
      <View testID="ward-live-toolbar-edit" style={{flexShrink:1,minWidth:0}}>{mix(items.slice(0,1),txt,"conduct-toolbar-edit")}</View>
      <View testID="ward-conduct-top-actions" style={{flexDirection:"row",flexShrink:0,gap:3,alignItems:"center"}}>{controls(compact?actions.slice(3):actions)}</View>
    </View>
    {compact&&<View testID="ward-conduct-secondary-actions" style={{flexDirection:"row",justifyContent:"flex-end",gap:3,width:"100%"}}>{controls(actions.slice(0,3))}</View>}
    {mix(items.slice(1,2),txt,"conduct-timer-host")}
  </View>;
}
// Countdown presentation only. The original planner owns timer state,
// wall-clock arithmetic, elapsed time, end time and the Reset callback.
function LiveCountdown({clock,elapsed,remaining,remainingMs,durationMs,elapsedMs,label,endLabel,endTime,resetLabel,reset}) {
  const night=useContext(Night),{width,fontScale=1}=usePlannerDimensions();
  const compact=width<360||fontScale>1.2;
  const [reduced,setReduced]=useState(true),[active,setActive]=useState(AppState?.currentState!=="background"&&AppState?.currentState!=="inactive");
  useEffect(()=>{
    let mounted=true;
    if(AccessibilityInfo?.isReduceMotionEnabled)AccessibilityInfo.isReduceMotionEnabled().then(v=>{if(mounted)setReduced(!!v)}).catch(()=>{});
    else setReduced(false);
    const sub=AccessibilityInfo?.addEventListener?.("reduceMotionChanged",setReduced);
    const app=AppState?.addEventListener?.("change",s=>setActive(s==="active"));
    return()=>{mounted=false;sub?.remove?.();app?.remove?.()};
  },[]);
  const color=night?"#f4f7fa":ink,muted=night?"#c4d4df":"#526b7d",edge=night?"#3e5a70":border;
  const expired=remainingMs<=0,signal=expired?(night?"#f4bd91":"#934a28"):(night?gold:"#9b6c2e");
  const hasMotion=active&&!reduced&&!expired;
  const safeDigits={fontVariant:["tabular-nums"],fontFamily:"SourceBold",color};
  const resetIcon='<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="'+color+'" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 1 2.6 6.4"/><path d="M3 4v8h8"/></svg>';
  return <View testID="ward-live-timer" style={{width:"100%",alignSelf:"center",maxWidth:540,backgroundColor:night?"#192f42":"#fff",borderWidth:1,borderColor:edge,borderRadius:14,paddingHorizontal:compact?10:13,paddingVertical:10,gap:6}}>
    <View testID="ward-live-timer-details" style={{flexDirection:"row",alignItems:"stretch",justifyContent:"space-between",gap:8,minWidth:0}}>
      <View testID="ward-live-clock-box" style={{flex:1,minWidth:0,minHeight:48,paddingHorizontal:9,paddingVertical:6,borderRadius:10,borderWidth:1,borderColor:edge,backgroundColor:night?"#2a4154":"#edf3f7",alignItems:"center",justifyContent:"center"}}>
        <Text testID="ward-live-timer-clock" style={[base,{minWidth:0,color:muted,fontSize:14,lineHeight:20,fontVariant:["tabular-nums"],textAlign:"center"}]}><Text style={[base,safeDigits,{fontSize:14}]}>{clock}</Text>{" · "+elapsed}</Text>
      </View>
      <Pressable testID="ward-live-reset" accessibilityRole="button" accessibilityLabel={resetLabel} onPress={reset}
        style={({pressed})=>({minHeight:48,minWidth:48,flexShrink:0,paddingHorizontal:9,paddingVertical:6,borderRadius:10,borderWidth:1,borderColor:edge,backgroundColor:night?"#2a4154":"#edf3f7",flexDirection:"row",alignItems:"center",justifyContent:"center",gap:5,opacity:pressed ? 0.72 : 1})}>
        <SvgXml width={18} height={18} xml={resetIcon}/><Text style={[base,{fontFamily:"SourceSemibold",fontSize:14,color}]}>{resetLabel}</Text>
      </Pressable>
    </View>
    <View testID="ward-countdown-focus" style={{flexDirection:"row",alignItems:"center",justifyContent:"center",gap:compact?8:12,paddingTop:2,paddingBottom:4,minWidth:0}}>
      <View testID="ward-hourglass" accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={{width:compact?37:42,height:compact?52:58,flexShrink:0}}>
        <SvgXml width={compact?37:42} height={compact?52:58} xml={hourglassSvg({remainingMs,durationMs,elapsedMs,motion:hasMotion,night})}/>
      </View>
      <View style={{minWidth:0,flexShrink:1,alignItems:"center",gap:2}}>
        <Text testID="ward-countdown-label" style={[base,{fontFamily:"SourceSemibold",fontSize:13,lineHeight:18,color:expired?signal:muted,textAlign:"center",letterSpacing:.5}]}>{label.toUpperCase()}</Text>
        <Text testID="ward-countdown-value" style={[base,safeDigits,{fontSize:compact?26:30,lineHeight:compact?33:37,textAlign:"center",color:expired?signal:color}]}>{remaining}</Text>
        <Text testID="ward-countdown-end" style={[base,{fontSize:14,lineHeight:20,color:muted,textAlign:"center"}]}>{endLabel+" "+endTime}</Text>
      </View>
    </View>
  </View>;
}
function LiveSurface({night,children}) {
  const {setMode}=useContext(LiveLayout);
  useEffect(()=>{setMode(night?"night":"light");},[night,setMode]);
  useEffect(()=>()=>setMode(null),[setMode]);
  return <Night.Provider value={night}>{children}</Night.Provider>;
}
// Keep the popover in the root native viewport, not as an absolute child of
// the short search anchor. Android otherwise clips accessibility/touch bounds
// to the anchor even while overflow is drawn on screen.
const HymnOverlay=React.createContext(null);
const hymnPlacement=require("./hymn-overlay.cjs");
function HymnOverlayProvider({children:content}){
  const surface=useRef(null),active=useRef(null),keyboardTop=useRef(null),frame=useRef(null);
  const [shown,setShown]=useState(null);
  const refresh=()=>{
    if(frame.current!=null)return;
    frame.current=setTimeout(()=>{
      frame.current=null;
      const entry=active.current;
      if(!entry){setShown(null);return}
      const rootView=surface.current,anchor=entry.anchor.current;
      if(!rootView?.measureInWindow||!anchor?.measureInWindow)return;
      rootView.measureInWindow((rx,ry,rw,rh)=>{
        if(active.current!==entry)return;
        anchor.measureInWindow((x,y,w,h)=>{
          if(active.current!==entry)return;
          const metrics=Keyboard?.isVisible?.()===false?undefined:Keyboard?.metrics?.();const top=Number.isFinite(metrics?.screenY)?(Number.isFinite(keyboardTop.current)?Math.min(metrics.screenY,keyboardTop.current):metrics.screenY):keyboardTop.current;
          const position=hymnPlacement({x:rx,y:ry,width:rw,height:rh},{x,y,width:w,height:h},top);
          if(!position){setShown(null);return}
          setShown({...entry,position,anchorRect:{left:x-rx,top:y-ry,width:w,height:h},rootRect:{width:rw,height:rh}});
        });
      });
    },32)
  };
  const api=useRef(null);
  if(!api.current)api.current={
    show(entry){active.current=entry;refresh()},
    clear(id){if(active.current?.id===id){active.current=null;setShown(null)}},
    refresh
  };
  useEffect(()=>{
    const show=Keyboard?.addListener?.("keyboardDidShow",event=>{keyboardTop.current=event.endCoordinates.screenY;refresh()});
    const hide=Keyboard?.addListener?.("keyboardDidHide",()=>{keyboardTop.current=null;refresh()});
    return()=>{show?.remove();hide?.remove();clearTimeout(frame.current);active.current=null};
  },[]);
  return <HymnOverlay.Provider value={api.current}>
    <View ref={surface} collapsable={false} style={{flex:1,position:"relative"}} onLayout={refresh}>
      {content}
      {shown&&<View pointerEvents="box-none" style={{position:"absolute",top:0,right:0,bottom:0,left:0,zIndex:1000,elevation:18}}>
        {shown.dismiss&&<View pointerEvents="box-none" style={{position:"absolute",top:0,left:0,right:0,bottom:0}}>
          {/* Dismiss on an outside tap without intercepting the anchor or the actual suggestions. */}
          {[
            {left:0,top:0,width:shown.rootRect.width,height:shown.anchorRect.top},
            {left:0,top:shown.anchorRect.top+shown.anchorRect.height,width:shown.rootRect.width,height:Math.max(0,shown.rootRect.height-shown.anchorRect.top-shown.anchorRect.height)},
            {left:0,top:shown.anchorRect.top,width:shown.anchorRect.left,height:shown.anchorRect.height},
            {left:shown.anchorRect.left+shown.anchorRect.width,top:shown.anchorRect.top,width:Math.max(0,shown.rootRect.width-shown.anchorRect.left-shown.anchorRect.width),height:shown.anchorRect.height}
          ].map((rect,i)=>rect.width>0&&rect.height>0&&<Pressable key={i} accessible={false} importantForAccessibility="no" onPress={shown.dismiss} style={{position:"absolute",...rect}}/>)}
        </View>}
        <View testID={shown.testID} accessibilityLabel={shown.label||"Hymn suggestions"} style={{position:"absolute",left:shown.position.left,top:shown.position.top,width:shown.position.width,maxHeight:shown.position.height,overflow:"hidden",borderColor:border,borderWidth:1,borderRadius:10,backgroundColor:shown.night?"#192c3d":"white",elevation:10}}>
          <Night.Provider value={shown.night}>
            <ScrollView keyboardShouldPersistTaps="always" nestedScrollEnabled style={{flexGrow:0,maxHeight:shown.position.height}} contentContainerStyle={{padding:8,gap:5}}>
              {shown.content||mix(children(shown.result.props.children),shown.txt,"hymn-floating-results")}
            </ScrollView>
          </Night.Provider>
        </View>
      </View>}
    </View>
  </HymnOverlay.Provider>;
}
// Member names use the same measured, keyboard-aware root overlay as hymns.
// The controlled text remains the authoritative program value; suggestions
// never add records to the directory or change unrelated assignments.
function MemberNameInput(p){
  const scale=tabletScale(usePlannerDimensions());
  const overlay=useContext(HymnOverlay),night=useContext(Night);
  const anchor=useRef(null),input=useRef(null),id=useRef(Symbol("member-picker"));
  const blurTimer=useRef(null),revealTimer=useRef(null),wantsPopup=useRef(false),[open,setOpen]=useState(false),latest=useRef(p);
  latest.current=p;
  const value=String(p.value??""),q=value.trim().toLocaleLowerCase();
  const labels=p["data-member-labels"]||{};
  const matches=people.filter(name=>String(name).toLocaleLowerCase().includes(q)).slice(0,40);
  const change=name=>latest.current.onChange?.({target:{value:name,setCustomValidity(){},reportValidity(){}}});
  const close=()=>{
    wantsPopup.current=false;clearTimeout(blurTimer.current);clearTimeout(revealTimer.current);setOpen(false);overlay?.clear(id.current);
    input.current?.blur?.();
    Keyboard?.dismiss?.();
  };
  const select=name=>{change(name);close()};
  const show=()=>{wantsPopup.current=true;clearTimeout(blurTimer.current);setOpen(true);overlay?.refresh()};
  const reveal=()=>{clearTimeout(revealTimer.current);revealTimer.current=setTimeout(()=>{if(!input.current?.isFocused?.())return;const inner=root?.getInnerViewNode?.();if(inner!=null)input.current?.measureLayout?.(inner,(_x,y)=>root?.scrollTo({y:Math.max(0,y-64),animated:true}),()=>{});overlay?.refresh()},180)};
  useEffect(()=>{
    const showKeyboard=Keyboard?.addListener?.("keyboardDidShow",()=>{if(input.current?.isFocused?.()){show();reveal();}});
    const hideKeyboard=Keyboard?.addListener?.("keyboardDidHide",()=>{if(wantsPopup.current){setOpen(true);overlay?.refresh()}else overlay?.clear(id.current);});
    return()=>{wantsPopup.current=false;showKeyboard?.remove();hideKeyboard?.remove();clearTimeout(blurTimer.current);clearTimeout(revealTimer.current);overlay?.clear(id.current);}
  },[overlay]);
  const option=(name,selected=false)=> <Pressable key={name} testID={selected?"ward-member-selected":undefined}
    accessibilityRole="button" accessibilityLabel={name} accessibilityState={{selected}} onPress={()=>select(name)}
    style={({pressed})=>({minHeight:dp(48,scale),paddingVertical:9,paddingHorizontal:8,borderBottomWidth:1,borderBottomColor:border,flexDirection:"row",alignItems:"center",gap:8,backgroundColor:pressed?"#edf3f7":selected?"#dceaf1":"white"})}>
    <Text style={[base,{flex:1,minWidth:0,fontSize:dp(16,scale),fontFamily:selected?"SourceSemibold":"Source"}]}>{name}</Text>
    {selected&&<Glyph name="check" size={19} color={blue}/>}
  </Pressable>;
  useEffect(()=>{
    if(!overlay)return;
    if(!open){overlay.clear(id.current);return;}
    const content=<View>
      <Text style={[base,{fontSize:13,fontFamily:"SourceSemibold",color:"#526b7d",padding:7}]}>{labels.saved||"Saved members"}</Text>
      {matches.map(name=>option(name,name===value))}
      {matches.length===0&&<Text style={[base,{fontSize:14,color:"#526b7d",padding:8}]}>{labels.empty||"No matching saved names"}</Text>}
      {value.trim()&&!matches.some(n=>n===value)&&<Pressable testID="ward-member-use-typed" accessibilityRole="button" accessibilityLabel={(labels.use||"Use as typed")+": "+value} onPress={()=>select(value)} style={{minHeight:dp(48,scale),padding:8,justifyContent:"center",borderTopWidth:1,borderTopColor:border}}>
        <Text style={[base,{fontFamily:"SourceSemibold",color:blue}]}>{(labels.use||"Use as typed")+": "+value}</Text>
      </Pressable>}
      {value!==""&&<Pressable testID="ward-member-clear" accessibilityRole="button" accessibilityLabel={labels.clear||"Clear name"} onPress={()=>select("")} style={{minHeight:dp(48,scale),padding:8,justifyContent:"center",borderTopWidth:1,borderTopColor:border}}>
        <Text style={[base,{fontFamily:"SourceSemibold",color:blue}]}>{labels.clear||"Clear name"}</Text>
      </Pressable>}
    </View>;
    overlay.show({id:id.current,anchor,content,night,dismiss:close,label:labels.suggestions||"Member suggestions",testID:"ward-member-suggestions"});
    return()=>overlay.clear(id.current)
  },[overlay,open,value,night,people,scale]);
  const title=p["aria-label"]||p.caption||p.placeholder||labels.search||"Search or enter a name";
  return <View ref={anchor} collapsable={false} onLayout={()=>overlay?.refresh()} testID="ward-member-anchor"
    style={{flexGrow:1,flexShrink:1,minWidth:100,flexDirection:"row",alignItems:"center",borderRadius:8,borderWidth:1,borderColor:open?blue:border,backgroundColor:"white"}}>
    <TextInput ref={input} testID="ward-member-input" accessibilityLabel={title} placeholder={p.placeholder||labels.search||"Search or enter a name"} placeholderTextColor="#526b7c"
      value={value} editable={!p.readOnly} maxLength={p.maxLength} autoCorrect={false} disableFullscreenUI={true}
      returnKeyType="done" onFocus={show} onBlur={()=>{clearTimeout(blurTimer.current);blurTimer.current=setTimeout(()=>{wantsPopup.current=false;setOpen(false);overlay?.clear(id.current)},250);latest.current.onBlur?.()}}
      onChangeText={name=>{change(name);show()}} onSubmitEditing={()=>select(value)}
      style={[base,{flex:1,minWidth:0,padding:10,minHeight:dp(48,scale),fontSize:dp(16,scale),textAlignVertical:"center"}]}/>
    <Pressable testID="ward-member-toggle" accessibilityRole="button" accessibilityLabel={(labels.suggestions||"Member suggestions")+": "+title} accessibilityState={{expanded:open}}
      disabled={!!p.readOnly} onPress={()=>{if(open)close();else{show();Keyboard?.dismiss?.()}}} style={{width:dp(48,scale),minHeight:dp(48,scale),alignItems:"center",justifyContent:"center",flexShrink:0}}>
      <View style={{transform:[{rotate:open?"180deg":"0deg"}]}}><Glyph name="chevron-down" size={dp(20,scale)} color={blue}/></View>
    </Pressable>
  </View>
}
function PlannerScrollView({children:content,...props}){
  const popup=useContext(HymnOverlay);
  return <ScrollView {...props} ref={r=>{root=r}} scrollEventThrottle={32} onScroll={()=>popup?.refresh()}>{content}</ScrollView>;
}
function NativeHymnSearch({items,txt}){
  const popup=useContext(HymnOverlay),ref=useRef(null),id=useRef(Symbol("hymn-popup")),night=useContext(Night);
  const result=items.find(x=>String(x?.props?.className||"").startsWith("hymn-floating-results"));
  const input=items.find(x=>x?.props?.tag==="input");
  useEffect(()=>{
    if(!popup)return;
    if(result)popup.show({id:id.current,anchor:ref,result,txt,night});
    else popup.clear(id.current);
    return()=>popup.clear(id.current);
  },[popup,result,night]);
  return <View ref={ref} collapsable={false} onLayout={()=>popup?.refresh()} style={{position:"relative"}}>
    {mix([input].filter(Boolean),txt,"hymn-search-anchor")}
  </View>;
}
function Host(p) {
  if(p["data-native-template-anchor"])return <View ref={ref=>{quickStartAnchor=ref}} collapsable={false} testID="ward-home-template-anchor"><HostContent {...p}/></View>;
  if(p["data-tour-target"])return <TourTarget target={p["data-tour-target"]}><HostContent {...p}/></TourTarget>;
  return <HostContent {...p}/>;
}
function HostContent(p) {
  const { tag, children: raw, className: c = "", parent, caption } = p;
  const night = useContext(Night),
    {mode:liveMode}=useContext(LiveLayout),
    submit = useContext(Submit),paperTypeface=useContext(PaperTextContext),theme=useContext(ThemeContext),
    { width, height, fontScale = 1 } = usePlannerDimensions(),scale=tabletScale({width,height,fontScale});
  const items = children(raw),
    cls = c.split(" "),
    color = night ? "#f4f7fa" : ink,
    txt = { ...base, color,...(paperTypeface?{fontFamily:paperTypeface.body}:null) },
    dark = parent === "tools" || parent === "nav" || c === "brand";
  if (tag === "option" || tag === "style" || tag === "datalist" || p.id === "android-download") return null;
  if (tag === "header")
    return <Header items={children(items[0].props.children)} activeIndex={items[0].props["data-native-current-route"]} bottomNav={items[0].props["data-native-bottom-nav"]} menuLabel={items[0].props["data-native-menu-label"]} navLabel={items[0].props["data-native-nav-label"]} closeLabel={items[0].props["data-native-close-label"]}/>;
  if(tag==="footer")return <NativeFooter items={items} feedbackLabel={p["data-native-feedback"]}/>;
  if (c === "hero") return <Hero items={items} />;
  if (c === "cards") return <TourTarget target="template"><Tiles items={items} /></TourTarget>;
  if(c==="live-toolbar")return <LiveConductToolbar items={items} txt={txt}/>;

  if(c==="workspace-toolbar")return <WorkspaceToolbar items={items} txt={txt}/>;
  if(c==="program-preview-controls")return <PreviewControls items={items} txt={txt}/>;
  if(c==="program-preview-actions")return <PreviewActions items={items} txt={txt}/>;
  if(c==="program-datetime")return <View testID="ward-program-date-time" style={{width:"100%",flexDirection:width>=360&&fontScale<=1.2?"row":"column",alignItems:"stretch",gap:9}}>{items.map((item,i)=><View key={i} style={{flex:1,minWidth:0}}>{mix([item],txt,"program-datetime-field")}</View>)}</View>;
  if(cls.includes("program-list-toolbar"))return <ProgramListToolbar items={items} txt={txt}/>;
  if(cls.includes("week-heading"))return <View testID="ward-week-heading" style={{width:"100%",gap:8,alignItems:"center"}}>{mix(items,txt,"week-heading")}</View>;
  if(cls.includes("week-nav"))return <WeekNavigation items={items} txt={txt}/>;
  if(c==="week")return <CalendarWeekGrid items={items} txt={txt}/>;
  // Date and state are distinct semantic badges, not a flat string.
  if(c==="day") return <View style={{backgroundColor:"#e7f1fb",borderRadius:9,minWidth:62,minHeight:68,padding:8,alignItems:"center",justifyContent:"center",gap:1}}>
    <Text style={[base,{fontFamily:"SourceBold",fontSize:12,color:blue,letterSpacing:1,textAlign:"center"}]}>{textOf(items[0]).toUpperCase()}</Text>
    <Text style={[heading,{color:blue,fontSize:24,textAlign:"center"}]}>{textOf(items[1])}</Text>
  </View>;
  if(c==="entry")return <ProgramEntryCard items={items} txt={txt}/>;
  if(c==="desc")return <View testID="ward-entry-description" style={{gap:7,minWidth:0}}>{mix(items,txt,"desc")}</View>;
  if(parent==="desc"&&tag==="div"){
    const ci=items.findIndex(x=>x?.type?.glyph==="clock");
    const groups=ci>=0?[items.slice(0,ci),items.slice(ci,ci+2)]:[items];
    const ward=ci>=0?textOf(items.slice(ci+2)).trim().replace(/^·\s*/,""):"";
    return <View testID="ward-entry-meta" style={{gap:4}}>
      <View style={{flexDirection:"row",flexWrap:"wrap",alignItems:"center",gap:8}}>
        {groups.filter(g=>g.some(x=>!x?.type?.glyph&&textOf(x).trim())).map((g,i)=><View key={i} testID="ward-entry-meta-pair" style={{flexDirection:"row",alignItems:"center",gap:4,minWidth:0}}>{mix(g,{...txt,fontSize:14,lineHeight:19},"entry-meta")}</View>)}
      </View>
      {!!ward&&<Text style={[base,{fontSize:14,lineHeight:19,color:"#546d81"}]}>{ward}</Text>}
    </View>;
  }
  if(c==="attendance-status")return <Text testID="ward-entry-attendance" style={[base,{fontFamily:"SourceSemibold",fontSize:14,lineHeight:20,color:night?"#cee2ed":"#546d81"}]}>{textOf(items)}</Text>;
  // Explicit pairs ensure Yoga computes each row's full natural height; no
  // percent-basis wrap or flexShrink overlap at tablet/landscape widths.
  if(cls.includes("grid") && width>=720 && fontScale<=1.25) {
    const rows=[];
    for(let i=0;i<items.length;){if(items[i]?.props?.className==="program-datetime"){rows.push([items[i++]]);continue;}if(items[i+1]?.props?.className==="program-datetime"){rows.push([items[i++]]);continue;}rows.push(items.slice(i,i+2));i+=2;}
    return <View testID="ward-field-grid" style={[box,{width:"100%",gap:12}]}>
      {rows.map((pair,i)=><View key={i} style={{flexDirection:"row",alignItems:"flex-start",gap:12}}>
        {pair.map((field,j)=><View key={j} style={{flex:1,minWidth:0}}>{mix([field],txt,"grid-cell")}</View>)}
      </View>)}
    </View>;
  }
  if(c==="hymn-search-anchor")return <NativeHymnSearch items={items} txt={txt}/>;
  if (tag === "input" || tag === "textarea") return <Input {...p} />;
  if (tag === "select")
    return (
      <View
        style={{
          minWidth: parent === "label" ? 0 : 116,
          maxWidth: "100%",
          flexShrink: 1,
          borderRadius: 8,
          borderWidth: 1,
          borderColor: border,
          backgroundColor: "white",
        }}
      >
        <Picker
          accessibilityLabel={liveMode&&parent==="label"&&p["data-native-picker"]==="language"?p["data-native-language-label"]:p["aria-label"] || caption}
          hideTitle={!!(liveMode&&parent==="label"&&p["data-native-picker"]==="language")}
          testID={liveMode&&parent==="label"&&p["data-native-picker"]==="language"?"ward-live-language":undefined}
          enabled={!p.disabled}
          selectedValue={p.value}
          onValueChange={(v) => {
            if (v !== p.value && v !== "")
              p.onChange({ target: { value: String(v) } });
          }}
          style={{ color: ink }}
        >
          {items.map((o, i) => (
            <Picker.Item
              key={i}
              enabled={!o.props.disabled}
              value={o.props.value ?? textOf(o)}
              label={textOf(o)}
            />
          ))}
        </Picker>
      </View>
    );
  if (tag === "dialog") return <Dialog close={p.onClose}>{items}</Dialog>;
  if (tag === "details") return <Details p={p} items={items} />;
  if (tag === "img") return <SvgXml xml={logo} width={44} height={44} />;
  if (tag === "i" && c.startsWith("tone")) {
    let i = Number(c.slice(-1));
    return (
      <View
        style={{
          borderRadius: 12,
          width: 46,
          height: 46,
          alignItems: "center",
          justifyContent: "center",
          backgroundColor: [
            "#e7f1fb",
            "#f9efdb",
            "#e3f2ec",
            "#efebfb",
            "#fcece5",
          ][i],
        }}
      >
        {React.cloneElement(items[0], {
          color: ["#275f92", "#a07123", "#307c67", "#7253a0", "#aa593e"][i],
        })}
      </View>
    );
  }
  if(p["data-native-hymn-link"]&&tag==="a"){
    const title=textOf(items).trim();
    if(!OfficialHymns.isOfficial(p.href))return <Text style={txt}>{title}</Text>;
    return <Text accessibilityRole="link" accessibilityLabel={title} onTouchStart={e=>e.stopPropagation?.()} onTouchEnd={e=>e.stopPropagation?.()} onPress={()=>Linking.openURL(p.href).catch(()=>Alert.alert("Ward Planner","Could not open the official hymn."))} style={[txt,{color:"#256185",fontFamily:paperTypeface?.body||"SourceSemibold",textDecorationLine:"underline",paddingVertical:5}]}>{title}</Text>;
  }
  if (tag === "button" || tag === "a") {
    const semanticLabel=parent==="week"?[textOf(items[0]),textOf(items[1])].filter(Boolean).join(" · "):items.some(x=>["draft","ready"].includes(x?.props?.className))?items.map(textOf).filter(Boolean).join(" · "):textOf(items).trim();
    const label =
      p["aria-label"] ||
      p.title ||
      semanticLabel ||
      items[0]?.type?.glyph ||
      "Action";
    const run = () => {
      try {
        Promise.resolve(
          p.href
            ? link(p)
            : p.onClick
              ? p.onClick({ stopPropagation() {} })
              : submit?.({ preventDefault() {} }),
        ).catch(onError);
      } catch (e) {
        onError(e);
      }
    };
    // The two toolbar slots are navigation only. Keep the full localized
    // accessible name while using a single, generously sized arrow.
    if(parent==="workspace-back"||parent==="compact-toolbar-back")
      return <Action label={label} glyph="arrow-left" iconOnly outline disabled={!!p.disabled} onPress={run}/>;
    if(/^(Close|Isara|Sirad-i|Sirado)$/i.test(label.trim()))
      return <Action label={label} glyph="x" iconOnly outline disabled={!!p.disabled} onPress={run}/>;
    if(parent==="desc")return <Pressable accessibilityLabel={label} accessibilityRole="button" onPress={run} style={{minHeight:44,width:"100%",justifyContent:"center",gap:4}}>
      <Text style={[heading,{fontSize:22,lineHeight:31,color:night?"#f4f7fa":ink}]}>{textOf(items.filter(x=>!["draft","ready"].includes(x?.props?.className)))}</Text>
      <View style={{alignSelf:"flex-start"}}>{mix(items.filter(x=>["draft","ready"].includes(x?.props?.className)),txt,"entry-status")}</View>
    </Pressable>;
    if (c === "brand")
      return (
        <Pressable
          accessibilityLabel={label}
          accessibilityRole="button"
          onPress={run}
          style={[row, { gap: 5, flexWrap: "nowrap", flexShrink: 1, flexGrow: 1, minHeight:48, minWidth:0 }]}
        >
          <SvgXml xml={logo} width={35} height={35} />
          <Text
            style={[heading, { color: "white", fontSize: width < 360 ? 16 : 17, minWidth: 0 }]}
          >
            {label}
          </Text>
        </Pressable>
      );
    const scopedProgramControls=["workspace-back","workspace-conduct","workspace-tab","preview-format","preview-action","conduct-toolbar-action","conduct-toolbar-edit","conduct-timer-reset","compact-toolbar-action","compact-toolbar-back"].includes(parent);
    const programPalette=DesignContrast.palette(night||theme.paint);
    const nav = parent === "nav",
      active = c === "on" || p["aria-pressed"]===true,
      linkStyle = tag === "a" || c === "link",
      solid = c === "primary" || c === "apk-download";
    const tone = scopedProgramControls ? (p.disabled?programPalette.disabledText:solid||active?programPalette.solidText:programPalette.text) :
      (active&&["workspace-tab","preview-format"].includes(parent)) || solid || dark
        ? nav && !active
          ? "#cedce5"
          : "white"
        : linkStyle
          ? "#256185"
          : color;
    const displayed =
      nav && width <= 550 ? items.filter((x) => !x?.type?.glyph) :
      parent==="entry-action-labeled"&&items.length===1&&items[0]?.type?.glyph?[...items,label]:items;
    const controlNode=(
      <Pressable
        accessibilityLabel={label}
        accessibilityRole={tag === "a" ? "link" : "button"}
        accessibilityState={{disabled:!!p.disabled,selected: active || p["aria-pressed"]===true,...(typeof p["aria-expanded"]==="boolean"?{expanded:p["aria-expanded"]}:{})}}
        disabled={p.disabled}
        onPress={run}
        style={({ pressed }) => [
          row,
          {
            gap: 6,
            flexShrink: 1,
            ...buttonCenter,
            minHeight: 48,
            minWidth: linkStyle ? 0 : 48,
            maxWidth: "100%",
            paddingHorizontal: linkStyle || dark ? 3 : 9,
            paddingVertical: 8,
            borderRadius: 8,
            opacity: p.disabled ? 0.42 : pressed ? 0.7 : 1,
          },
          (solid || (active && !nav) || c === "outline") && {
            backgroundColor: solid ? "#173f60" : night ? "#36526b" : "white",
          },
          c === "outline" && { borderWidth: 1, borderColor: border },
          parent === "week" && { flexGrow:1,width:"100%",minWidth:0,minHeight:fontScale>1.25?100:84,alignSelf:"stretch",borderWidth:1,borderColor:p["aria-pressed"]?blue:border,backgroundColor:p["aria-pressed"]?"#e7f1fb":"white",paddingHorizontal:4 },
          parent === "desc" && {justifyContent:"flex-start",paddingHorizontal:0},
          c==="directory-name"&&{flexGrow:1,minWidth:0,justifyContent:"flex-start",borderWidth:0,paddingHorizontal:8},
          c==="directory-name-action"&&{flexGrow:0,flexShrink:0,minWidth:dp(48,scale),minHeight:dp(48,scale),borderWidth:0,backgroundColor:"transparent",paddingHorizontal:10,paddingVertical:10},
          c==="directory-history-toggle"&&{width:"100%",justifyContent:"space-between",borderWidth:0,paddingHorizontal:6},
          c==="directory-history-entry"&&{width:"100%",justifyContent:"flex-start",borderWidth:1,borderColor:border},
          c === "hymnResult" && { flexDirection:"column",alignItems:"flex-start",borderWidth:1,borderColor:border,padding:12,marginVertical:2, width:"100%"},
          c === "event" && { justifyContent:"flex-start",backgroundColor:"#e7f1fb",width:"100%" },
          nav && {
            flex: 1,
            borderRadius: 0,
            borderBottomWidth: 3,
            borderBottomColor: active ? gold : "transparent",
          },
          solid && { paddingHorizontal: dp(12,scale), minHeight: dp(48,scale) },
          p["data-native-wide-cta"] && {minHeight:64,minWidth:192,paddingHorizontal:18,borderRadius:11},
          ["compact-toolbar-action","workspace-tab","preview-format","preview-action"].includes(parent)&&{width:"100%",alignSelf:"stretch",flexGrow:1,minWidth:0,minHeight:dp(fontScale>1.25?56:48,scale),paddingHorizontal:dp(5,scale)},
          parent==="workspace-back"&&{alignSelf:"flex-start",minHeight:48,paddingHorizontal:2,justifyContent:"flex-start"},
          parent==="workspace-conduct"&&{minHeight:48,minWidth:110,paddingHorizontal:10},
          parent==="workspace-tab"&&{backgroundColor:active?"#195176":"transparent",borderWidth:0},
          parent==="preview-format"&&{backgroundColor:active?"#195176":"white",borderWidth:active?0:1,borderColor:border},
          parent==="conduct-toolbar-action"&&{width:"100%",minWidth:48,minHeight:48,paddingHorizontal:2,paddingVertical:6,flexShrink:0},
          parent==="conduct-toolbar-edit"&&{alignSelf:"flex-start",minHeight:48,paddingHorizontal:3,justifyContent:"flex-start"},
          parent==="conduct-timer-reset"&&{minHeight:48,minWidth:48,paddingHorizontal:6,flexShrink:0},
          parent==="compact-toolbar-back"&&{alignSelf:"flex-start",paddingHorizontal:4,minHeight:44,justifyContent:"flex-start"},
          parent==="week-arrow"&&{width:"100%",minWidth:0,minHeight:48,paddingHorizontal:4},
          ["entry-action","entry-action-labeled"].includes(parent)&&{width:"100%",alignSelf:"stretch",flexGrow:1,minWidth:0,minHeight:fontScale>1.25?56:48,paddingHorizontal:5,borderWidth:solid?0:1,borderColor:border,backgroundColor:solid?"#173f60":night?"#36526b":"white"},
          scopedProgramControls&&{opacity:1,backgroundColor:p.disabled?programPalette.disabled:solid||active?(pressed?programPalette.solidPressed:programPalette.solid):pressed?programPalette.pressed:programPalette.control,borderWidth:1,borderColor:solid||active?programPalette.solid:programPalette.controlBorder},
        ]}
      >
        {parent==="week" ? <View style={{alignItems:"center",justifyContent:"center",gap:3}}>
          <Text style={[base,{fontFamily:"SourceSemibold",fontSize:14,lineHeight:19,textAlign:"center"}]}>{textOf(items[0])}</Text>
          <Text style={[base,{fontSize:13,color:blue,lineHeight:17,textAlign:"center",fontFamily:"SourceBold"}]}>{textOf(items[1])}</Text>
        </View> : mix(
          displayed,
          {
            ...txt,
            fontSize: dp(nav || linkStyle || parent === "tabs" ? 14 : 15,scale),
            fontWeight: "600",
            lineHeight:dp(20,scale),
            textAlign: parent==="desc" || c==="hymnResult" || c==="event" ? "left":"center",
            textAlignVertical:"center",
            color: tone,
          },
          "button",
        )}
      </Pressable>
    );
    return scopedProgramControls?<PaintScope paint={false}>{controlNode}</PaintScope>:controlNode;
  }
  if (tag === "br") return <View style={{ width: "100%" }} />;
  if (tag === "form")
    return (
      <Submit.Provider value={p.onSubmit}>
        <View style={c==='directory-search'?{...row,flexWrap:fontScale>1.25?'wrap':'nowrap',alignItems:'center',gap:6}:row}>{mix(items, txt, c==='directory-search'?'directory-search':'form')}</View>
      </Submit.Provider>
    );
  if (tag === "label") {
    const check = items.some((x) => x?.props?.type === "checkbox");
    return (
      <View
        style={[
          check
            ? { ...row, flexWrap: "nowrap", flexShrink: 1, minHeight:48 }
            : { gap: 6, minWidth: 0, flexShrink: 1, width: parent==="bar controls" && width>=390 && fontScale<=1.1?"auto":"100%" }
        ]}
      >
        {mix(items, { ...txt, fontSize: 15, fontWeight: "500" }, "label", {
          caption: textOf(items),
        })}
      </View>
    );
  }
  if (tag === "h1" || tag === "h2")
    return (
      <Text style={[heading, { color, fontSize: tag === "h1" ? 29 : 22 }]}>
        {textOf(items)}
      </Text>
    );
  if (tag === "article") {
    const style=styleOf(p.program),info=p.paperInfo;
    if(info&&(style.header||style.columns!==1||style.frame>6||style.mark>6)){
      // Retain exact original role, section, hymn link, notes and language nodes.
      const content=items.slice(2).filter(Boolean);
      return <Paper program={p.program} modern>
        {style.header?<ProgramPaperHeader program={p.program} info={info}/>:mix(items.slice(0,2),{...txt,color:ink},"article")}
        <PaperTextContext.Provider value={style.header&&style.typography>=3?PaperTypefaces.typeface(style.typography):null}><PaperColumns program={p.program} rows={content} textOfRow={textOf} renderRow={(part,i)=><View key={i} style={{minWidth:0,flexShrink:1}}>{mix([part],{...txt,color:ink,fontSize:15,...(style.header&&style.typography>=3?{fontFamily:PaperTypefaces.typeface(style.typography).body}:null)},"article")}</View>} info={info}/></PaperTextContext.Provider>
      </Paper>;
    }
    return <Paper program={p.program}>{mix(items, txt, "article")}</Paper>;
  }
  const panel =
    cls.includes("panel") ||
    c === "entry" ||
    c === "itemScript" ||
    c === "reading";
  const horizontal =
    cls.includes("bar") ||
    [
      "nav",
      "buttons",
      "tabs",
      "tools",
      "week",
      "editions",
      "menu",
      "timer",
    ].includes(c) ||
    tag === "nav";
  const key = c || tag;
  const style = [
    { gap: 8, flexShrink: 1 },
    !parent&&tag==="div"&&liveMode&&{flexGrow:1,width:"100%",gap:0},
    panel && box,
    panel && night && { backgroundColor: "#192c3d" },
    horizontal && row,
    cls.includes("bar") && { justifyContent: "space-between", alignItems: "center" },
    tag === "nav" && { justifyContent: "space-around", flexWrap: "nowrap", gap:4 },
    c === "tools" && { flexWrap: "nowrap", gap: 4 },
    c === "tabs" && {
      backgroundColor: night ? "#22394c" : "#e9eef2",
      borderRadius: 10,
      padding: 4,
      gap: 1,
    },
    tag === "main" && {
      paddingHorizontal: width <= 360 ? 12 : 16,
      paddingVertical: 16,
      gap: 12,
      width: "100%", maxWidth: 1140, alignSelf:"center",
    },
    tag === "main" && liveMode && {paddingHorizontal:0,paddingVertical:0,maxWidth:undefined,alignSelf:"stretch",flexGrow:1,gap:0},
    cls.includes("heading") && { marginTop: 6 },
    c === "controls" && { gap:8 },
    c === "week" && { gap:8,alignItems:"stretch" },
    c === "editions" && { gap:6, alignItems:"center" },
    c === "timer" && { justifyContent:"center",gap:6 },
    c === "attendance-overview" && { gap:6 },
    c === "results" && { gap:8 },
    cls.includes("compact-directory")&&{minHeight:0,flexGrow:0,alignSelf:"stretch",gap:dp(8,scale),padding:dp(12,scale)},
    c==="directoryGrid"&&{flexDirection:"column",alignItems:"stretch",minHeight:0,flexGrow:0,gap:8},
    c==="directory-names"&&{minHeight:0,gap:4},
    c==="directory-row"&&{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:8,borderBottomColor:border,borderBottomWidth:1,minHeight:dp(56,scale),paddingVertical:dp(4,scale)},
    c==="directory-history"&&{minHeight:0,flexGrow:0,gap:4,paddingTop:4},
    c==="directory-history-list"&&{minHeight:0,gap:4},
    cls.includes("compact-hymn-picker")&&{overflow:"visible",zIndex:20,gap:8},
    c==="hymn-selected"&&{borderRadius:8,borderWidth:1,borderColor:border,padding:8,gap:3},
    c==="hymn-other-fields"&&{gap:8},
    cls.includes("programItem")&&{overflow:"visible"},
    c === "reading" && { width:"100%" },
    tag === "footer" && { padding: 15, marginTop: 24, alignItems: "center" },
    c === "planner-footer-contact" && { alignItems: "center" },
    c === "day" && {
      alignSelf: "flex-start",
      padding: 8,
      backgroundColor: "#e7f1fb",
      borderRadius: 9,
    },
    tag === "center" && { alignItems: "center" },
    cls.includes("live") && {
      backgroundColor: cls.includes("night")?"#102d44":paper,
      width:"100%",alignSelf:"stretch",flexGrow:1,
      paddingHorizontal:width<=360?12:16,
      paddingVertical:12,gap:12,
    },
    tag === "section" && { gap: 4 },
    tag === "summary" && { flex:1,...buttonCenter,flexDirection:"row",justifyContent:"space-between", minHeight:48,minWidth:0,gap:8 },
    c === "pad" && { gap: 12 },
    c === "reading" && { gap: 12 },
    ((tag==="small" || tag==="span") && items.some(x=>x?.type?.glyph)) && row,
    parent==="label" && { minWidth:0 },
    parent==="desc" && tag==="div" && { ...row,gap:6,alignItems:"center" },
    c==="desc" && { gap:4,minWidth:0 },
    parent==="attendance-overview" && tag==="div" && { ...row,gap:10,alignItems:"center" },
  ];
  const font = [
    txt,
    tag === "small" || c === "fieldHelp"
      ? { fontSize: 13, color: night ? "#cee2ed" : "#546d81" }
      : {},
    tag === "strong" || tag === "b" ? { fontWeight: "700" } : {},
    tag === "em"
      ? { fontStyle: "italic", color: night ? gold : "#896523" }
      : {},
    p.style?.fontSize
      ? {
          fontFamily: "Lora",
          includeFontPadding: true,
          fontSize: p.style.fontSize,
          lineHeight: p.style.fontSize * 1.45,
        }
      : {},
    parent === "planner-footer-contact" || tag==="center"
      ? { fontSize: parent==="planner-footer-contact"?14:16, textAlign: "center" }
      : {},
  ];
  const effective=Object.assign({},...font);
  // Keep punctuation, count labels and formatted inline spans on one line.
  // Wrapping now happens naturally within text rather than at every fragment.
  const purelyInline=items.length>0 && items.every(inlineTextOnly);
  const hasRaw=items.some(x=>!React.isValidElement(x));
  if(tag==="small" && ["draft","ready"].includes(c)) return <Text style={[base,{fontSize:13,fontFamily:"SourceSemibold",color:c==="draft"?"#795010":"#215b48",backgroundColor:c==="draft"?"#fff1d4":"#dcefe6",borderRadius:10,paddingHorizontal:8,paddingVertical:3,textAlign:"center",lineHeight:18}]}>{textOf(items)}</Text>;
  if (purelyInline && ((INLINE.has(tag)&&c!=="editions") || tag==="p")) {
    const enhanced = tag==="em" && c==="cue" ? {backgroundColor:night?"#22394c":"#fbf6ed",padding:10,borderLeftWidth:3,borderColor:"#b48a42"} : {};
    return <Text style={nativeTextStyle({...effective,...enhanced})}>{inlineParts(items,effective)}</Text>;
  }
  const result = (
    <View style={style}>{purelyInline&&hasRaw?<Text style={nativeTextStyle(effective)}>{inlineParts(items,effective)}</Text>:mix(items,effective,key)}</View>
  );
  return cls.includes("live") ? (
    <LiveSurface night={cls.includes("night")}>{result}</LiveSurface>
  ) : (
    result
  );
}
const jsx = (type, props = {}, key) => {
  const { ref, ...rest } = props;
  if (Array.isArray(rest.children))
    rest.children = React.Children.toArray(rest.children);
  if (typeof type === "string")
    return React.createElement(Host, { ...rest, key, tag: type });
  return React.createElement(type, { ...rest, key });
};
const { frames, marks, headers, columnOptions, typographyOptions, churchName, churchLines, newPaperStyle, styleOf, corners, logos, useTwoColumns, splitRows, rowWeight } = require("./design");
const {SCREEN:headerMetrics,compactHeaderCss,previewHeaderPlan}=require('./paper-header-metrics.cjs');
const PaperTypefaces=require("./paper-typefaces.cjs"),PaperTextContext=React.createContext(null);
const DesignContrast=require("./design-contrast.cjs");
function SymbolMark({ program, compactHeader=false, headerScale=1 }) {
  const { mark } = styleOf(program),night=useContext(Night);
  const metric=value=>compactHeader?Math.round(value*headerMetrics.symbolScale*headerScale):value;
  if (mark === 6) return null;
  if (mark)
    return (
      <View style={{ alignSelf: "center" }}>
        <SvgXml xml={logos[mark]} width={metric(58)} height={metric(58)} />
      </View>
    );
  if(night)return (
    <View testID="ward-dark-logo-backing" style={{alignSelf:"center",backgroundColor:"#fffdf7",borderWidth:1,borderColor:"#d9d4c6",borderRadius:6,padding:metric(8),overflow:"hidden"}}>
      <Image accessibilityLabel="Church symbol" resizeMode="contain" resizeMethod="scale" source={require("./church-symbol.png")} style={{width:metric(76),height:metric(108)}}/>
    </View>
  );
  return (
    <Image
      resizeMode="contain"
      source={require("./church-symbol.png")}
      style={{ alignSelf: "center", width: metric(compactHeader?52:62), height: metric(compactHeader?52:88) }}
    />
  );
}
function Prompter({ blocks, pos, move, t, size, roles, exit }) {
  const [playing, play] = useState(false),
    [speed, setSpeed] = useState(24);
  const ref = useRef(),
    offset = useRef(0),
    end = useRef(0),
    ys = useRef([]),
    initial = useRef(pos),
    active = useRef(pos);
  const {height:viewportHeight,width:viewportWidth,fontScale=1}=usePlannerDimensions();
  const compactToolbar=viewportWidth<380||fontScale>1.15;
  const scrollW=Math.min(124,Math.max(82,Math.round(viewportWidth*.20))), sectionsW=Math.min(132,Math.max(96,Math.round(viewportWidth*.24)));
  const height = Math.max(180, viewportHeight * (viewportWidth < 400 ? 0.48 : 0.55));
  const dark = useContext(Night);
  useEffect(() => {
    if (!playing) return;
    let last = Date.now(),
      id;
    function advance() {
      const now = Date.now();
      offset.current += (speed * Math.min(now - last, 100)) / 1000;
      last = now;
      ref.current?.scrollTo({ y: offset.current, animated: false });
      if (offset.current >= end.current) play(false);
      else id = requestAnimationFrame(advance);
    }
    id = requestAnimationFrame(advance);
    return () => cancelAnimationFrame(id);
  }, [playing, speed]);
  return (
    <View testID="ward-prompter" style={{ gap: 10,width:"100%",alignSelf:"stretch" }}>
      {compactToolbar ? <>
        <View testID="ward-prompter-toolbar" style={{flexDirection:"row",alignItems:"stretch",gap:10,width:"100%"}}>
          <View style={{flex:1,minWidth:0}}><Action layout={{width:"100%"}} label={t(playing?"Pause|Ihinto|Hunong":"Scroll|Simulan|Sugdi")} onPress={()=>play(!playing)}/></View>
          <View style={{flex:1,minWidth:0}}><Action layout={{width:"100%"}} outline label={t("Sections|Mga bahagi|Mga bahin")} onPress={exit}/></View>
        </View>
        <View style={{flexDirection:"row",alignItems:"center",gap:8}}>
          <Text style={[base,{color:dark?"white":ink}]}>{t("Speed|Bilis|Gikusgon")} {Math.round(speed)}</Text>
          <Slider style={{flex:1,minWidth:48}} accessibilityLabel={t("Scroll speed|Bilis|Gikusgon")} minimumTrackTintColor={blue} thumbTintColor={blue} minimumValue={5} maximumValue={80} value={speed} onValueChange={setSpeed}/>
        </View>
      </> : <View testID="ward-prompter-toolbar" style={{flexDirection:"row",alignItems:"center",gap:10,flexWrap:"nowrap",width:"100%"}}>
        <View style={{width:scrollW}}><Action layout={{width:"100%"}} label={t(playing?"Pause|Ihinto|Hunong":"Scroll|Simulan|Sugdi")} onPress={()=>play(!playing)}/></View>
        <Text style={[base,{color:dark?"white":ink}]}>{t("Speed|Bilis|Gikusgon")} {Math.round(speed)}</Text>
        <Slider style={{flex:1,minWidth:44}} accessibilityLabel={t("Scroll speed|Bilis|Gikusgon")} minimumTrackTintColor={blue} thumbTintColor={blue} minimumValue={5} maximumValue={80} value={speed} onValueChange={setSpeed}/>
        <View style={{width:sectionsW}}><Action layout={{width:"100%"}} outline label={t("Sections|Mga bahagi|Mga bahin")} onPress={exit}/></View>
      </View>}
      <ScrollView
        ref={ref}
        nestedScrollEnabled
        style={{ height }}
        contentContainerStyle={{ paddingBottom: height * 0.72 }}
        onTouchStart={() => play(false)}
        onContentSizeChange={(_, h) => {
          end.current = h - height;
          if (initial.current !== null && ys.current[initial.current] != null) {
            offset.current = ys.current[initial.current];
            ref.current?.scrollTo({ y: offset.current, animated: false });
            initial.current = null;
          }
        }}
        scrollEventThrottle={32}
        onScroll={(e) => {
          const y = e.nativeEvent.contentOffset.y;
          if (!playing) offset.current = y;
          let i = 0;
          while (ys.current[i + 1] <= y + 50) i++;
          if (i !== active.current) {
            active.current = i;
            move(i);
          }
        }}
      >
        {blocks.map((b, i) => {
          let parts = [b.text || ""];
          for (const name of [b.name, b.pair?.name, ...(b.more || []), ...roles]
            .filter((x) => x?.trim())
            .sort((a, b) => b.length - a.length))
            parts = parts.flatMap((x) =>
              typeof x === "string"
                ? x.split(name).flatMap((v, j) => (j ? [{ name }, v] : [v]))
                : [x],
            );
          return (
            <View
              key={b.id}
              onLayout={(e) => (ys.current[i] = e.nativeEvent.layout.y)}
              style={{
                padding: 12,
                gap: 8,
                borderLeftWidth: 3,
                borderColor: i === pos ? gold : "transparent",
              }}
            >
              <Text style={[base, { color: dark ? gold : blue }]}>
                {b.label}
              </Text>
              {!!b.cue && (
                <Text style={{ color: dark ? gold : "#896523" }}>{b.cue}</Text>
              )}
              <Text
                style={[
                  heading,
                  {
                    fontSize: size,
                    lineHeight: size * 1.45,
                    color: dark ? "white" : ink,
                  },
                ]}
              >
                {parts.map((v, j) =>
                  typeof v === "string" ? (
                    v
                  ) : (
                    <Text
                      key={j}
                      style={{ fontWeight: "bold", color: dark ? gold : blue }}
                    >
                      {v.name}
                    </Text>
                  ),
                )}
              </Text>
              <Text style={{ color: dark ? gold : blue }}>{b.notes}</Text>
            </View>
          );
        })}
      </ScrollView>
    </View>
  );
}
function ProgramPaperHeader({program,info}){
 const hm=headerMetrics;
 const {header,typography,mark}=styleOf(program),{ward="",stake="",title="",details="",attendance="",notice="",half=false}=info||{};
 const {width}=usePlannerDimensions(),[measured,setMeasured]=useState(0);
 const plan=previewHeaderPlan(header,{half,width:measured||Math.max(1,width-64)});
 const modern=header===2,editorial=header===3,compact=header===4,first=header===5;
 const typographyFace=PaperTypefaces.typeface(typography),titleFamily=typographyFace.title,outerFamily=typographyFace.outer;
 const px=(size,scale)=>Math.round(size*scale*10)/10;
 const titleText=(value,size,align="center",scale=plan.whole)=><Text allowFontScaling={false} style={[heading,{fontFamily:titleFamily,color:navy,fontSize:px(size,scale),lineHeight:px(size*1.3,scale),textAlign:align}]}>{value}</Text>;
 const minor=(value,align="center",size=hm.metadata,scale=plan.whole)=>!!value&&<Text allowFontScaling={false} style={[base,{fontFamily:typographyFace.meta,fontSize:px(size,scale),lineHeight:px(size*1.4,scale),color:"#52697a",textAlign:align}]}>{value}</Text>;
 const rule=(small=false)=><View testID="ward-paper-header-rule" style={{height:1,backgroundColor:"#b58a46",alignSelf:small?"center":"stretch",width:small?"24%":"100%",marginVertical:px(hm.ruleGap,plan.whole)}}/>;
 const church=(align="center",small=false,scale=plan.whole)=><View accessible accessibilityLabel={churchName} testID="ward-paper-church-name" style={{gap:px(hm.smallGap,scale),minWidth:0}}>
 {churchLines(typography).map((line,j)=><Text allowFontScaling={false} key={j} style={[base,{fontFamily:j===1?titleFamily:outerFamily,fontSize:px(j===1?(small?hm.middleSmall:hm.middle):(small?hm.outerSmall:hm.outer),scale),lineHeight:px(j===1?(small?hm.middleSmallLine:hm.middleLine):(small?hm.outerSmallLine:hm.outerLine),scale),color:navy,textAlign:align}]}>{line}</Text>)}</View>;
 const unit=(align="center",scale=plan.whole)=><View testID="ward-paper-header-unit" style={{gap:px(hm.smallGap,scale),minWidth:0,flexShrink:1}}>{!!ward&&titleText(ward,compact?hm.unitCompact:hm.unit,align,scale)}{minor(stake,align,hm.metadata,scale)}</View>;
 const meta=(align="center",big=false,scale=plan.whole)=><View testID="ward-paper-header-meta" style={{gap:px(hm.smallGap,scale),minWidth:0}}>{titleText(title,big?hm.titleFirst:modern?hm.titleModern:hm.title,align,scale)}{minor(details,align,hm.metadata,scale)}{!!attendance&&<Text allowFontScaling={false} style={[base,{fontSize:px(hm.metadata,scale),textAlign:align,fontFamily:typographyFace.metaBold,color:navy}]}>{attendance}</Text>}{minor(notice,align,hm.notice,scale)}</View>;
 const symbol=(scale=plan.whole)=>mark!==6?<View testID="ward-paper-header-mark" style={{alignSelf:"center",flexShrink:0}}><SymbolMark program={program} compactHeader headerScale={scale}/></View>:null;
 const identity=(align="left",scale=plan.side)=><View testID="ward-paper-header-identity" style={{flexDirection:"row",alignItems:"center",gap:px(hm.sideGap,scale),minWidth:0}}>
 {symbol(scale)}<View style={{flex:1,minWidth:0,gap:px(hm.identityGap,scale)}}>{church(align,compact,scale)}{unit(align,scale)}</View></View>;
 return <View testID="ward-paper-header" onLayout={({nativeEvent:{layout}})=>{const next=layout.width;if(next>0)setMeasured(old=>Math.abs(old-next)>.5?next:old);}} style={{gap:px(hm.headerGap,plan.whole),minWidth:0}}>
 <View testID={"ward-paper-layout-"+plan.layout} style={{gap:px(hm.headerGap,plan.whole),minWidth:0}}>
 {modern?<>{identity("left")}{meta("left")}</>:
 compact?half?<>{identity("center")}{meta()}</>:<View testID="ward-paper-header-split" style={{flexDirection:"row",alignItems:"center",gap:px(hm.splitGap,plan.split),minWidth:0}}><View style={{flex:1,minWidth:0}}>{identity("left",plan.split)}</View><View style={{flex:1,minWidth:0,borderLeftWidth:1,borderColor:"#b58a46",paddingLeft:px(hm.splitInset,plan.split)}}>{meta("right",false,plan.split)}</View></View>:
 first?<>{meta("center",true)}{rule()}{half?<>{church("center",true)}{symbol()}{unit()}</>:<View testID="ward-paper-header-first" style={{flexDirection:"row",alignItems:"center",gap:px(hm.firstGap,plan.split),minWidth:0}}><View style={{flex:1,minWidth:0}}>{church("left",true,plan.split)}</View>{symbol(plan.split)}<View style={{flex:1,minWidth:0}}>{unit("left",plan.split)}</View></View>}</>:
 <>{!editorial&&symbol()}{church()}{!editorial&&rule(true)}{unit()}{editorial&&symbol()}{meta()}</>}
 </View>
 <View style={{height:1,backgroundColor:"#d7c399",marginVertical:px(hm.lastRuleGap,plan.whole)}}/>
 </View>;
}
function PaperColumns({program,rows,textOfRow,renderRow,info}){
 const style=styleOf(program),weights=rows.map(textOfRow);
 const two=useTwoColumns(style,weights,info);
 if(!two) return <View testID="ward-paper-columns-one" style={{gap:8,minWidth:0}}>{rows.map(renderRow)}</View>;
 const parts=splitRows(rows,row=>rowWeight(textOfRow(row)));
 return <View testID="ward-paper-columns-two" style={{flexDirection:"row",alignItems:"stretch",gap:11,minWidth:0}}>
  {parts.map((part,i)=><View key={i} style={{flex:1,minWidth:0,gap:9,borderLeftWidth:i?1:0,borderColor:"#d7c399",paddingLeft:i?10:0}}>{part.map(renderRow)}</View>)}
 </View>;
}
function Paper({ children, program, modern=false }) {
  const { frame } = styleOf(program),
    night = useContext(Night),
    corner = frame ? corners[frame] : original;
  return (
    <PaintScope paint={false}><View
      style={[
        box,
        {
          borderWidth: 1,
          borderColor: frame === 6 ? gold : navy,
          borderRadius: 0,
          borderLeftWidth: 1,
          borderRightWidth: 1,
          paddingHorizontal: modern?Math.max(19,frame>6?24:19):14,
          paddingVertical: modern?28:22,
          backgroundColor: modern?"white":night ? "#192c3d" : "white",
        },
      ]}
    >
      {![1,6,8,9,10].includes(frame) && (
        <View
          pointerEvents="none"
          style={{
            position: "absolute",
            inset: 4,
            borderColor: gold,
            borderWidth: 1,
          }}
        />
      )}
      {(frame===9||frame===10)&&[0,1].map(i=><SvgXml key={i} xml={'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="14" viewBox="0 0 400 14" preserveAspectRatio="none"><path d="'+(frame===9?'M0 3H400M0 9H400':'M0 3Q25 0 50 3T100 3T150 3T200 3T250 3T300 3T350 3T400 3M0 9Q25 6 50 9T100 9T150 9T200 9T250 9T300 9T350 9T400 9')+'" fill="none" stroke="#b58a46" stroke-width="1"/></svg>'} width="90%" height={14} style={{position:"absolute",left:"5%",[i?"bottom":"top"]:5}}/>)}
      {!!corner &&
        [0, 1, 2, 3].map((i) => (
          <View
            key={i}
            style={{
              position: "absolute",
              [i < 2 ? "top" : "bottom"]: 6,
              [i % 2 ? "right" : "left"]: 6,
              transform: [
                { scaleX: i % 2 ? -1 : 1 },
                { scaleY: i < 2 ? 1 : -1 },
              ],
            }}
          >
            <SvgXml xml={corner} width={31} height={31} />
          </View>
        ))}
      {modern?<Night.Provider value={false}>{children}</Night.Provider>:children}
    </View></PaintScope>
  );
}
function Design({ program, save, t, expanded, hideTrigger=false }) {
 const [open,set]=useState(false),[tab,selectTab]=useState("header"),[,refresh]=useState(0),[showLicenses,setShowLicenses]=useState(false);
 const {width,fontScale=1}=usePlannerDimensions(),night=useContext(Night),theme=useContext(ThemeContext);
 const palette=DesignContrast.palette(night||theme.paint);
 const cats=[["header","Header"],["frame","Border"],["mark","Icon"],["columns","Columns"],["typography","Type"]];
 const options=({header:headers,frame:frames,mark:marks,columns:columnOptions,typography:typographyOptions})[tab],style=styleOf(program);
 const count=width>=680&&fontScale<=1.25?4:width>=340&&fontScale<=1.3?3:2;
 const rows=[];for(let i=0;i<options.length;i+=count)rows.push(options.slice(i,i+count));
 const select=i=>{program.paperStyle={...styleOf(program),[tab]:i};refresh(x=>x+1);save()};
 const thumb=i=>{
  if(tab==="typography")return <View testID="ward-design-type-swatch" style={{width:48,height:48,borderRadius:4,backgroundColor:palette.paper,borderColor:palette.paperBorder,borderWidth:1,alignItems:"center",justifyContent:"center"}}><NativeText style={{fontFamily:PaperTypefaces.typeface(i).title,fontSize:28,lineHeight:40,color:palette.paperInk}}>{i===2?"Ag":"Aa"}</NativeText></View>;
  if(tab==="header")return <View style={{width:44,height:46,borderColor:palette.paperBorder,borderWidth:1,backgroundColor:palette.paper,padding:4,gap:3,alignItems:[2,4].includes(i)?"flex-start":"center",justifyContent:"center"}}>{(i===5?[32,17,24,20]:i===4?[17,30,20,27]:[26,17,30,21]).map((w,j)=><View key={j} style={{width:w,height:j===(i===5?0:1)?3:1,backgroundColor:j===1?palette.paperInk:palette.paperGold}}/>)}</View>;
  if(tab==="columns")return <View style={{width:44,height:46,borderColor:palette.paperBorder,borderWidth:1,backgroundColor:palette.paper,padding:4,gap:3,flexDirection:"row",justifyContent:"center"}}>{Array.from({length:i===2?2:1},(_,k)=><View key={k} style={{flex:1,gap:4,justifyContent:"center"}}>{[1,2,3,4].map(j=><View key={j} style={{height:1,backgroundColor:palette.paperInk}}/>)}</View>)}</View>;
  const a=tab==="mark"?logos[i]:(i?corners[i]:original),isMark=tab==="mark";
  return <View style={{width:42,height:48,alignItems:"center",justifyContent:"center",backgroundColor:palette.paper,borderWidth:isMark?0:1,borderColor:palette.paperBorder,borderLeftWidth:isMark?0:1,borderRightWidth:isMark?0:1}}>
   {!isMark&&![1,6,8,9,10].includes(i)&&<View style={{position:"absolute",inset:3,borderWidth:1,borderColor:palette.paperGold}}/>}
   {a?<SvgXml xml={a} width={isMark?35:25} height={isMark?40:25}/>:isMark&&i===0?<Image source={require("./church-symbol.png")} style={{width:32,height:42}} resizeMode="contain"/>:isMark?<Text style={[base,{color:palette.paperInk}]}>—</Text>:<View style={{width:28,height:1,backgroundColor:palette.paperGold}}/>}
  </View>;
 };
 return <View style={{...box,gap:8}} testID="ward-compact-paper-design">
  {!hideTrigger&&<Action outline label={t("Program design|Disenyo ng programa|Disenyo sa programa")} onPress={()=>set(!open)}/>}
  {(expanded??open)&&<PaintScope paint={false}>
   <View testID="ward-design-summary" style={{flexDirection:"row",alignItems:"center",gap:10,padding:8,backgroundColor:palette.summary,borderColor:palette.controlBorder,borderWidth:1,borderRadius:8}}>
    <View style={{width:70,height:85,padding:7,backgroundColor:palette.paper,borderColor:palette.paperGold,borderWidth:1,alignItems:"center",justifyContent:"center",gap:4}}>{style.mark===0?<Image source={require("./church-symbol.png")} resizeMode="contain" style={{width:34,height:48}}/>:style.mark===6?null:<SvgXml xml={logos[style.mark]} width={34} height={34}/>}<View style={{width:39,height:2,backgroundColor:palette.paperInk}}/><View style={{width:44,height:1,backgroundColor:palette.paperGold}}/><View style={{width:42,height:1,backgroundColor:palette.paperGold}}/></View>
    <View style={{flex:1,minWidth:0,gap:3}}><Text style={[base,{fontFamily:"SourceBold",color:palette.text}]}>{t("Live preview|Live na preview|Live nga preview")}</Text><Text style={[base,{color:palette.text}]}>{headers[style.header]}</Text><Text style={[base,{fontSize:13,lineHeight:18,color:palette.muted}]}>{frames[style.frame]} · {marks[style.mark]} · {columnOptions[style.columns]} · {typographyOptions[style.typography]}</Text><Text style={[base,{fontSize:12,color:palette.muted}]}>{t("Changes appear on the paper below.|Makikita sa papel sa ibaba.|Makita sa papel sa ubos.")}</Text></View>
   </View>
   <View style={{flexDirection:"row",flexWrap:width<680||fontScale>1.3?"wrap":"nowrap",gap:4}}>{cats.map(([key,label])=><Pressable key={key} testID={"ward-design-tab-"+key} accessibilityRole="tab" accessibilityLabel={label} accessibilityState={{selected:tab===key}} onPress={()=>selectTab(key)} style={({pressed})=>({flex:1,flexBasis:width<680||fontScale>1.3?"30%":"auto",minWidth:fontScale>1.3?85:0,minHeight:46,borderRadius:7,backgroundColor:tab===key?(pressed?palette.tabPressed:palette.tabSelected):(pressed?palette.pressed:palette.control),borderWidth:tab===key?2:1,borderColor:tab===key?palette.selectedBorder:palette.controlBorder,justifyContent:"center",paddingHorizontal:3})}><Text style={[base,{fontSize:14,color:tab===key?palette.tabSelectedText:palette.text,fontFamily:"SourceSemibold",textAlign:"center"}]}>{label}</Text></Pressable>)}</View>
   <Text style={[base,{fontSize:14,fontFamily:"SourceBold",color:palette.text}]}>{options[style[tab]]} · {options.length} options</Text>
   <View style={{gap:5}}>{rows.map((r,ri)=><View key={ri} style={{flexDirection:"row",gap:5}}>{Array.from({length:count},(_,ci)=>{
    const option=ri*count+ci,label=r[ci],active=style[tab]===option;
    return label?<Pressable key={ci} testID={"ward-design-option-"+tab+"-"+option} accessibilityLabel={label} accessibilityRole="button" accessibilityState={{selected:active}} onPress={()=>select(option)} style={({pressed})=>({flex:1,minWidth:0,minHeight:fontScale>1.25?104:88,borderRadius:8,borderWidth:active?2:1,borderColor:active?palette.selectedBorder:palette.controlBorder,backgroundColor:active?(pressed?palette.selectedPressed:palette.selected):(pressed?palette.pressed:palette.control),padding:5,alignItems:"center",justifyContent:"center",gap:4})}>{thumb(option)}<NativeText style={{fontFamily:"SourceSemibold",fontSize:13,lineHeight:16,textAlign:"center",color:active?palette.selectedText:palette.text,flexShrink:1}}>{label}</NativeText>{active&&<NativeText style={{color:palette.selectedText,fontFamily:"SourceBold",fontSize:11}}>{t("Selected|Napili|Gipili")}</NativeText>}</Pressable>:<View key={ci} style={{flex:1,minWidth:0}}/>;
   })}</View>)}</View>
   {tab==="typography"&&<Pressable accessibilityRole="button" accessibilityLabel="Font licenses" onPress={()=>setShowLicenses(true)}><Text style={[base,{fontSize:12,color:palette.link,textDecorationLine:"underline"}]}>{t("Open-source font licenses|Mga lisensya ng font|Mga lisensya sa font")}</Text></Pressable>}

   {tab==="typography"&&style.header===0&&<Text style={[base,{fontSize:13,lineHeight:19,color:palette.muted}]}>{t("Original layout keeps its original typography. Select a modern layout to use these styles.|Nananatili ang orihinal na tipo ng teksto sa dating layout.|Ang orihinal nga layout magpabilin sa unang tipo sa teksto.")}</Text>}
   {tab==="columns"&&<Text style={[base,{fontSize:13,lineHeight:19,color:palette.muted}]}>{t("Auto uses two columns for longer agendas. Half-page and conductor scripts stay in one column for readability.|Awtomatikong dalawang kolum para sa mahahabang agenda. Isang kolum para sa kalahating pahina at iskrip.|Duha ka kolum alang sa taas nga agenda. Usa ka kolum alang sa katunga sa panid ug iskrip.")}</Text>}
  </PaintScope>}
   {showLicenses&&<Dialog close={()=>setShowLicenses(false)} accessibilityLabel="Open-source font licenses"><Text style={heading}>{t("Font licenses|Mga lisensya ng font|Mga lisensya sa font")}</Text>{Object.entries(require("./extra-paper-font-licenses.json")).map(([name,license])=><View key={name}><Text style={[base,{fontFamily:"SourceBold"}]}>{({"cormorantgaramond":"Cormorant Garamond","librebaskerville":"Libre Baskerville","montserrat":"Montserrat"})[name]}</Text><Text selectable style={[base,{fontSize:13}]}>{license}</Text></View>)}<Action outline label={t("Close|Isara|Sirad-i")} onPress={()=>setShowLicenses(false)}/></Dialog>}
 </View>;
}
async function saveFile(name, uri, mime) {
  // Keep the temporary file alive until the user finishes the optional share sheet.
  let fallbackDone;
  const fallback=()=>{fallbackDone=new Promise(resolve=>{
    Alert.alert("Ward Planner",
      "This location could not be saved to. Try another location using the system share options.",
      [
        {text:"Cancel",style:"cancel",onPress:()=>resolve()},
        {text:"Share options",onPress:async()=>{
          try{await Sharing.shareAsync(uri,{mimeType:mime});}
          catch{Alert.alert("Ward Planner","No app is available to save this file.");}
          finally{resolve();}
        }},
      ],{cancelable:true,onDismiss:()=>resolve()});
  });};
  const result=await saveDocument({native:NativeModules?.WardDocumentSaver,uri,name,mime,onFailure:fallback});
  if(result==="busy")Alert.alert("Ward Planner","A save dialog is already open.");
  if(fallbackDone)await fallbackDone;
}

async function link(p) {
  if (p.download === "ward-backup.json") {
    const uri = FS.cacheDirectory + p.download;
    await FS.writeAsStringAsync(uri, decodeURIComponent(p.href.split(",")[1]));
    try {
      await saveFile(p.download, uri, "application/json");
    } finally {
      await FS.deleteAsync(uri, { idempotent: true });
    }
  } else await Linking.openURL(p.href);
}
const esc = (s) =>
  String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
function markup(node) {
  if (!React.isValidElement(node)) return esc(node);
  const tag = node.props.tag;
  if (!tag) return "";
  return (
    "<" +
    tag +
    ">" +
    children(node.props.children).map(markup).join("") +
    "</" +
    tag +
    ">"
  );
}
function paperHeaderHtml(info,style,markHtml){
 const ward=esc(info.ward),stake=esc(info.stake),title=esc(info.title),details=esc(info.details),notice=esc(info.notice),attendance=esc(info.attendance);
 const church='<div class="paper-church" aria-label="'+esc(churchName)+'">'+churchLines(style.typography).map((line,k)=>'<span class="paper-church-line line-'+(k+1)+'">'+esc(line)+'</span>').join('')+'</div>';
 const unit='<div class="paper-unit-block">'+(ward?'<div class="paper-unit">'+ward+'</div>':'')+(stake?'<div class="paper-stake">'+stake+'</div>':'')+'</div>';
 const meta='<div class="paper-meta-block"><h2 class="paper-title">'+title+'</h2><div class="paper-meta">'+details+'</div>'+ (attendance?'<div class="paper-meta">'+attendance+'</div>':'')+(notice?'<div class="paper-meta">'+notice+'</div>':'')+'</div>';
 if(!style.header)return '<header class="paper-head paper-head-0">'+markHtml+'<div class="paper-stake">'+[ward,stake].filter(Boolean).join(' ')+'</div>'+meta+'</header>';
 const identity='<div class="paper-head-horizontal">'+markHtml+'<div>'+church+unit+'</div></div>';
 const body=style.header===2?identity+meta:style.header===3?church+unit+markHtml+meta:style.header===4?'<div class="paper-head-split">'+identity+meta+'</div>':style.header===5?meta+'<hr><div class="paper-head-first">'+church+markHtml+unit+'</div>':markHtml+church+'<hr>'+unit+meta;
 return '<header class="paper-head paper-head-'+style.header+' paper-type-'+style.typography+'">'+body+'</header>';
}
function modernPrintContents(info,style,markHtml,rows,half){
 const values=rows.map(x=>x.text),two=useTwoColumns(style,values,{...info,half});
 const sec=rows.map(x=>'<div class="paper-row">'+x.html+'</div>').join("");
 return paperHeaderHtml(info,style,markHtml)+'<div class="paper-body'+(two?' paper-two':'')+'">'+sec+'</div>';
}
async function printable(content, size = "A4", half = false, program,modernData) {
  // Bundled Android drawables are not file URIs. This module is generated
  // from the exact approved PNG during build and is available offline.
  const img = require("./print-logo"), printFonts=require("./print-fonts");
  const style=styleOf(program),{frame,mark}=style,corner=frame?corners[frame]:original;
  const pieces = corner
    ? [0, 1, 2, 3]
        .map(
          (i) =>
            '<span style="position:absolute;' +
            (i % 2 ? "right" : "left") +
            ":6px;" +
            (i < 2 ? "top" : "bottom") +
            ":6px;transform:scale(" +
            (i % 2 ? -1 : 1) +
            "," +
            (i < 2 ? 1 : -1) +
            ')">' +
            corner.replace(
              'width="82" height="82"',
              'width="37" height="37"' +
                (corner.includes("viewBox") ? "" : ' viewBox="0 0 82 82"'),
            ) +
            "</span>",
        )
        .join("")
    : "";
  const borderStyle =
    [1,6,8,9,10].includes(frame)
        ? "border-color:#244a61"
        : "border-color:#244a61;outline:1px solid #bb924d;outline-offset:-5px";
  const markHtml=mark===6?"":mark?logos[mark]:'<img height="66" src="data:image/png;base64,'+img+'"/>';
  const useModern=!!modernData&&(style.header||style.columns!==1||frame>6||mark>6);
  const modernContent=useModern&&modernPrintContents(modernData.info,style,markHtml,modernData.rows,half);
  const copy =
    '<article class="'+(useModern?'paper-modern':'paper-legacy')+(style.header&&style.typography>=3?' paper-type-'+style.typography:'')+'" style="position:relative;padding:38px 24px;' +
    borderStyle +
    '">' +
    pieces +
    (useModern?modernContent:"<center>"+markHtml+"</center>"+content) +
    "</article>";
  const included=new Set(style.header?PaperTypefaces.extraFor(style.typography):[]);
  const fontCss=Object.entries(printFonts).filter(([name])=>!PaperTypefaces.extraFaces[name]||included.has(name)).map(([name,bytes])=>{const face=PaperTypefaces.extraFaces[name];return '@font-face{font-family:'+(face?.family||name)+';'+(face?'font-weight:'+face.weight+';':'')+'src:url(data:font/ttf;base64,'+bytes+') format("truetype")}';}).join('');
  const html =
    '<!doctype html><html><head><meta charset="utf-8"><style>'+fontCss+'@page{size:' +
    size +
    (half ? " landscape" : " portrait") +
    ";margin:10mm}body{font-family:serif;color:#173651;margin:0;display:" + (half?"flex":"block") + ";gap:3%}article{flex:1;min-width:0;overflow-wrap:anywhere}body>article{border:2px solid #be9e62;padding:18px}section{break-inside:avoid;margin:14px 0}div,p,em{white-space:pre-wrap;display:block}em{color:#796330}h2{margin:8px}.paper-modern{display:block;background:#fffefa;break-inside:auto;box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:28px 25px!important}.paper-head{font-family:WardSans,Arial,sans-serif;text-align:center;border-bottom:1px solid #d7c399;padding-bottom:10px;margin-bottom:10px;break-inside:avoid}.paper-head-2{text-align:left}.paper-head-horizontal{display:flex;align-items:center;gap:14px}.paper-head-horizontal>div{flex:1;min-width:0}.paper-head svg,.paper-head img{width:52px;height:52px;object-fit:contain;margin:auto}.paper-head-2 svg,.paper-head-2 img{margin:0}.paper-head hr{width:24%;border:0;border-top:1px solid #b58a46}.paper-church{color:#173651;line-height:1.3;min-width:0}.paper-church-line{display:block;font:10.5pt WardSemi,Arial,sans-serif}.paper-church-line.line-2{font:20pt WardLora,Georgia,serif}.paper-type-1 .paper-church-line{font-family:WardSans,Arial,sans-serif}.paper-type-1 .line-2{font-family:WardBold,Arial,sans-serif}.paper-type-2 .paper-church-line{font-family:WardLora,Georgia,serif}.paper-unit{font:19pt WardLora,Georgia,serif;line-height:1.3}.paper-stake,.paper-meta{font:10pt WardSans,Arial,sans-serif;line-height:1.4;color:#52697a}.paper-title{font:16pt WardLora,Georgia,serif;margin:8px 0}.paper-type-1 .paper-title,.paper-type-1 .paper-unit{font-family:WardBold,Arial,sans-serif}.paper-head-split,.paper-head-first{display:flex;align-items:center;gap:12px}.paper-head-split>.paper-head-horizontal,.paper-head-split>.paper-meta-block,.paper-head-first>.paper-church,.paper-head-first>.paper-unit-block{flex:1;min-width:0}.paper-head-split>.paper-meta-block{text-align:right;border-left:1px solid #b58a46;padding-left:10px}.paper-head-4 .paper-church,.paper-head-4 .paper-unit-block,.paper-head-5 .paper-church,.paper-head-5 .paper-unit-block{text-align:left}.paper-head-4 .line-2,.paper-head-5 .line-2{font-size:15pt}.paper-head-5 .paper-title{font-size:22pt}.paper-head-5 hr{width:100%}body.paper-half .paper-head-split,body.paper-half .paper-head-first{display:block;text-align:center}body.paper-half .paper-head-split>.paper-meta-block{border-left:0;padding-left:0;text-align:center}body.paper-half .paper-head-4 .paper-church,body.paper-half .paper-head-4 .paper-unit-block,body.paper-half .paper-head-5 .paper-church,body.paper-half .paper-head-5 .paper-unit-block{text-align:center}.paper-head-3 svg,.paper-head-3 img{display:block;margin:9px auto}.paper-body{font:10.5pt Arial,sans-serif;line-height:1.35}.paper-two{columns:2;column-gap:20px;column-rule:1px solid #d7c399;column-fill:balance}.paper-row{break-inside:avoid;margin:0 0 8pt;overflow-wrap:anywhere}.paper-row section,.paper-row p{margin:0}.paper-row b{color:#173651}.paper-row div{white-space:pre-wrap}"+compactHeaderCss()+PaperTypefaces.printExtraCss+PrintFrame.printFrameCss+"</style></head><body class='" + (half ? "paper-half" : "") + "'>" +
    PrintFrame.printFrames(frame,half) + copy +
    (half ? copy : "") +
    "</body></html>";
  const [width, height] = size === "Letter" ? [612, 792] : [595, 842];
  return { html, width: half ? height : width, height: half ? width : height };
}
const shortLink = raw => secureProgramLink(raw,{
  randomBytes:n=>Crypto.getRandomBytesAsync(n),
  digest:key=>Crypto.digest(Crypto.CryptoDigestAlgorithm.SHA256,key),
});
function SharePanel({ t, langs, initial, makeDoc, close }) {
  const [script, set] = useState(false),
    [lang, choose] = useState(initial),
    [message, notify] = useState(""),
    [busy, wait] = useState(false),
    [qr, toggle] = useState(""),
    [links, cache] = useState({});
  const active = useRef(false), code = useRef(),
    doc = makeDoc(script, lang),
    key = JSON.stringify(doc);
  const {width,fontScale}=usePlannerDimensions();
  const single=width<355||fontScale>1.2;
  const actionLayout={flexGrow:1,flexBasis:single?"100%":"46%",minWidth:0};
  let raw,full="";
  try{raw=serializeDocument(doc);full=offlineLink(raw);}catch{/* incompatible new reader language or oversized document */}
  const url = links[key];
  const text = [
    doc.title,
    doc.meta,
    ...doc.rows.map((r) => r.filter(Boolean).join(script ? "\n" : " — ")),
  ].join("\n\n");
  async function act(fn) {
    if (active.current) return;
    active.current=true;
    wait(true);
    notify("");
    try {
      await fn();
    } catch (e) {
      onError(e);
    } finally {
      active.current=false;
      wait(false);
    }
  }
  async function ensureLink() {
    if(!raw){notify(t("Use text or PDF for this language.|Gamitin ang teksto o PDF para sa wikang ito.|Gamita ang teksto o PDF alang niining pinulongan."));return;}
    if(links[key])return links[key];
    try{const target=await shortLink(raw);cache(prev=>({...prev,[key]:target}));return target;}
    catch{notify(t("Short link unavailable. Retry online, or choose Copy offline link (long).|Hindi available ang maikling link. Subukang muli online, o kopyahin ang mahabang offline link.|Dili magamit ang mubo nga link. Sulayi online, o kopyaha ang taas nga offline link."));}
  }
  async function send(share) {
    const target=await ensureLink();if(!target)return;
    if (share) await Share.share({ message: target });
    else {
      await Clipboard.setStringAsync(target);
      notify(t("Secure link copied.|Nakopya ang secure na link.|Nakopya ang luwas nga link."));
    }
  }
  async function pdf(share) {
    const opts = await printable(
      "<center><h2>" +
        esc(doc.title) +
        "</h2>" +
        esc(doc.meta) +
        "</center>" +
        doc.rows
          .map(
            ([a, b]) =>
              "<section><b>" +
              esc(a) +
              "</b><div>" +
              esc(b) +
              "</div></section>",
          )
          .join(""),
      "A4",
      false,
      doc,
      {info:{...doc.paperInfo,title:doc.title,details:doc.paperInfo?.details||doc.meta,script:doc.script},rows:doc.rows.map(([a,b])=>({text:a+" "+b,html:"<section><b>"+esc(a)+"</b><div>"+esc(b)+"</div></section>"}))},
    );
    const file = await Print.printToFileAsync(opts);
    if (share)
      await Sharing.shareAsync(file.uri, { mimeType: "application/pdf" });
    else
      await saveFile(
        script ? "conducting-script.pdf" : "program.pdf",
        file.uri,
        "application/pdf",
      );
  }
  return (
    <Dialog close={close}>
      <View style={[row, { justifyContent: "space-between" }]}>
        <Text style={heading}>{t("Share|Ibahagi|Ipaambit")}</Text>
        <Action label={t("Close|Isara|Sirad-i")} glyph="x" iconOnly outline onPress={close} />
      </View>
      <View testID="ward-share-tabs" style={{width:"100%",flexDirection:width<330||fontScale>1.35?"column":"row",alignItems:"stretch",gap:8}}>
        {[
          "Program|Programa|Programa",
          "Conductor’s script|Iskrip ng nangangasiwa|Iskrip sa tigpahigayon",
        ].map((l, i) => (
          <Action
            key={i}
            label={t(l)}
            disabled={busy}
            selected={script===!!i}
            layout={width<330||fontScale>1.35?{width:"100%",minWidth:0}:{flex:i?1.65:1,minWidth:0}}
            outline={script !== !!i}
            onPress={() => {
              set(!!i);
              toggle("");
              notify("");
            }}
          />
        ))}
      </View>
      <Picker framed testID="ward-share-language" enabled={!busy} cancelLabel={t("Cancel|Kanselahin|Kanselahon")} selectedValue={lang} onValueChange={v=>{choose(v);toggle("");notify("");}}>
        {langs.map((l, i) => (
          <Picker.Item value={i} key={i} label={l} />
        ))}
      </Picker>
      {script && (
        <Text style={base}>
          {t(
            "For the conductor only. Check business and custom remarks below. Private notes are excluded.|Para lamang sa nangangasiwa. Suriin ang iskrip. Hindi kasama ang pribadong tala.|Alang lang sa tigpahigayon. Susiha ang iskrip. Wala gilakip ang pribadong nota.",
          )}
        </Text>
      )}
      <Text style={base}>
        {t(
          "Anyone with the link can read and forward this copy. It cannot be revoked. Share a new link after edits.|Mababasa at maipapasa ito ng may link. Hindi ito mababawi. Magbahagi ng bagong link pagkatapos mag-edit.|Ang adunay link makabasa ug makapasa niini. Dili kini mabawi. Ipaambit ang bag-ong link human mag-usab.",
        )}
      </Text>
      <View style={{gap:10}}>
        <Action label={t("Copy link|Kopyahin ang link|Kopyaha ang link")} glyph="link" disabled={busy} layout={{width:"100%"}} onPress={()=>act(()=>send(false))}/>
        <View style={[row,{alignItems:"stretch",gap:10}]}>
          {[
            [t("Share link|Ibahagi ang link|Ipaambit ang link"),"share-2",()=>send(true)],
            [t("Copy text|Kopyahin ang teksto|Kopyaha ang teksto"),"copy",async()=>{await Clipboard.setStringAsync(text);notify(t("Text copied.|Nakopya ang teksto.|Nakopya ang teksto."));}],
            [t("Save PDF|I-save ang PDF|I-save ang PDF"),"download",()=>pdf(false)],
            [t("Share PDF|Ibahagi ang PDF|Ipaambit ang PDF"),"send",()=>pdf(true)],
            [t("QR code|QR code|QR code"),"qr-code",async()=>{if(qr&&qr===url){toggle("");return;}const target=await ensureLink();if(target)toggle(target);}],
          ].map(([label,glyph,fn])=><Action key={glyph} label={label} glyph={glyph} disabled={busy} outline layout={actionLayout} onPress={()=>act(fn)}/>)}
        </View>
        {busy?<View style={row}><ActivityIndicator color={blue}/><Text style={base}>{t("Preparing…|Inihahanda…|Giandam…")}</Text></View>:!!message&&<Text accessibilityLiveRegion="polite" style={[base,{fontFamily:"SourceSemibold",color:blue}]}>{message}</Text>}
        {!!url&&<View style={[box,{backgroundColor:paper,padding:10}]}><Text style={[base,{fontFamily:"SourceSemibold"}]}>{t("Secure share link|Secure na link|Luwas nga link")}</Text><Text selectable style={[base,{fontSize:14,color:blue}]}>{url}</Text></View>}
      </View>
      <Text style={[base,{fontSize:14}]}>
        {t("Short links use an encrypted snapshot and need internet. Offline links are longer and are copied only if you choose them.|Naka-encrypt ang maikling link at kailangan ng internet. Mas mahaba ang offline link at kokopyahin lamang kung pinili mo.|Encrypted ang mubo nga link ug kinahanglan ang internet. Mas taas ang offline link ug kopyahon lamang kon pilion nimo.")}
      </Text>
      {!!full&&<Action label={t("Copy offline link (long)|Kopyahin ang offline link (mahaba)|Kopyaha ang offline link (taas)")} glyph="cloud-off" outline disabled={busy} onPress={()=>act(async()=>{await Clipboard.setStringAsync(full);notify(t("Long offline link copied.|Nakopya ang mahabang offline link.|Nakopya ang taas nga offline link."));})}/>}
      {!!full&&full.length<2300&&<Action label={t("Offline QR (long)|Offline QR (mahaba)|Offline QR (taas)")} glyph="qr-code" outline disabled={busy} onPress={()=>toggle(qr===full?"":full)}/>}
      {!!qr&&(
        <View style={{alignItems:"center",gap:12}}>
          <QR value={qr} size={214} quietZone={8} getRef={r=>code.current=r}/>
          <Action label="QR PNG" glyph="download" onPress={()=>code.current?.toDataURL(data=>act(async()=>{const uri=FS.cacheDirectory+"program-qr.png";await FS.writeAsStringAsync(uri,data,{encoding:"base64"});await saveFile("program-qr.png",uri,"image/png");}))}/>
        </View>
      )}
      <Paper program={doc} modern={!!styleOf(doc).header}>
        {styleOf(doc).header?<ProgramPaperHeader program={doc} info={{...doc.paperInfo,title:doc.title,details:doc.paperInfo?.details||doc.meta}}/>:<><SymbolMark program={doc}/><Text style={heading}>{doc.title}</Text><Text style={base}>{doc.meta}</Text></>}
        <PaperColumns program={doc} rows={doc.rows} textOfRow={row=>row.join(" ")} renderRow={([a,b],i)=><View key={i} style={{minWidth:0}}><Text style={[base,{fontFamily:styleOf(doc).header?PaperTypefaces.typeface(styleOf(doc).typography).bodyBold:"SourceBold"}]}>{a}</Text><Text style={[base,{fontFamily:styleOf(doc).header?PaperTypefaces.typeface(styleOf(doc).typography).body:"Source"}]}>{b}</Text></View>} info={{script:doc.script}}/>
      </Paper>
    </Dialog>
  );
}
const doc = {
  documentElement: {
    requestFullscreen() {
      StatusBar.setHidden(true);
      Nav.setVisibilityAsync("hidden").catch(() => {});
      doc.fullscreenElement = true;
    },
  },
  exitFullscreen() {
    StatusBar.setHidden(false);
    Nav.setVisibilityAsync("visible").catch(() => {});
    doc.fullscreenElement = false;
  },
};
const runtime = {
  TourReplay,
  LiveCountdown:props=><TourTarget target="timer"><LiveCountdown {...props}/></TourTarget>,
  UpdatePanel,
  NotificationPanel,
  Design,
  PreviewTools:props=><TourTarget target="share"><PreviewTools {...props}/></TourTarget>,
  HandoutPreview,
  ScriptFullscreenReader,
  AttendanceSummary,
  AppearancePanel,
  ProgramBrowser,
  SavedTemplateCard,
  MonthBrowser,
  styleOf,
  newPaperStyle,
  React,
  jsx: { jsx, jsxs: jsx, Fragment: React.Fragment },
  icon,
  crypto: Crypto,
  document: doc,
  window: {},
  bottomNavigation:true,
  registerNavigation:entry=>notifyNavigation?.(entry),
  navigate:(_route,jump)=>{clearTimeout(quickStartTimer);top();if(jump)goToTemplates()},
  top,
  back: (cb) => (goBack = cb),
  editScript: (id) => expand.get(id)?.(),
  location: { reload: () => reload() },
  alert: Alert.alert,
  confirm: askYes,
  prompt: (title) => new Promise((resolve) => ask({ title, resolve })),
  sessionStorage: {
    getItem: (k) => session[k],
    setItem: (k, v) => { session[k]=v; if(k==="ward-planner-advisory-v1"&&v==="accepted")notifyAdvisoryAccepted?.(); },
  },
  S: {
    table: () => ({
      put: async (data) => {
        people = data.members || [];
        store.withTransactionSync(() => {
          store.runSync(
            "INSERT OR REPLACE INTO state (id,data) VALUES (1,?)",
            JSON.stringify(data),
          );
        });
        notifyProgramSaved(data);
      },
    }),
  },
  navigator: {
    clipboard: { writeText: Clipboard.setStringAsync },
    share: ({ text }) => Share.share({ message: text }),
    wakeLock: {
      request: async () => {
        await Awake.activateKeepAwakeAsync();
        return { release: () => Awake.deactivateKeepAwake() };
      },
    },
  },
  dl: SharePanel,
  Sa: Prompter,
  k: Lang,
  v: SymbolMark,
  print: async (node, size, half) =>
    Print.printAsync(
      await printable(markup(node), size, half, node.props.program, node.props.paperInfo&&{info:node.props.paperInfo,rows:children(node.props.children).slice(2).filter(Boolean).map(part=>({text:textOf(part),html:markup(part)}))}),
    ),
};
const { Planner, Advisory, initial } = require("./planner")(runtime);
const TourReplayContext=React.createContext(null);
function TourReplay({locale}){
  const start=useContext(TourReplayContext);
  if(!start)return null;
  return <View style={box}>
    <Text style={[base,{fontFamily:"SourceBold"}]}>{GuidedTour.copy(["Guided tour","Gabay sa paggamit","Giya sa paggamit","Giya sa paggamit"],locale)}</Text>
    <Action label={GuidedTour.copy(["Replay guided tour","Ulitin ang guided tour","Balika ang guided tour","Uliton an guided tour"],locale)} outline glyph="play" onPress={start}/>
  </View>;
}
const noop=()=>{};
const {Planner:PracticePlanner}=require("./planner")({
  ...runtime,TourReplay:()=>null,UpdatePanel:()=>null,NotificationPanel:()=>null,bottomNavigation:false,registerNavigation:undefined,
  S:{table:()=>({put:async()=>{}})},back:noop,navigate:noop,top:noop,
  editScript:noop,location:{reload:noop},document:{documentElement:{requestFullscreen:noop},exitFullscreen:noop},
  navigator:{clipboard:{writeText:async()=>{}},share:async()=>{},wakeLock:{request:async()=>({release:noop})}},
  alert:noop,confirm:async()=>false,prompt:async()=>null,dl:()=>null,Sa:()=>null,print:async()=>{},
});
function TourTarget({target,children}){
  const tour=useContext(TourContext),ref=useRef(null);
  useEffect(()=>{
    if(tour?.target!==target)return;
    let active=true;
    const timer=setTimeout(()=>{
      if(active)tour.reveal(ref.current);
    },350);
    return()=>{active=false;clearTimeout(timer)};
  },[tour?.target,target]);
  if(tour?.target!==target)return children;
  return <View ref={ref} collapsable={false} testID={"ward-tour-highlight-"+target}
    onLayout={()=>tour.reveal(ref.current)}
    style={{borderWidth:3,borderColor:"#ae7b25",borderRadius:12,padding:5,backgroundColor:"#fff8df"}}>
    <Text style={[base,{fontSize:12,color:"#72501b",fontFamily:"SourceBold"}]}>{tour.targetLabel}</Text>
    {children}
  </View>;
}
// Use the original brand chapel linework, without the square or a halo.
const welcomeChapel=logo.replace(/<rect[^>]*\/>/g,"");
function TourOffer({locale,begin,skip}){
  const t=values=>GuidedTour.copy(values,locale);
  const {width,height,fontScale=1}=useWindowDimensions();
  const compact=height<520,iconSize=compact?Math.max(60,Math.min(88,Math.round(height*.19))):106;
  const canAnimate=typeof Animated?.Value==="function"&&typeof Animated?.sequence==="function";
  const mark=useRef(canAnimate?new Animated.Value(0):null).current;
  const content=useRef(canAnimate?new Animated.Value(0):null).current;
  useEffect(()=>{
    if(!canAnimate)return;
    return GuidedTour.animateWelcome(Animated,AccessibilityInfo,mark,content);
  },[]);
  const MotionView=canAnimate&&Animated.View?Animated.View:View;
  const markStyle=canAnimate?{opacity:mark,transform:[{scale:mark.interpolate({inputRange:[0,1],outputRange:[.92,1]})}]}:{};
  
  const title=t(["Welcome to Ward Planner","Maligayang pagdating sa Ward Planner","Maayong pag-abot sa Ward Planner","Welcome sa Ward Planner"]);
  const start=t(["Start tour","Simulan ang tour","Sugdi ang tour","Simulan an tour"]);
  const skipTitle=t(["Skip for now","Laktawan muna","Laktawi una","Laktawan muna"]);
  return <ScrollView testID="ward-tour-offer" style={{flex:1,backgroundColor:navy}} keyboardShouldPersistTaps="handled"
    contentContainerStyle={{flexGrow:1,justifyContent:"center",alignItems:"center",paddingHorizontal:22,paddingVertical:compact?10:24}}>
    <View testID="ward-welcome-content" style={{width:"100%",maxWidth:compact?620:460,minWidth:0,alignItems:"center",gap:compact?6:12}}>
      <MotionView testID="ward-welcome-logo" accessible={false} importantForAccessibility="no-hide-descendants" style={markStyle}>
        <SvgXml xml={welcomeChapel} width={iconSize} height={iconSize}/>
      </MotionView>
      <View testID="ward-welcome-actions" style={{width:"100%",alignItems:"center",flexShrink:0,gap:compact?5:10}}>
        <Text style={[base,{color:"#f5d492",fontFamily:"SourceBold",fontSize:13,letterSpacing:.7,textAlign:"center",flexShrink:0}]}>WARD PLANNER</Text>
        <Text accessibilityRole="header" style={[heading,{color:"#f7f9fa",fontSize:compact?23:27,textAlign:"center",flexShrink:0,lineHeight:compact?31:36}]}>{title}</Text>
        <Text style={[base,{color:"#dce9f1",fontSize:compact?15:18,textAlign:"center",flexShrink:0}]}>{t(["Learn the essentials in six quick steps.","Alamin ang mga pangunahing gamit sa anim na hakbang.","Kat-oni ang unom ka importanteng lakang.","Aramon an unom na mahalagang lakang."])}</Text>
        <Text style={[base,{color:"#dce9f1",fontSize:14,textAlign:"center",flexShrink:0}]}>{t(["Use a practice program. Your real records stay unchanged.","Halimbawang programa lamang. Hindi magbabago ang iyong tunay na tala.","Pananglitan nga programa lamang. Dili mausab ang imong tinuod nga rekord.","Halimbawang programa sana. Dai mababago an saimong tunay na rekord."])}</Text>
        <Pressable testID="ward-welcome-start" accessibilityRole="button" accessibilityLabel={start} onPress={begin}
          style={({pressed})=>[primary,{width:"100%",maxWidth:340,minHeight:50,marginTop:compact?3:10,backgroundColor:"#f5d492",opacity:pressed?.8:1}]}>
          <Text style={[base,{fontFamily:"SourceBold",fontSize:18,color:navy,textAlign:"center",flexShrink:0}]}>{start}</Text>
        </Pressable>
        <Pressable testID="ward-welcome-skip" accessibilityRole="button" accessibilityLabel={skipTitle} onPress={skip}
          style={({pressed})=>({minHeight:48,paddingHorizontal:16,paddingVertical:8,justifyContent:"center",opacity:pressed?.7:1})}>
          <Text style={[base,{fontFamily:"SourceSemibold",color:"#f7f9fa",fontSize:16,textAlign:"center",flexShrink:0}]}>{skipTitle}</Text>
        </Pressable>
        <Text testID="ward-welcome-advisory" style={[base,{color:"#dce9f1",fontSize:12,textAlign:"center",flexShrink:0,maxWidth:460}]}>
          {t(["Independent, unofficial app. Not affiliated with, endorsed by, or an official app of The Church of Jesus Christ of Latter-day Saints.","Malaya at di-opisyal na app. Hindi kaanib, inendorso, o opisyal na app ng Ang Simbahan ni Jesucristo ng mga Banal sa mga Huling Araw.","Independente ug dili opisyal nga app. Dili kauban, giendorso, o opisyal nga app sa Ang Simbahan ni Jesukristo sa mga Santos sa Ulahing mga Adlaw.","Independente asin dai opisyal na app. Dai kaanib, inendorso, o opisyal na app kan The Church of Jesus Christ of Latter-day Saints."])}
        </Text>
      </View>
    </View>
  </ScrollView>;
}
function TourScreen({locale,step,onNext,onBack,onFinish}){
  const t=values=>GuidedTour.copy(values,locale),info=GuidedTour.steps[step];
  const practice=useRef(null),scroller=useRef(null),viewport=useRef(null),offset=useRef(0),previousStep=useRef(step);
  if(previousStep.current!==step){previousStep.current=step;offset.current=0;}
  if(!practice.current)practice.current=GuidedTour.example(initial,locale);
  const {width,height}=useWindowDimensions();
  const sideBySide=width>=650&&width>height;
  const instructionsWidth=sideBySide?Math.min(380,Math.round(width*.42)):0;
  const sampleWidth=width-instructionsWidth;
  function reveal(target){
    if(!target?.measureInWindow||!viewport.current?.measureInWindow)return;
    target.measureInWindow((x,y,w,h)=>viewport.current?.measureInWindow((vx,vy,vw,vh)=>{
      if(h>0&&(y<vy+10||y+h>vy+vh-6)){
        scroller.current?.scrollTo({y:Math.max(0,offset.current+y-vy-12),animated:false});
      }
    }));
  }
  return <View testID="ward-guided-tour" style={{flex:1,backgroundColor:paper}}>
    <View style={{backgroundColor:navy,padding:10,gap:sideBySide?8:4,flexDirection:sideBySide?"row":"column",alignItems:sideBySide?"center":"stretch",flexWrap:sideBySide?"wrap":"nowrap"}}>
      <Text accessibilityRole="header" style={[heading,{color:"white",fontSize:20}]}>{t(["Guided tour","Gabay sa paggamit","Giya sa paggamit","Giya sa paggamit"])}</Text>
      <Text style={[base,{color:"white",fontSize:14,flexShrink:1}]}>{(step+1)+" / "+GuidedTour.steps.length+" · "+t(["Practice only · no saved changes","Halimbawa lamang · walang mase-save","Praktis lamang · walay i-save","Praktis sana · mayo nin ma-save"])}</Text>
      {!sideBySide&&<Text style={[base,{color:"#e4edf2",fontSize:13}]}>{t(["Use Next to explore the highlighted controls.","Gamitin ang Susunod upang makita ang mga naka-highlight na control.","Gamita ang Sunod aron makita ang mga control.","Gamita an Sunod para mahiling an mga control."])}</Text>}
    </View>
    <View testID="ward-tour-layout" style={{flex:1,minHeight:0,flexDirection:sideBySide?"row":"column"}}>
    <View ref={viewport} testID="ward-tour-sample" collapsable={false} style={{flex:1,minHeight:0,minWidth:0}}>
      <ScrollView ref={scroller} key={step} onScroll={e=>{offset.current=e.nativeEvent.contentOffset.y}} scrollEventThrottle={16}
        keyboardShouldPersistTaps="never" removeClippedSubviews={false} contentContainerStyle={{paddingBottom:24}}>
        <View pointerEvents="none" accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
          <TourContext.Provider value={{target:info.target,reveal,viewportWidth:sampleWidth,targetLabel:t(["Look here","Tingnan dito","Tan-awa dinhi","Hilingon digdi"])}}>
            <LiveLayout.Provider value={{mode:null,setMode:noop}}>
              <PracticePlanner key={step} data={practice.current} tourRoute={info.route}/>
            </LiveLayout.Provider>
          </TourContext.Provider>
        </View>
      </ScrollView>
    </View>
    <View testID="ward-tour-instructions" style={{backgroundColor:"white",borderTopWidth:sideBySide?0:2,borderLeftWidth:sideBySide?2:0,borderColor:"#ae7b25",padding:10,gap:8,...(sideBySide?{width:instructionsWidth,minWidth:0,flexShrink:0}: {})}}>
      <ScrollView style={sideBySide?{flex:1,minHeight:0}:{maxHeight:Math.max(55,height*.25)}} keyboardShouldPersistTaps="handled">
        <Text accessibilityRole="header" accessibilityLiveRegion="polite" style={[heading,{fontSize:21}]}>{t(info.title)}</Text>
        <Text style={[base,{marginTop:6}]}>{t(info.body)}</Text>
        {sideBySide&&<Text style={[base,{marginTop:8,fontSize:13,color:"#526d7d"}]}>{t(["Use Next to explore the highlighted controls.","Gamitin ang Susunod upang makita ang mga naka-highlight na control.","Gamita ang Sunod aron makita ang mga control.","Gamita an Sunod para mahiling an mga control."])}</Text>}
      </ScrollView>
      <View style={{flexDirection:"row",flexWrap:"wrap",gap:6}}>
        <Action label={t(["Skip","Laktawan","Laktawi","Laktawan"])} outline onPress={onFinish} layout={{flexGrow:1}}/>
        <Action disabled={step===0} label={t(["Back","Bumalik","Balik","Bumalik"])} outline onPress={onBack} layout={{flexGrow:1}}/>
        <Action label={step===GuidedTour.steps.length-1?t(["Finish","Tapusin","Humanon","Tapuson"]):t(["Next","Susunod","Sunod","Sunod"])} onPress={onNext} layout={{flexGrow:2}}/>
      </View>
    </View>
    </View>
  </View>;
}

// A single fixed native navigation bar is owned by the app shell; program
// editing and the guided-tour practice surface keep their own context controls.
const bottomRoutes=["home","list","members","settings"];
function BottomNavigation({entry}){
  const dims=usePlannerDimensions(),{width,fontScale=1}=dims,scale=tabletScale(dims);
  if(!entry||!bottomRoutes.includes(entry.route))return null;
  return <View testID="ward-bottom-navigation" accessibilityRole="tablist" style={{flexDirection:"row",alignItems:"stretch",backgroundColor:"white",borderTopWidth:1,borderTopColor:border,paddingHorizontal:width<350?3:10,paddingVertical:dp(4,scale),gap:2}}>
    {bottomRoutes.map((route,i)=>{
      const selected=entry.route===route,label=entry.labels[i],name=["house","list","users","settings"][i];
      return <Pressable key={route} testID={"ward-bottom-"+route} accessibilityRole="tab" accessibilityLabel={label} accessibilityState={{selected}} onPress={()=>entry.select(route)}
        style={({pressed})=>({flex:1,minWidth:0,minHeight:dp(60,scale),alignItems:"center",justifyContent:"center",gap:dp(3,scale),paddingVertical:3,paddingHorizontal:1,opacity:pressed ? .75 : 1})}>
        <View style={{width:Math.min(dp(52,scale),width/4-8),minHeight:dp(30,scale),alignItems:"center",justifyContent:"center",backgroundColor:selected?"#dceaf1":"transparent",borderRadius:18}}>
          <Glyph name={name} size={dp(22,scale)} color={selected?blue:"#526b7d"}/>
        </View>
        <Text style={[base,{fontSize:dp(fontScale>1.3?11:12,scale),lineHeight:dp(17,scale),color:selected?blue:"#526b7d",fontFamily:selected?"SourceBold":"SourceSemibold",textAlign:"center",flexShrink:1}]}>{label}</Text>
      </Pressable>
    })}
  </View>
}
function App() {
  const [ready, fontError] = useFonts({
    Lora: require("./lora.ttf"),
    Source: require("./source-sans-regular.ttf"),
    SourceSemibold: require("./source-sans-semibold.ttf"),
    SourceBold: require("./source-sans-bold.ttf"),
    WardElegantMedium:require("./extra-wardelegantmedium.ttf"),
    WardElegantSemibold:require("./extra-wardelegantsemibold.ttf"),
    WardReadableRegular:require("./extra-wardreadableregular.ttf"),
    WardReadableBold:require("./extra-wardreadablebold.ttf"),
    WardGeometricRegular:require("./extra-wardgeometricregular.ttf"),
    WardGeometricMedium:require("./extra-wardgeometricmedium.ttf"),
    WardGeometricBold:require("./extra-wardgeometricbold.ttf"),
  });
  const [data, load] = useState(),
    [error, fail] = useState(),
    [prompt, setPrompt] = useState(),
    [input, change] = useState(""),
    [version, bump] = useState(0),
    [liveMode,setLiveMode]=useState(null),
    [appearance,setAppearance]=useState("system"),
    [tourOffer,setTourOffer]=useState(false),
    [tourStep,setTourStep]=useState(null),
    [advisoryAccepted,setAdvisoryAccepted]=useState(session["ward-planner-advisory-v1"]==="accepted"),
    [navigation,setNavigation]=useState(null),[keyboardVisible,setKeyboardVisible]=useState(false),[promptFocused,setPromptFocused]=useState(false);
  const promptViewport=useWindowDimensions();
  const deviceScheme=typeof useColorScheme==="function"?useColorScheme():"light";
  const resolvedAppearance=resolveAppearance(appearance,deviceScheme);
  const bootLoading=!error&&!fontError&&(!ready||!data);
  const tourStepRef=useRef(null);tourStepRef.current=tourStep;
  const tourOfferRef=useRef(false);tourOfferRef.current=tourOffer;
  const markTourSeen=()=>{
    try{store.runSync("INSERT OR REPLACE INTO onboarding (id,seen) VALUES (1,?)",1);}catch{}
    session["ward-planner-advisory-v1"]="accepted";setAdvisoryAccepted(true);
    setTourOffer(false);
  };
  const finishTour=()=>{markTourSeen();setTourStep(null);};
  const startTour=()=>{if(liveMode||prompt)return;markTourSeen();setTourStep(0);};
  notifyAdvisoryAccepted=()=>setAdvisoryAccepted(true);
  notifyNavigation=setNavigation;
  ask = setPrompt;
  reload = () => {
    try {
      store ??= DB.openDatabaseSync("ward-planner.db");
      store.execSync(
        "CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY,data TEXT NOT NULL)",
      );
      const row = store.getFirstSync("SELECT data FROM state WHERE id=1");
      // Independent metadata table. Never touch the program state row.
      try{store.execSync("CREATE TABLE IF NOT EXISTS onboarding (id INTEGER PRIMARY KEY,seen INTEGER NOT NULL)");const pref=store.getFirstSync("SELECT seen FROM onboarding WHERE id=1");setTourOffer(!row&&pref?.seen!==1);if(pref?.seen===1){session["ward-planner-advisory-v1"]="accepted";setAdvisoryAccepted(true);}}catch{}
      const saved = row ? JSON.parse(row.data) : initial();
      if (!Array.isArray(saved.list) || !Array.isArray(saved.templates))
        throw Error("Invalid saved records");
      people = saved.members || [];
      setAppearance(normalizeAppearance(saved.appearance));
      load(saved);
      bump((v) => v + 1);
    } catch (e) {
      fail(
        "Could not read saved programs. Your stored records have not been overwritten.",
      );
    }
  };
  useEffect(() => {
    reload();
    const listener = BackHandler.addEventListener(
      "hardwareBackPress",
      () => {if(tourOfferRef.current)return false;if(tourStepRef.current!==null){if(tourStepRef.current>0)setTourStep(v=>GuidedTour.back(v));else setTourStep(null);return true;}return !!goBack?.();},
    );
    const show=Keyboard?.addListener?.('keyboardDidShow',()=>setKeyboardVisible(true)),hide=Keyboard?.addListener?.('keyboardDidHide',()=>{setKeyboardVisible(false);setPromptFocused(false)});
    return () => {listener.remove();show?.remove();hide?.remove();clearTimeout(quickStartTimer);notifyNavigation=undefined;};
  }, []);
  const resolve = (v) => {
    prompt.resolve(v);
    change("");
    setPrompt(null);
  };
  return (
    <SafeAreaProvider>
      <LiveLayout.Provider value={{mode:liveMode,setMode:setLiveMode}}>
      <ThemeContext.Provider value={{preference:appearance,resolved:resolvedAppearance,paint:!bootLoading&&!tourOffer&&tourStep===null&&!liveMode&&resolvedAppearance==="dark",setPreference:setAppearance}}>
      <SafeAreaView style={{flex:1,backgroundColor:tourOffer||bootLoading?navy:liveMode==="night"?"#102d44":paper}}>
        <HymnOverlayProvider>
        <StatusBar backgroundColor={bootLoading||tourOffer?navy:liveMode==="night"?"#102d44":tourStep===null&&!liveMode&&resolvedAppearance==="dark"?appearancePalette.bg:"#ffffff"} barStyle={tourOffer||bootLoading||liveMode==="night"||(tourStep===null&&!liveMode&&resolvedAppearance==="dark")?"light-content":"dark-content"} />
        {error || fontError ? (
          <Text>{error || String(fontError)}</Text>
        ) : ready && data ? (
          <UpdateProvider localeSource={data} advisoryAccepted={advisoryAccepted} conducting={!!liveMode} promptActive={!!prompt||tourOffer||tourStep!==null}>
          <NotificationLayer data={data} navigation={navigation} blocked={!advisoryAccepted||!!prompt||tourOffer||tourStep!==null||!!liveMode}>
          {tourOffer?<TourOffer locale={data.ui} begin={startTour} skip={markTourSeen}/>:<>
          <TourReplayContext.Provider value={startTour}>
          <PlannerScrollView
            keyboardShouldPersistTaps="handled"
            style={{flex:1,display:tourStep===null?"flex":"none",backgroundColor:liveMode==="night"?"#102d44":paper}}
            contentContainerStyle={{ paddingBottom: liveMode?0:32,flexGrow:liveMode?1:0 }}
          >
            <Advisory>
              <Planner key={version} data={data} />
            </Advisory>
          </PlannerScrollView>
          {tourStep===null&&!liveMode&&!keyboardVisible&&<BottomNavigation entry={navigation}/>}
          </TourReplayContext.Provider>
          {tourStep!==null&&<TourScreen locale={data.ui} step={tourStep} onBack={()=>setTourStep(v=>GuidedTour.back(v))} onNext={()=>{if(tourStep===GuidedTour.steps.length-1)finishTour();else setTourStep(v=>GuidedTour.next(v));}} onFinish={finishTour}/>}
          </>}
          </NotificationLayer>
          </UpdateProvider>
        ) : (
          <View testID="ward-boot-splash" accessible={false} importantForAccessibility="no-hide-descendants" style={{flex:1,justifyContent:"center",alignItems:"center",backgroundColor:navy}}>
            <SvgXml xml={welcomeChapel} width={150} height={150}/>
          </View>
        )}
        {prompt && (
          <Dialog keyboardAware keyboardExpected={promptFocused} testID="ward-prompt-dialog" close={() => {setPromptFocused(false);resolve(null)}}>
            <Text style={[heading,(keyboardVisible||promptFocused)&&promptViewport.height<500?{fontSize:16,lineHeight:20}:{}]}>{prompt.title}</Text>
            <TextInput testID="ward-prompt-input" disableFullscreenUI={true} returnKeyType="done" onFocus={()=>setPromptFocused(true)} onBlur={()=>setPromptFocused(false)} onSubmitEditing={()=>{setPromptFocused(false);resolve(input.trim())}} accessibilityLabel={prompt.title} placeholder={prompt.title} placeholderTextColor="#526b7d" cursorColor={resolvedAppearance==="dark"?appearancePalette.link:blue} selectionColor={resolvedAppearance==="dark"?appearancePalette.active:"#dceaf1"} style={[base,box,{color:ink,backgroundColor:"white",minHeight:48,fontFamily:"Source",fontSize:16}]} value={input} onChangeText={change} />
            <Action label="Save" onPress={() => {setPromptFocused(false);resolve(input.trim())}} />
            <Action outline label="Cancel" onPress={() => {setPromptFocused(false);resolve(null)}} />
          </Dialog>
        )}
      </HymnOverlayProvider>
      </SafeAreaView>
      </ThemeContext.Provider>
      </LiveLayout.Provider>
    </SafeAreaProvider>
  );
}
registerRootComponent(App);
