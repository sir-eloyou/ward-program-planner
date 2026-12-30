// Paper layout v2: original share payload is still read; new optional heading
// fields are public metadata and validated as text, never markup or URLs.
function wardPaperModern(program){const s=Paper.styleOf(program);return !!(s.header||s.columns!==1||s.frame>6||s.mark>6)}
function wardPaperClass(program){return wardPaperModern(program)?" ward-paper-modern ward-paper-frame-"+Paper.styleOf(program).frame:""}
function wardShareInfo(doc){const p=doc.paperInfo;return {title:doc.title,ward:p&&typeof p.ward==="string"&&p.ward.length<=8000?p.ward:"",stake:p&&typeof p.stake==="string"&&p.stake.length<=8000?p.stake:"",details:p&&typeof p.details==="string"&&p.details.length<=8000?p.details:doc.meta}}
function wardPaperHead(j,program,info,legacy){
 const s=Paper.styleOf(program);
 if(!s.header)return legacy;
 const mark=j.jsx(v,{program,part:"mark"}),church=j.jsx("div",{className:"paper-church-name",role:"group","aria-label":Paper.churchName,children:Paper.churchLines(s.typography).map((line,i)=>j.jsx("span",{className:"paper-church-line line-"+(i+1),"aria-hidden":true,children:line},i))});
 const unit=j.jsxs("div",{className:"paper-unit-name",children:[info.ward&&j.jsx("div",{className:"paper-ward-name",children:info.ward}),info.stake&&j.jsx("div",{className:"paper-stake-name",children:info.stake})]});
 const meta=j.jsxs("div",{className:"paper-meta-block",children:[j.jsx("h2",{className:"paper-actual-title",children:info.title}),info.details&&j.jsx("div",{className:"paper-date-meta",children:info.details}),info.attendance&&j.jsx("div",{className:"attendance-output",children:info.attendance}),info.notice&&j.jsx("small",{children:info.notice})]});
 const identity=j.jsxs("div",{className:"paper-head-horizontal",children:[mark,j.jsxs("div",{className:"paper-head-identity",children:[church,unit]})]});
 const children=s.header===2?[identity,meta]:s.header===3?[church,unit,mark,meta]:s.header===4?[j.jsxs("div",{className:"paper-head-split",children:[identity,meta]})]:s.header===5?[meta,j.jsx("hr",{"aria-hidden":true}),j.jsxs("div",{className:"paper-head-first",children:[church,j.jsxs("div",{className:"paper-head-unitwide",children:[mark,unit]})]})]:[mark,church,j.jsx("hr",{"aria-hidden":true}),unit,meta];
 return j.jsxs(j.Fragment,{children:[j.jsx(v,{program,part:"frame"}),j.jsxs("header",{className:"paper-heading paper-heading-"+s.header+" paper-type-"+s.typography,children})]});
}
function wardPaperBody(j,program,rows,weights,info={}){
 const style=Paper.styleOf(program),two=Paper.useTwoColumns(style,weights,info);
 // Legacy not wrapped unless an explicit/new choice requires modern rendering.
 if(!wardPaperModern(program))return rows;
 return j.jsx("div",{className:"ward-paper-body"+(two?" ward-paper-two":""),"data-paper-columns":two?2:1,children:rows.map((row,i)=>j.jsx("div",{className:"ward-paper-item",children:row},i))});
}
function WardPaperPicker({jsx:j,React,program,t,onChange,title,info}){
 const [tab,setTab]=React.useState("header"),s=Paper.styleOf(program);
 const labels={header:"Header",frame:"Border",mark:"Icon",columns:"Columns",typography:"Type"},options={header:Paper.headers,frame:Paper.frames,mark:Paper.marks,columns:Paper.columnOptions,typography:Paper.typographyOptions}[tab];
 const thumb=i=>{
  if(tab==="typography")return j.jsx("span",{className:"paper-mini-type type-"+i,"aria-hidden":true,children:i===2?"Ag":"Aa"});
  if(tab==="header"||tab==="columns")return j.jsx("span",{className:"paper-mini-"+tab+" mini-"+i,"aria-hidden":true,children:[0,1,2,3].map(n=>j.jsx("i",{},n))});
  const opt=tab==="mark"?Paper.logos[i]:i===0?originalCorner():Paper.corners[i];
  return j.jsx("span",{"aria-hidden":true,className:tab==="mark"?"mark-sample":"frame-sample frame-"+i,children:opt||tab==="mark"&&i===0?j.jsx("img",{alt:"",src:opt?"data:image/svg+xml;charset=utf-8,"+encodeURIComponent(opt):"/church-symbol.png"}):tab==="mark"?"—":null});
 };
 return j.jsxs("div",{id:"preview-design-options",className:"paper-options preview-design-options ward-compact-picker",children:[
  j.jsxs("div",{className:"paper-live-choice",children:[j.jsx("span",{className:"paper-mini-live","aria-hidden":true,children:j.jsx(v,{program,part:"mark"})}),j.jsxs("div",{children:[j.jsx("b",{children:t("Live preview|Live na preview|Live nga preview")}),j.jsx("strong",{children:Paper.headers[s.header]}),j.jsx("small",{children:Paper.frames[s.frame]+" · "+Paper.marks[s.mark]+" · "+Paper.columnOptions[s.columns]+" · "+Paper.typographyOptions[s.typography]}),j.jsx("small",{children:t("Changes appear on the paper below.|Makikita sa papel sa ibaba.|Makita sa papel sa ubos.")})]})]}),
  j.jsx("div",{className:"paper-picker-tabs",role:"tablist","aria-label":t("Program design|Disenyo ng programa|Disenyo sa programa"),children:Object.entries(labels).map(([key,label])=>j.jsx("button",{type:"button",role:"tab","aria-selected":tab===key,tabIndex:tab===key?0:-1,onClick:()=>setTab(key),onKeyDown:event=>{if(!["ArrowLeft","ArrowRight","Home","End"].includes(event.key))return;event.preventDefault();const ids=Object.keys(labels),i=ids.indexOf(tab);const index=event.key==="Home"?0:event.key==="End"?ids.length-1:(i+ids.length+(event.key==="ArrowRight"?1:-1))%ids.length;const tabs=event.currentTarget.parentElement;setTab(ids[index]);requestAnimationFrame(()=>tabs?.children[index]?.focus())},children:label},key))}),
  j.jsx("p",{className:"paper-picker-selected",children:options[s[tab]]+" · "+options.length+" options"}),
  j.jsx("div",{className:"paper-picker-grid",role:"tabpanel",children:options.map((label,i)=>j.jsxs("button",{type:"button","aria-pressed":s[tab]===i,onClick:()=>onChange(tab,i),children:[thumb(i),j.jsx("span",{children:label}),s[tab]===i&&j.jsx("small",{className:"paper-selected-indicator",children:"Selected"})]},i))}),
  tab==="typography"&&s.header===0&&j.jsx("small",{children:"Original layout keeps its original typography. Select a modern layout to use these styles."}),
  tab==="columns"&&j.jsx("small",{children:"Auto uses two columns for longer agendas. Half-page and conductor scripts stay in one column for readability."})
 ]});
}
async function wardPaperPdf(doc){
 const fontFiles=[["Meeting","/meeting.ttf"],["WardLora","/assets/ward-type-lora-9eeea69b34ba.ttf"],["WardSans","/assets/ward-type-sans-4f3cdab5acc1.ttf"],["WardSemi","/assets/ward-type-semi-1c5cc1a213f6.ttf"],["WardBold","/assets/ward-type-bold-5657e4ac5604.ttf"]];
 const [{jsPDF},...fontBytes]=await Promise.all([il(()=>import("./jspdf-mobile-preview-a398cf6d98d9.js").then(e=>(e.t(),e.n)),[]),...fontFiles.map(([name,url])=>fetch(url).then(r=>{if(!r.ok)throw Error("Paper font unavailable");return r.arrayBuffer()}))]);
 const pdf=new jsPDF({unit:"pt",format:"a4",compress:true});fontFiles.forEach(([name],i)=>{pdf.addFileToVFS(name+".ttf",ol(new Uint8Array(fontBytes[i])));pdf.addFont(name+".ttf",name,"normal")});pdf.setFont("Meeting");
 const style=Paper.styleOf(doc),info=wardShareInfo(doc),{frame,mark}=style,corner=frame?Paper.corners[frame]:S;
 const images=await Promise.all([mark===6?null:mark?y(Paper.logos[mark],80,80):fetch(C).then(r=>r.arrayBuffer()).then(a=>new Uint8Array(a)),...[[1,1],[-1,1],[1,-1],[-1,-1]].map(([x,z])=>corner?y(corner,82,82,x,z):null)]);
 const W=pdf.internal.pageSize.getWidth(),H=pdf.internal.pageSize.getHeight(),margin=54,bottom=H-52,bodyWidth=W-margin*2,gap=20;
 function drawFrame(){
  pdf.setDrawColor("#284c61").setLineWidth(.8);
  if([6,9,10].includes(frame)){pdf.line(25,22,W-25,22).line(25,H-22,W-25,H-22)}else pdf.rect(22,22,W-44,H-44);
  if(![1,6,8,9,10].includes(frame))pdf.setDrawColor("#b58a46").setLineWidth(.5).rect(26,26,W-52,H-52);
  if([9,10].includes(frame)){pdf.setDrawColor("#b58a46").setLineWidth(.5).line(30,27,W-30,27).line(30,H-27,W-30,H-27);if(frame===10)pdf.line(22,40,22,H-40).line(W-22,40,W-22,H-40)}
  for(let i=0;i<4;i++)if(images[i+1])pdf.addImage(images[i+1],"PNG",i%2?W-58:24,i>=2?H-58:24,34,34,"paper-corner-"+i,"FAST");
 }
 function write(str,size,col,left,top,width,align="left",font="Meeting"){
  if(!str)return top;const enc=/^[\u0000-\u024f\u2000-\u206f]*$/.test(str)?font:"Meeting";pdf.setFont(enc).setFontSize(size).setTextColor(col);
  for(const line of pdf.splitTextToSize(String(str),width)){if(top+size*1.4>bottom){pdf.addPage();drawFrame();top=57;}pdf.text(line,align==="center"?left+width/2:align==="right"?left+width:left,top,{align});top+=size*1.35}
  return top;
 }
 function drawMark(x,y,size){if(!images[0])return 0;const h=mark?size:size*1.4;pdf.addImage(images[0],"PNG",x,y,size,h,"paper-mark","FAST");return h}
 const titleFont=style.typography===1?"WardBold":"WardLora",outerFont=style.typography===2?"WardLora":style.typography===1?"WardSans":"WardSemi";
 function writeChurch(left,top,width,align,small=false){
  const sizes=small?[9.5,15,9.5]:[10.5,20,10.5];
  const lines=Paper.churchLines(style.typography);
  let pos=write(lines[0],sizes[0],"#173651",left,top,width,align,outerFont);
  // jsPDF places each text at its baseline, not the top of its font box.
  // Add explicit ascent clearance going from small to large type.
  pos=write(lines[1],sizes[1],"#173651",left,pos+sizes[1]*.6+2,width,align,titleFont);
  pos=write(lines[2],sizes[2],"#173651",left,pos,width,align,outerFont);
  return pos+6;
 }
 function writeUnit(left,top,width,align){top=write(info.ward,19,"#173651",left,top,width,align,titleFont);return write(info.stake,10.5,"#52697a",left,top,width,align,"WardSans")}
 function writeMeta(left,top,width,align,size=16){top=write(doc.title,size,"#173651",left,top,width,align,titleFont);return write(info.details,10.5,"#52697a",left,top,width,align,"WardSans")}
 function header(first){
  drawFrame();let top=57;
  if(!first){top=write(info.ward||doc.title,11,"#294e63",margin,top,bodyWidth,"left",titleFont);pdf.setDrawColor("#b58a46").line(margin,top,W-margin,top);return top+15}
  if(!style.header){if(images[0])top+=drawMark(W/2-26,top-12,52)+12;top=write(doc.title,20,"#173651",margin,top,bodyWidth,"center");top=write(doc.meta,10.5,"#52697a",margin,top,bodyWidth,"center")}
  else if(style.header===2){
   const markWidth=images[0]?64:0;drawMark(margin,top-10,48);
   let h=writeChurch(margin+markWidth,top,bodyWidth-markWidth,"left");
   h=writeUnit(margin+markWidth,h+5,bodyWidth-markWidth,"left");
   top=Math.max(h,top+(images[0]?68:0))+10;top=writeMeta(margin,top,bodyWidth,"left");
  }else if(style.header===4&&info.ward.length<95&&info.stake.length<95&&doc.title.length<90&&info.details.length<120){
   const half=(bodyWidth-gap)/2,markWidth=images[0]?42:0;drawMark(margin,top-10,32);
   let left=writeChurch(margin+markWidth,top,half-markWidth,"left",true);left=writeUnit(margin+markWidth,left+5,half-markWidth,"left");
   const right=writeMeta(margin+half+gap,top+7,half,"right",15);
   pdf.setDrawColor("#b58a46").line(margin+half+gap/2,top-10,margin+half+gap/2,Math.max(left,right)-5);top=Math.max(left,right)+12;
  }else if(style.header===5){
   top=writeMeta(margin,top,bodyWidth,"center",22)+6;pdf.setDrawColor("#b58a46").line(margin,top,W-margin,top);top+=17;
   if(info.ward.length<95&&info.stake.length<95&&top<bottom-160){const half=(bodyWidth-gap)/2,markWidth=images[0]?42:0;drawMark(margin+half+gap,top-8,32);const a=writeChurch(margin,top,half,"left",true),b=writeUnit(margin+half+gap+markWidth,top+6,half-markWidth,"left");top=Math.max(a,b)+10}
   else{top=writeChurch(margin,top,bodyWidth,"center",true);if(images[0])top+=drawMark(W/2-19,top,38)+9;top=writeUnit(margin,top,bodyWidth,"center")}
  }else{
   if(style.header===1&&images[0])top+=drawMark(W/2-25,top-10,50)+12;
   top=writeChurch(margin,top,bodyWidth,"center",style.header===4);
   if(style.header===4&&images[0])top+=drawMark(W/2-19,top,38)+8;
   top=writeUnit(margin,top+8,bodyWidth,"center");
   if(style.header===3&&images[0])top+=drawMark(W/2-19,top,38)+10;
   top=writeMeta(margin,top+8,bodyWidth,"center");
  }
  if(top>bottom-24){pdf.addPage();drawFrame();top=57;}pdf.setDrawColor("#b58a46").setLineWidth(.5).line(margin,top,W-margin,top);return top+14;
 }
 const two=Paper.useTwoColumns(style,doc.rows.map(row=>row.join(" ")),{script:doc.script}),ncols=two?2:1,colWidth=(bodyWidth-(ncols-1)*gap)/ncols;
 const content=doc.rows.map(([label,value])=>{
  pdf.setFont("Meeting").setFontSize(10.5);const a=pdf.splitTextToSize(label,colWidth),b=pdf.splitTextToSize(value,colWidth);
  return {lines:[...a.map(text=>({text,color:"#245472"})),...b.map(text=>({text,color:"#172b3d"}))]};
 });
 let start=header(true),col=0,top=start;
 const step=14.2;
 function nextColumn(){
  if(++col<ncols){top=start;return}pdf.addPage();col=0;start=header(false);top=start
 }
 // For a one-page handout choose a balanced contiguous split where possible.
 const total=content.reduce((a,r)=>a+r.lines.length*step+7,0),available=bottom-start;
 let splitAt=content.length;
 if(two&&content.length>1&&total<=available*2){const groups=Paper.splitRows(content,row=>row.lines.length*step+7);if(groups.every(group=>group.reduce((a,row)=>a+row.lines.length*step+7,0)<=available))splitAt=groups[0].length}
 content.forEach((row,i)=>{
  if(i===splitAt&&col===0)nextColumn();
  const height=row.lines.length*step+7;if(top+height>bottom&&height<=bottom-start)nextColumn();
  for(const line of row.lines){if(top+step>bottom)nextColumn();pdf.setFont("Meeting").setFontSize(10.5).setTextColor(line.color);pdf.text(line.text,margin+col*(colWidth+gap),top);top+=step}
  top+=7;
 });
 return new File([pdf.output("blob")],doc.script?"conducting-script.pdf":"program.pdf",{type:"application/pdf"});
}
