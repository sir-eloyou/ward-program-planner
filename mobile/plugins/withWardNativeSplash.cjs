// Expo prebuild: native launch resources only; preserves the installed launcher icon.
const fs=require("node:fs"),path=require("node:path");
const {withAndroidStyles,withDangerousMod,withMainActivity}=require("@expo/config-plugins");
const NAVY="#153650";
const APPROVED_PATH="M3 42h42M8 42V29l12-7V15l4-13 4 13v7l12 7v13M20 15h8M24 17v4M15 42V30l9-6 9 6v12m-12 0V32q3-5 6 0v10M11 32v6m26-6v6";
const launchItems={
 "android:windowBackground":"@drawable/ward_splash_legacy",
 "android:statusBarColor":"@color/ward_splash_navy",
 "android:navigationBarColor":"@color/ward_splash_navy",
 "android:windowLightStatusBar":"false",
 "android:windowLightNavigationBar":"false"
};
function setItem(style,name,value){
 style.item??=[];
 const existing=style.item.find(x=>x.$?.name===name);
 if(existing)existing._=value;
 else style.item.push({$: {name},_:value});
}
function styleItems(items){return Object.entries(items).map(([k,v])=>'<item name="'+k+'">'+v+'</item>').join("\n");}
module.exports=function withWardNativeSplash(config){
 if(config.android?.package!=="com.angelocaringal.wardplanner.nativepreview")throw Error("Unexpected planner package");
 const original=fs.readFileSync(path.join(__dirname,"..","..","assets","icon.svg"),"utf8");
 if(!original.includes('fill="'+NAVY+'"')||!original.includes('stroke="#f5d492"')||!original.includes('d="'+APPROVED_PATH+'"'))throw Error("Approved chapel source changed; review required");
 config=withAndroidStyles(config,c=>{
  const styles=c.modResults.resources.style??[];
  const splash=styles.find(x=>x.$?.name==="Theme.App.SplashScreen");
  const app=styles.find(x=>x.$?.name==="AppTheme");
  if(!splash||!app)throw Error("Unexpected Expo Android style template");
  for(const [k,v] of Object.entries(launchItems))setItem(splash,k,v);
  setItem(app,"android:windowBackground","@color/ward_splash_navy");
  return c;
 });
 config=withMainActivity(config,c=>{
  if(c.modResults.language!=="kt")throw Error("Expected Kotlin MainActivity");
  const marker="// Ward cold-launch matching window background";
  if(c.modResults.contents.includes(marker))return c;
  const token=/(\bsetTheme\(R\.style\.AppTheme\)\s*;?)/;
  if(!token.test(c.modResults.contents))throw Error("Expected Expo setTheme(AppTheme) startup hook");
  c.modResults.contents=c.modResults.contents.replace(token,m=>m+"\n    "+marker+"\n    window.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(android.graphics.Color.parseColor(\""+NAVY+"\")))\n");
  return c;
 });
 return withDangerousMod(config,["android",async c=>{
  const root=path.join(c.modRequest.platformProjectRoot,"app","src","main","res");
  for(const dir of ["values","values-v31","drawable"])fs.mkdirSync(path.join(root,dir),{recursive:true});
  fs.writeFileSync(path.join(root,"values","ward_splash_color.xml"),'<?xml version="1.0" encoding="utf-8"?>\n<resources><color name="ward_splash_navy">'+NAVY+'</color></resources>\n');
  // 288dp transparent icon; exact approved 150dp art box, safely inside
  // Android 12's 192dp-diameter masked inner region, no icon backdrop.
  fs.writeFileSync(path.join(root,"drawable","ward_splash_mark.xml"),'<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="288dp" android:height="288dp" android:viewportWidth="288" android:viewportHeight="288"><group android:scaleX="3.125" android:scaleY="3.125" android:translateX="69" android:translateY="69"><path android:fillColor="#00000000" android:strokeColor="#FFF5D492" android:strokeWidth="1.7" android:pathData="'+APPROVED_PATH+'"/></group></vector>\n');
  fs.writeFileSync(path.join(root,"drawable","ward_splash_legacy.xml"),'<?xml version="1.0" encoding="utf-8"?>\n<layer-list xmlns:android="http://schemas.android.com/apk/res/android"><item android:drawable="@color/ward_splash_navy"/><item android:drawable="@drawable/ward_splash_mark" android:width="288dp" android:height="288dp" android:gravity="center"/></layer-list>\n');
  // Explicit platform SplashScreen resources from API31 onward. No
  // windowSplashScreenIconBackgroundColor and no branding image.
  fs.writeFileSync(path.join(root,"values-v31","ward_splash_styles.xml"),'<?xml version="1.0" encoding="utf-8"?>\n<resources><style name="Theme.App.SplashScreen" parent="AppTheme">\n'+styleItems({...launchItems,"android:windowSplashScreenBackground":"@color/ward_splash_navy","android:windowSplashScreenAnimatedIcon":"@drawable/ward_splash_mark"})+'\n</style></resources>\n');
  return c;
 }]);
};
