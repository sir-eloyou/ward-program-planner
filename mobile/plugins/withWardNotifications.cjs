// Android-only, local notifications + OS-constrained public update check.
// No push provider, exact alarm permission, or broad storage permissions.
const fs=require("node:fs"),path=require("node:path");
const {withAndroidManifest,withDangerousMod,withMainApplication,withMainActivity}=require("@expo/config-plugins");
// Capture the immutable notification intent before Expo/React can consume it.
// This is idempotent and fails closed if the generated Kotlin template changes.
function patchMainActivity(code){
 if(!code.includes("WardNotificationStore.captureActivityIntent(this, intent)")){
  const onCreate=/override fun onCreate\(savedInstanceState:\s*Bundle\?\)\s*\{/;
  if(!onCreate.test(code))throw new Error("Could not capture cold notification tap");
  code=code.replace(onCreate,m=>m+"\n    WardNotificationStore.captureActivityIntent(this, intent)");
 }
 if(!code.includes("WardNotificationStore.captureActivityIntent(this, newIntent)")){
  if(/override fun onNewIntent\s*\(/.test(code))throw new Error("Unexpected MainActivity onNewIntent; review notification capture");
  const cls=/class MainActivity\s*:\s*ReactActivity\(\)\s*\{/;
  if(!cls.test(code))throw new Error("Could not capture warm notification tap");
  code=code.replace(cls,m=>m+"\n  override fun onNewIntent(newIntent: android.content.Intent) {\n    WardNotificationStore.captureActivityIntent(this, newIntent)\n    super.onNewIntent(newIntent)\n  }\n");
 }
 return code;
}
module.exports=function withWardNotifications(config){
 const pkg=config.android?.package;
 if(pkg!=="com.angelocaringal.wardplanner.nativepreview")throw new Error("Unexpected Ward Planner package");
 config=withAndroidManifest(config,c=>{
  const m=c.modResults.manifest,app=m.application?.[0];
  if(!app)throw new Error("Missing Android application");
  m["uses-permission"]??=[];
  for(const permission of ["android.permission.POST_NOTIFICATIONS","android.permission.RECEIVE_BOOT_COMPLETED","android.permission.ACCESS_NETWORK_STATE"]){
   if(!m["uses-permission"].some(x=>x.$?.["android:name"]===permission))m["uses-permission"].push({$:{"android:name":permission}});
  }
  app.receiver??=[];app.service??=[];
  if(!app.receiver.some(x=>x.$?.["android:name"]===".WardNotificationAlarmReceiver"))
   app.receiver.push({$:{"android:name":".WardNotificationAlarmReceiver","android:exported":"false"}});
  if(!app.receiver.some(x=>x.$?.["android:name"]===".WardNotificationBootReceiver"))
   app.receiver.push({$:{"android:name":".WardNotificationBootReceiver","android:exported":"false"},
    "intent-filter":[{action:["android.intent.action.BOOT_COMPLETED","android.intent.action.MY_PACKAGE_REPLACED","android.intent.action.TIME_SET","android.intent.action.TIMEZONE_CHANGED"].map(a=>({$:{"android:name":a}}))}]});
  if(!app.service.some(x=>x.$?.["android:name"]===".WardUpdateCheckJob"))
   app.service.push({$:{"android:name":".WardUpdateCheckJob","android:exported":"true","android:permission":"android.permission.BIND_JOB_SERVICE"}});
  return c;
 });
 config=withMainApplication(config,c=>{
  if(c.modResults.language!=="kt")throw new Error("Ward notifications expect Kotlin MainApplication");
  let code=c.modResults.contents;
  if(!code.includes("add(WardNotificationsPackage())")){
   const token=/PackageList\(this\)\.packages\.apply\s*\{/;
   if(!token.test(code))throw new Error("Could not register notifications");
   code=code.replace(token,m=>m+"\n              add(WardNotificationsPackage())");
  }
  c.modResults.contents=code;return c;
 });
 config=withMainActivity(config,c=>{
  if(c.modResults.language!=="kt")throw new Error("Ward notifications expect Kotlin MainActivity");
  c.modResults.contents=patchMainActivity(c.modResults.contents);return c;
 });
 return withDangerousMod(config,["android",async c=>{
  const root=c.modRequest.platformProjectRoot;
  const java=path.join(root,"app","src","main","java",...pkg.split("."));
  const drawable=path.join(root,"app","src","main","res","drawable");
  fs.mkdirSync(java,{recursive:true});fs.mkdirSync(drawable,{recursive:true});
  for(const name of ["WardNotifications.kt","WardNotificationUpdateVerifier.kt"]){
   const source=fs.readFileSync(path.join(__dirname,"..","native",name),"utf8").replace("__PACKAGE__",pkg);
   fs.writeFileSync(path.join(java,name),source);
  }
  fs.writeFileSync(path.join(drawable,"ic_ward_notification.xml"),'<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFFFF" android:pathData="M12,2L14,7L14,9L20,13L20,22L4,22L4,13L10,9L10,7ZM8,14L6,15L6,20L8,20ZM16,14L16,20L18,20L18,15ZM11,14L10,15L10,20L14,20L14,15L13,14ZM12,5L11,8L13,8Z" /></vector>\n');
  return c;
 }]);
};

module.exports.patchMainActivity=patchMainActivity;
