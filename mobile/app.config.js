const fs=require("node:fs"),path=require("node:path");
module.exports=({config})=>{
 if(process.env.WARD_ENABLE_ANALYTICS_BUILD!=="1")return config;
 const raw=process.env.WARD_GOOGLE_SERVICES_JSON;
 if(!raw)throw new Error("WARD_GOOGLE_SERVICES_JSON is required; no real config in git");
 const p=path.resolve(raw);
 const json=JSON.parse(fs.readFileSync(p,"utf8"));
 const client=json.client?.find(x=>x.client_info?.android_client_info?.package_name==="com.angelocaringal.wardplanner.nativepreview");
 if(client?.client_info?.mobilesdk_app_id!=="1:738752397178:android:66d8757070fac25f24e0c3")throw new Error("Wrong Ward Planner Firebase client");
 return {...config,android:{...config.android,googleServicesFile:p},plugins:[...(config.plugins||[]),"./plugins/withWardAnalytics.cjs"]};
};
