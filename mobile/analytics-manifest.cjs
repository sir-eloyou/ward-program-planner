"use strict";
function applyManifestPrivacy(m){
  const app=m.application?.[0];
  if(!app)throw new Error("Missing application manifest");
  m.$??={};m.$["xmlns:tools"]="http://schemas.android.com/tools";
  const fields={
    firebase_analytics_collection_enabled:"false",
    google_analytics_automatic_screen_reporting_enabled:"false",
    google_analytics_adid_collection_enabled:"false",
    google_analytics_default_allow_ad_personalization_signals:"false",
    google_analytics_default_allow_analytics_storage:"false",
    google_analytics_default_allow_ad_storage:"false",
    google_analytics_default_allow_ad_user_data:"false",
    google_analytics_default_allow_ad_personalization_signals:"false"
  };
  app["meta-data"]=(app["meta-data"]||[]).filter(x=>!Object.hasOwn(fields,x.$?.["android:name"]));
  for(const [name,value] of Object.entries(fields))app["meta-data"].push({$:{ "android:name":name,"android:value":value}});
  app.provider=(app.provider||[]).filter(x=>x.$?.["android:name"]!=="com.google.firebase.provider.FirebaseInitProvider");
  app.provider.push({$:{ "android:name":"com.google.firebase.provider.FirebaseInitProvider","tools:node":"remove"}});
  m["uses-permission"]=(m["uses-permission"]||[]).filter(x=>x.$?.["android:name"]!=="com.google.android.gms.permission.AD_ID");
  m["uses-permission"].push({$:{ "android:name":"com.google.android.gms.permission.AD_ID","tools:node":"remove"}});
  return m;
}
module.exports={applyManifestPrivacy};
