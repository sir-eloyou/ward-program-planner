"use strict";
const fs=require("node:fs"),path=require("node:path");
const {withAndroidManifest,withAppBuildGradle,withMainApplication,withDangerousMod}=require("@expo/config-plugins");
const PACKAGE="com.angelocaringal.wardplanner.nativepreview";
const {applyManifestPrivacy}=require("../analytics-manifest.cjs");
const APP_ID="1:738752397178:android:66d8757070fac25f24e0c3";
function withWardAnalytics(config){
 if(process.env.WARD_ENABLE_ANALYTICS_BUILD!=="1")return config;
 if(config.android?.package!==PACKAGE)throw new Error("Incorrect Ward Planner application ID");
 const configPath=process.env.WARD_GOOGLE_SERVICES_JSON;
 if(!configPath)throw new Error("Private Ward Planner Firebase config required");
 const json=JSON.parse(fs.readFileSync(configPath,"utf8"));
 const client=json.client?.find(x=>x.client_info?.android_client_info?.package_name===PACKAGE);
 if(client?.client_info?.mobilesdk_app_id!==APP_ID)throw new Error("Wrong Firebase app config");
 config.android.googleServicesFile=configPath;
 config=withAndroidManifest(config,c=>{
  applyManifestPrivacy(c.modResults.manifest);
  return c;
 });
 config=withAppBuildGradle(config,c=>{
  if(c.modResults.language!=="groovy")throw new Error("Expected Expo Groovy Gradle");
  let body=c.modResults.contents;
  if(!body.includes("com.google.firebase:firebase-analytics")){
   if(!/dependencies\s*\{/.test(body))throw new Error("Missing dependency block");
   body=body.replace(/dependencies\s*\{/,m=>m+"\n    implementation platform('com.google.firebase:firebase-bom:35.3.0')\n    implementation 'com.google.firebase:firebase-analytics'");
  }
  c.modResults.contents=body;return c;
 });
 config=withMainApplication(config,c=>{
  if(c.modResults.language!=="kt")throw new Error("Expected Kotlin");
  if(!c.modResults.contents.includes("add(WardAnalyticsPackage())")){
   let token=/PackageList\(this\)\.packages\.apply\s*\{/;
   if(!token.test(c.modResults.contents))throw new Error("Cannot register privacy bridge");
   c.modResults.contents=c.modResults.contents.replace(token,m=>m+"\n              add(WardAnalyticsPackage())");
  }
  return c;
 });
 return withDangerousMod(config,["android",async c=>{
  const java=path.join(c.modRequest.platformProjectRoot,"app","src","main","java",...PACKAGE.split("."));
  fs.mkdirSync(java,{recursive:true});
  fs.writeFileSync(path.join(java,"WardAnalytics.kt"),fs.readFileSync(path.join(__dirname,"..","native","WardAnalytics.kt"),"utf8").replace("__PACKAGE__",PACKAGE));
  return c;
 }]);
}
module.exports=withWardAnalytics;
