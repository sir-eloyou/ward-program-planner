const assert=require("node:assert/strict");
const {steps,copy,routeFor,next,back,example}=require("./guided-tour.cjs");
assert.deepEqual(steps.map(s=>s.target),["new","template","assignment","share","timer","attendance"]);
assert.deepEqual(steps.map(s=>s.route),["home","templates","edit","preview","live","edit"]);
for(const s of steps)for(let l=0;l<4;l++){assert.ok(copy(s.title,l));assert.ok(copy(s.body,l));}
assert.equal(routeFor(100),"home");assert.equal(back(0),0);assert.equal(next(6),6);
const initial=()=>({id:1,ward:"",list:[{title:"",ward:"",attendance:null}],members:[],templates:[]});
const real=initial();real.ward="Real Ward";real.members=["Real member"];real.list[0].attendance=42;
const original=JSON.stringify(real);
const sample=example(initial,1);sample.list[0].attendance=17;sample.members.push("Practice");
assert.equal(JSON.stringify(real),original);assert.equal(sample.ui,1);
assert.equal(example(initial,1).members.length,0);assert.equal(example(initial,1).list[0].attendance,null);
console.log("Guided tour: six native routes, four languages, safe boundaries and isolated examples PASS");

const {animateWelcome}=require("./guided-tour.cjs");
const settle=()=>new Promise(r=>setImmediate(r));
(async()=>{
 const make=()=>{const calls=[];const mark={setValue:v=>calls.push(["mark",v])},content={setValue:v=>calls.push(["content",v])};
   const animated={timing:(v,o)=>{calls.push(["timing",v===mark?"mark":"content",o.duration,o.useNativeDriver]);return v;},sequence:()=>({start:()=>calls.push(["start"]),stop:()=>calls.push(["stop"])})};
   let listener;const accessibility=reduced=>({isReduceMotionEnabled:()=>Promise.resolve(reduced),addEventListener:(_,fn)=>{listener=fn;return{remove:()=>calls.push(["remove"])}}});
   return {calls,mark,content,animated,accessibility,reduce:()=>listener(true)};
 };
 let f=make();let stop=animateWelcome(f.animated,f.accessibility(true),f.mark,f.content);await settle();
 assert.deepEqual(f.calls,[["mark",1],["content",1]]);stop();
 f=make();stop=animateWelcome(f.animated,f.accessibility(false),f.mark,f.content);await settle();
 assert.deepEqual(f.calls,[["timing","mark",260,true],["timing","content",220,true],["start"]]);
 f.reduce();assert.deepEqual(f.calls.slice(-3),[["stop"],["mark",1],["content",1]]);stop();
 f=make();stop=animateWelcome(f.animated,{},f.mark,f.content);assert.deepEqual(f.calls,[["mark",1],["content",1]]);stop();
 f=make();stop=animateWelcome(f.animated,{isReduceMotionEnabled:()=>Promise.reject(Error("unavailable"))},f.mark,f.content);await settle();assert.deepEqual(f.calls,[["mark",1],["content",1]]);stop();
 f=make();stop=animateWelcome(f.animated,f.accessibility(false),f.mark,f.content);stop();await settle();assert.deepEqual(f.calls,[["remove"]]);
 console.log("Welcome motion: icon first, content second, native driver, reduced/failed preference static, interruption and cleanup PASS");
})().catch(e=>{console.error(e);process.exitCode=1;});
