// Expo SDK 54 prebuild plugin: isolated native updater, no broad storage permissions.
const fs=require("node:fs"),path=require("node:path");
const {withAndroidManifest,withDangerousMod,withMainApplication}=require("@expo/config-plugins");
module.exports=function withWardUpdateInstaller(config){
 const pkg=config.android?.package;
 if(pkg!=="com.angelocaringal.wardplanner.nativepreview")throw new Error("Unexpected native update package");
 config=withAndroidManifest(config,c=>{
  const m=c.modResults.manifest,app=m.application?.[0];if(!app)throw new Error("Missing Android application");
  const permission="android.permission.REQUEST_INSTALL_PACKAGES";
  m["uses-permission"]??=[];
  if(!m["uses-permission"].some(x=>x.$?.["android:name"]===permission))m["uses-permission"].push({$:{"android:name":permission}});
  app.provider??=[];
  const authority=pkg+".ward-updates";
  if(!app.provider.some(x=>x.$?.["android:authorities"]===authority)){
   app.provider.push({$:{"android:name":".WardUpdateFileProvider","android:authorities":authority,"android:exported":"false","android:grantUriPermissions":"true"},
     "meta-data":[{$:{"android:name":"android.support.FILE_PROVIDER_PATHS","android:resource":"@xml/ward_update_paths"}}]});
  }
  // Scoped Android 11+ package visibility for system package installer only.
  m.queries??=[{}];
  if(!m.queries.length)m.queries.push({});
  const q=m.queries[0];q.intent??=[];
  if(!q.intent.some(x=>x.action?.some(a=>a.$?.["android:name"]==="android.intent.action.INSTALL_PACKAGE")))
   q.intent.push({action:[{$:{"android:name":"android.intent.action.INSTALL_PACKAGE"}}],data:[{$:{"android:mimeType":"application/vnd.android.package-archive"}}]});
  return c;
 });
 config=withMainApplication(config,c=>{
  if(c.modResults.language!=="kt")throw new Error("Ward updater expects Kotlin MainApplication");
  let code=c.modResults.contents;
  if(!code.includes("add(WardUpdateInstallerPackage())")){
   const token=/PackageList\(this\)\.packages\.apply\s*\{/;
   if(!token.test(code))throw new Error("Could not register updater in Expo MainApplication");
   code=code.replace(token,m=>m+"\n              add(WardUpdateInstallerPackage())");
  }
  c.modResults.contents=code;return c;
 });
 return withDangerousMod(config,["android",async c=>{
  const nativeRoot=c.modRequest.platformProjectRoot;
  const java=path.join(nativeRoot,"app","src","main","java",...pkg.split("."));
  const xml=path.join(nativeRoot,"app","src","main","res","xml");
  fs.mkdirSync(java,{recursive:true});fs.mkdirSync(xml,{recursive:true});
  const source=fs.readFileSync(path.join(__dirname,"..","native","WardUpdateInstaller.kt"),"utf8").replace("__PACKAGE__",pkg);
  fs.writeFileSync(path.join(java,"WardUpdateInstaller.kt"),source);
  fs.writeFileSync(path.join(xml,"ward_update_paths.xml"),'<?xml version="1.0" encoding="utf-8"?>\n<paths xmlns:android="http://schemas.android.com/apk/res/android"><cache-path name="ward_update_apks" path="ward-updates/" /></paths>\n');
  return c;
 }]);
};
