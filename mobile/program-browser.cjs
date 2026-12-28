'use strict';
const PAGE_SIZE=6;
const fold=(value)=>String(value??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLocaleLowerCase().trim();
function searchPrograms(programs,query,describe){const needle=fold(query).replace(/\s+/g,' '),terms=needle.split(' ').filter(Boolean);return terms.length?programs.filter(p=>{const fields=describe(p).map(fold);return fields.join(' ').includes(needle)||fields.some(field=>terms.every(term=>field.includes(term)));}):programs.slice();}
function paginate(programs,page,size=PAGE_SIZE){const count=programs.length,pages=Math.max(1,Math.ceil(count/size));const current=Math.min(pages,Math.max(1,Number.isFinite(page)?Math.floor(page):1));const start=count?(current-1)*size+1:0;return {items:programs.slice((current-1)*size,current*size),page:current,pages,start,end:Math.min(current*size,count),count};}
const localISO=d=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
function parseDay(iso){if(!/^\d{4}-\d{2}-\d{2}$/.test(iso||''))return null;const d=new Date(iso+'T12:00');return Number.isFinite(+d)&&localISO(d)===iso?d:null;}
function moveMonth(iso,delta){const d=parseDay(iso);if(!d)return null;const next=new Date(d.getFullYear(),d.getMonth()+delta,1,12);if(next.getFullYear()<1900||next.getFullYear()>9999)return iso;const max=new Date(next.getFullYear(),next.getMonth()+1,0,12).getDate();next.setDate(Math.min(d.getDate(),max));return localISO(next);}
function monthCells(iso){const d=parseDay(iso);if(!d)return [];const first=new Date(d.getFullYear(),d.getMonth(),1,12),days=new Date(d.getFullYear(),d.getMonth()+1,0,12).getDate();const cells=Array(first.getDay()).fill(null);for(let i=1;i<=days;i++)cells.push(localISO(new Date(d.getFullYear(),d.getMonth(),i,12)));while(cells.length%7)cells.push(null);return cells;}
function agendaFor(programs,day){return programs.filter(p=>!p.archived&&p.day===day).sort((a,b)=>String(a.time||'').localeCompare(String(b.time||''))||String(a.id).localeCompare(String(b.id)));}
function eventCounts(programs){const counts=Object.create(null);for(const p of programs)if(!p.archived&&parseDay(p.day))counts[p.day]=(counts[p.day]||0)+1;return counts;}
module.exports={PAGE_SIZE,fold,searchPrograms,paginate,localISO,parseDay,moveMonth,monthCells,agendaFor,eventCounts};
