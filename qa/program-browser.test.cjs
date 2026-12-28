const assert=require('node:assert/strict');
const {searchPrograms,paginate,monthCells,moveMonth,localISO,parseDay,agendaFor,eventCounts}=require('../mobile/program-browser.cjs');
const fixture=Array.from({length:24},(_,i)=>({id:'synthetic-'+i,title:(i===20?'Devocional São':'Program '+(i+1)),day:i<3?'2027-01-03':'2027-01-'+String(i+1).padStart(2,'0'),time:i===1?'08:00':'09:00',archived:i===2,attendance:i===0?0:null}));
const before=JSON.stringify(fixture),describe=p=>[p.title,p.day,p.time,p.attendance??'not recorded'];
for(let i=1;i<=4;i++){const p=paginate(fixture,i);assert.equal(p.items.length,6);assert.equal(p.page,i);assert.equal(p.start,(i-1)*6+1);assert.equal(p.end,i*6)}
assert.equal(paginate(fixture,9).page,4);assert.equal(paginate([],3).count,0);assert.equal(paginate(fixture.slice(0,6),4).pages,1);
assert.equal(paginate(fixture.slice(0,18),4).page,3);
assert.equal(searchPrograms(fixture,'sao devocional',describe)[0].id,'synthetic-20');
assert.equal(searchPrograms(fixture,'2027-01-03 08:00',describe).length,1);
assert.equal(searchPrograms(fixture,'never exists',describe).length,0);
assert.equal(searchPrograms([{title:'QA Program 01',day:'2027-01-01'},{title:'QA Program 02',day:'2027-01-02'}],'QA Program 01',p=>[p.title,p.day]).length,1);
assert.equal(searchPrograms(fixture,'  ',describe).length,24);
const jan=monthCells('2027-01-03');assert.equal(jan.length,42);assert.equal(jan.filter(Boolean).length,31);assert.equal(jan[5],'2027-01-01');assert.equal(jan[35],'2027-01-31');assert.equal(monthCells('2028-02-01').filter(Boolean).length,29);assert.equal(monthCells('2027-02-01').filter(Boolean).length,28);
assert.equal(moveMonth('2027-01-31',1),'2027-02-28');assert.equal(moveMonth('2027-12-31',1),'2028-01-31');assert.equal(moveMonth('2027-01-01',-1),'2026-12-01');assert.equal(parseDay('2027-02-30'),null);
assert.deepEqual(agendaFor(fixture,'2027-01-03').map(p=>p.id),['synthetic-1','synthetic-0']);assert.equal(eventCounts(fixture)['2027-01-03'],2);assert.equal(agendaFor(fixture,'2027-01-31').length,0);assert.equal(JSON.stringify(fixture),before);
console.log('PASS: 24 record pagination, full-set search, accent folding, clamp/delete, 31/28/29 day calendar, year boundary, sorted selected agenda, archived exclusion, immutable source data.');
