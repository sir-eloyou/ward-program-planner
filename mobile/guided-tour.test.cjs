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
