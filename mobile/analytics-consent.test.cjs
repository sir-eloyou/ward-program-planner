"use strict";
const {test}=require("node:test");
const assert=require("node:assert/strict");
const {createAnalytics,safeScreen,safeAction}=require("./analytics-consent.cjs");
function harness(saved="off"){
 let init=0,events=[],calls=[],state=saved;
 const bridge={async getState(){calls.push(["restore-local"]);return state;},async setState(next){calls.push(["state",next]);state=next;if(next==="on")init++;return true;},async record(...args){events.push(args);return true;}};
 return {api:createAnalytics({bridge}),events,calls,init:()=>init,state:()=>state};
}
test("default off: no SDK init or provider event, including malicious inputs",async()=>{
 let h=harness();
 await h.api.restore(); assert.equal(h.api.getState(),"off");
 await h.api.screen("home");await h.api.action("open");await h.api.action({name:"Synthetic Member"});
 assert.equal(h.init(),0);assert.deepEqual(h.events,[]);assert.deepEqual(h.calls,[["restore-local"]]);
});
test("explicit opt in, whitelist and no second argument or object transmits private data",async()=>{
 let h=harness();await h.api.restore();
 assert.equal(await h.api.choose("on"),true);
 assert.equal(h.init(),1);
 await h.api.screen("home",{program:"Private worship",name:"Synthetic Name"});
 await h.api.screen("home");
 await h.api.screen("https://example.test/#secret");
 await h.api.action("create",{attendance:77});
 await h.api.action("Private name");await h.api.action({program:"secret"});await h.api.screen("constructor");
 assert.deepEqual(h.events,[["app_visit",null],["screen","dashboard"],["action","create"]]);
 assert(!JSON.stringify(h.events).includes("Private"));
});
test("opt out stops event delivery immediately, persists no-network test mode",async()=>{
 let h=harness();await h.api.restore();await h.api.choose("on");
 let off=h.api.choose("test");
 await Promise.all([h.api.action("share"),h.api.screen("preview"),off]);
 assert.equal(h.state(),"test");assert.deepEqual(h.events,[["app_visit",null]]);
 await h.api.choose("off");await h.api.action("open");assert.equal(h.state(),"off");assert.equal(h.events.length,1);
});
test("new process restoring test or off never initializes SDK",async()=>{
 for(const state of ["test","off","unknown"]){let h=harness(state);await h.api.restore();await h.api.action("create");assert.equal(h.init(),0);assert.deepEqual(h.events,[]);}
});
test("previous explicit on restored only once",async()=>{
 let h=harness("on");await h.api.restore();await h.api.restore();await h.api.screen("list");assert.equal(h.init(),1);assert.deepEqual(h.events,[["app_visit",null],["screen","program_list"]]);
});
test("failed bridge and missing private provider fail closed",async()=>{
 let h=createAnalytics({bridge:{async getState(){return "off"},async setState(){throw Error("not configured")}}});await h.restore();assert.equal(await h.choose("on"),false);assert.equal(h.getState(),"off");assert.equal(await h.action("open"),false);
 assert.equal(createAnalytics().available(),false);
 assert.equal(safeScreen("__proto__"),null);assert.equal(safeAction("unknown"),null);
});
test("optional provider build disabled by default",()=>{
 const fn=require("./app.config.js");const cfg={android:{package:"com.angelocaringal.wardplanner.nativepreview"},plugins:[]};
 const old=process.env.WARD_ENABLE_ANALYTICS_BUILD;delete process.env.WARD_ENABLE_ANALYTICS_BUILD;
 try{assert.deepEqual(fn({config:cfg}),cfg);}finally{if(old!==undefined)process.env.WARD_ENABLE_ANALYTICS_BUILD=old;}
});
test("manifest removes automatic initializer and ad ID; denies all collection by default without disturbing unrelated permissions",()=>{
 const {applyManifestPrivacy}=require("./analytics-manifest.cjs");
 const fixture={application:[{provider:[{$:{"android:name":"Existing.Provider"}},{$:{"android:name":"com.google.firebase.provider.FirebaseInitProvider"}}],"meta-data":[{$:{"android:name":"firebase_analytics_collection_enabled","android:value":"true"}},{$:{"android:name":"unrelated","android:value":"keep"}}]}],"uses-permission":[{$:{"android:name":"android.permission.INTERNET"}},{$:{"android:name":"com.google.android.gms.permission.AD_ID"}}]};
 applyManifestPrivacy(fixture);applyManifestPrivacy(fixture);
 const app=fixture.application[0],meta=Object.fromEntries(app["meta-data"].map(x=>[x.$["android:name"],x.$["android:value"]]));
 assert.equal(meta.firebase_analytics_collection_enabled,"false");assert.equal(meta.google_analytics_automatic_screen_reporting_enabled,"false");assert.equal(meta.google_analytics_adid_collection_enabled,"false");
 assert.equal(meta.google_analytics_default_allow_analytics_storage,"false");assert.equal(meta.google_analytics_default_allow_ad_storage,"false");assert.equal(meta.google_analytics_default_allow_ad_user_data,"false");assert.equal(meta.google_analytics_default_allow_ad_personalization_signals,"false");assert.equal(meta.unrelated,"keep");
 assert.equal(app.provider.filter(x=>x.$["android:name"]==="com.google.firebase.provider.FirebaseInitProvider").length,1);
 assert.equal(app.provider.find(x=>x.$["android:name"]==="com.google.firebase.provider.FirebaseInitProvider").$["tools:node"],"remove");
 assert.equal(fixture["uses-permission"].find(x=>x.$["android:name"]==="com.google.android.gms.permission.AD_ID").$["tools:node"],"remove");
 assert(fixture["uses-permission"].some(x=>x.$["android:name"]==="android.permission.INTERNET"));
});
