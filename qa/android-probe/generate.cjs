const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),vm=require('node:vm');
const root=path.resolve(__dirname,'../..'),mobile=path.join(root,'mobile'),out=path.join(__dirname,'app/src/main/assets'),tmp=fs.mkdtempSync(path.join(os.tmpdir(),'ward-android-'));
fs.mkdirSync(out,{recursive:true});
const read=n=>fs.readFileSync(path.join(mobile,n),'utf8');
for(const n of ['design.js','print-frame.cjs','paper-typefaces.cjs','paper-header-metrics.cjs'])fs.writeFileSync(path.join(tmp,n),read(n));
fs.writeFileSync(path.join(tmp,'print-logo.js'),'module.exports="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aX1cAAAAASUVORK5CYII=";');
fs.writeFileSync(path.join(tmp,'print-fonts.js'),'module.exports={};');
const src=read('index.js'),art=read('art.js'),a=art.indexOf('export const original'),b=art.indexOf(';\n',a)+1;
const original=vm.runInNewContext('('+art.slice(a,b).replace('export const original =','').replace(/;\s*$/,'')+')');
const start=src.indexOf('function paperHeaderHtml'),end=src.indexOf('const shortLink',start),e=src.indexOf('const esc ='),f=src.indexOf('function markup(',e);
if(start<0||end<start||e<0||f<e)throw Error('Print renderer not found');
const pre='const {styleOf,corners,logos,useTwoColumns,churchName,churchLines}=require("./design.js");const PrintFrame=require("./print-frame.cjs"),PaperTypefaces=require("./paper-typefaces.cjs"),{compactHeaderCss}=require("./paper-header-metrics.cjs");\n';
fs.writeFileSync(path.join(tmp,'renderer.cjs'),pre+'const original='+JSON.stringify(original)+';\n'+src.slice(e,f)+src.slice(start,end)+'\nmodule.exports={printable};');
const {printable}=require(path.join(tmp,'renderer.cjs'));
(async()=>{
 for(let frame=0;frame<12;frame++)for(const half of [false,true]){
  const info={title:'Fast & Testimony',ward:'Sample Ward',stake:'Sample Stake',details:'Sunday, January 3, 2027 · 09:00',paperStyle:{frame,mark:1,header:1,columns:0,typography:frame%6}};
  const rows=Array.from({length:6},(_,i)=>({text:'ROW-'+i,html:'<section><b>ROW-'+i+'</b><div>Hymn and assignment</div></section>'}));
  const {html}=await printable(rows.map(r=>r.html).join(''),'A4',half,info,{info,rows});
  fs.writeFileSync(path.join(out,'Ward-'+frame+'-'+(half?'half':'full')+'.html'),html);
 }
})().catch(e=>{console.error(e);process.exitCode=1});
