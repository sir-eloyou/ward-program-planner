"use strict";
const SCREENS = Object.freeze({home:"dashboard",list:"program_list",templates:"templates",settings:"settings",edit:"editor",preview:"preview",live:"workspace"});
const ACTIONS = new Set(["create","duplicate","open","preview","export","share","navigate"]);
const STATES = new Set(["off","on","test"]);
function safeScreen(route) {
  return typeof route==="string" && Object.prototype.hasOwnProperty.call(SCREENS,route) ? SCREENS[route] : null;
}
function safeAction(action) {return typeof action==="string" && ACTIONS.has(action) ? action : null;}
function createAnalytics({bridge,onError=()=>{}}={}) {
  let state="off",ready=false,booted=false,started=false,serial=Promise.resolve(),generation=0,lastScreen=null;
  const run=fn=>{ const task=serial.then(fn);serial=task.catch(()=>{});return task;};
  const safe=fn=>run(async()=>{try{return await fn();}catch{onError();return false;}});
  function send(kind,value) {const g=generation;return safe(async()=>{
    if(!ready||state!=="on"||generation!==g)return false;
    if(kind==="app_visit" && value===undefined){await bridge.record("app_visit",null);return true;}
    if(kind==="screen"&&typeof value==="string"&&Object.values(SCREENS).includes(value)){await bridge.record("screen",value);return true;}
    if(kind==="action"&&safeAction(value)){await bridge.record("action",value);return true;}
    return false;
  });}
  const api={
    available:()=>!!bridge,
    getState:()=>state,
    async restore(){
      if(booted)return state;booted=true;
      if(!bridge)return state;
      const g=generation;await safe(async()=>{const saved=await bridge.getState();if(g!==generation)return false;state=STATES.has(saved)?saved:"off";ready=false;
        if(state==="on"){const ok=await bridge.setState("on");if(g!==generation)return false;ready=ok===true;if(!ready)state="off";}
      });
      if(ready&&state==="on"&&!started){started=true;await send("app_visit");}
      return state;
    },
    async choose(next){
      if(!STATES.has(next)||!bridge)return false;
      const g=++generation;state="off";ready=false;lastScreen=null;started=false;
      let ok=await safe(async()=>{const result=await bridge.setState(next);if(g!==generation)return false;if(result!==true)return false;state=next;ready=next==="on";return true;});
      if(ok&&state==="on"&&!started){started=true;await send("app_visit");}
      return !!ok;
    },
    screen(route){let value=safeScreen(route);if(!value||value===lastScreen||!ready||state!=="on")return Promise.resolve(false);
      lastScreen=value;return send("screen",value);},
    action(value){if(!safeAction(value)||!ready||state!=="on")return Promise.resolve(false);return send("action",value);}
  };
  return Object.freeze(api);
}
module.exports={createAnalytics,safeScreen,safeAction};
