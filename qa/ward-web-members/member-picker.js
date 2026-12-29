// The name chooser is intentionally a controlled input, not a second store.
function wpMemberNameField({label,value,onValue,names,text}){
 const id=e.useId(),root=e.useRef(null),input=e.useRef(null),list=e.useRef(null);
 const [open,setOpen]=e.useState(false),[query,setQuery]=e.useState(""),[active,setActive]=e.useState(-1),[placement,setPlacement]=e.useState({above:false,height:240});
 const norm=v=>String(v??"").normalize("NFKD").replace(/[\u0300-\u036f]/g,"").trim().toLocaleLowerCase();
 const choices=Array.from(new Map((names||[]).filter(name=>typeof name==="string"&&name.trim()).map(name=>[norm(name),name])).values()).sort((a,b)=>a.localeCompare(b));
 const needle=norm(query),matched=choices.filter(name=>norm(name).includes(needle));
 const manual=String(value??"").trim()&&!choices.some(name=>norm(name)===norm(value));
 const rows=[...matched.map(name=>({value:name,manual:false})),...(manual?[{value:String(value??""),manual:true}]:[])];
 const measure=()=>{if(!root.current)return;
  const rect=root.current.getBoundingClientRect(),visual=window.visualViewport,top=visual?.offsetTop||0,limit=top+(visual?.height||window.innerHeight);
  const below=Math.max(0,limit-rect.bottom-12),above=Math.max(0,rect.top-top-12),useAbove=below<200&&above>below;
  const height=Math.min(240,useAbove?above:below);
  setPlacement(old=>old.above===useAbove&&old.height===height?old:{above:useAbove,height});
 };
 const start=()=>{if(open)return;setQuery("");setActive(-1);setOpen(true);measure();};
 const close=()=>{setOpen(false);setActive(-1);};
 const select=row=>{onValue(row.value);close();};
 e.useEffect(()=>{if(!open)return;
  measure();
  const onOutside=event=>{if(!root.current?.contains(event.target))close()};
  const onScroll=()=>measure();
  window.addEventListener("resize",onScroll);window.addEventListener("scroll",onScroll,true);
  window.visualViewport?.addEventListener("resize",onScroll);window.visualViewport?.addEventListener("scroll",onScroll);
  document.addEventListener("pointerdown",onOutside,true);
  return()=>{window.removeEventListener("resize",onScroll);window.removeEventListener("scroll",onScroll,true);window.visualViewport?.removeEventListener("resize",onScroll);window.visualViewport?.removeEventListener("scroll",onScroll);document.removeEventListener("pointerdown",onOutside,true);};
 },[open]);
 e.useEffect(()=>{if(active<0||!list.current)return;const row=list.current.querySelector('[data-active="true"]');if(!row)return;
  const rr=row.getBoundingClientRect(),lr=list.current.getBoundingClientRect();if(rr.bottom>lr.bottom)list.current.scrollTop+=rr.bottom-lr.bottom;else if(rr.top<lr.top)list.current.scrollTop-=lr.top-rr.top;
 },[active]);
 const keyDown=event=>{
  if(event.key==="Escape"&&open){event.preventDefault();close();return;}
  if(event.key==="ArrowDown"||event.key==="ArrowUp"){event.preventDefault();if(!open){start();setActive(0);return;}setActive(i=>rows.length?(i<0?(event.key==="ArrowDown"?0:rows.length-1):(i+(event.key==="ArrowDown"?1:-1)+rows.length)%rows.length):-1);return;}
  if(event.key==="Enter"&&open&&active>=0&&rows[active]){event.preventDefault();select(rows[active]);}
 };
 return n.jsxs("div",{className:"wp-member-field",children:[
  n.jsx("label",{htmlFor:id,children:label}),
  n.jsxs("div",{ref:root,className:"hymn-search-anchor wp-member-anchor",onBlur:event=>{if(!event.currentTarget.contains(event.relatedTarget))close()},children:[
   n.jsxs("div",{className:"wp-member-input-row",children:[
    n.jsx("input",{ref:input,id,value:value??"",type:"text",autoComplete:"off",placeholder:text("Type or select a name|Mag-type o pumili ng pangalan|Isulat o pilia ang ngalan"),
      role:"combobox","aria-label":label,"aria-autocomplete":"list","aria-expanded":open,"aria-controls":open?id+"-options":undefined,"aria-activedescendant":open&&active>=0?id+"-item-"+active:undefined,
      "data-member-name-input":true,onFocus:start,onClick:start,onChange:event=>{onValue(event.target.value);setQuery(event.target.value);setActive(-1);setOpen(true);measure()},onKeyDown:keyDown}),
    n.jsx("button",{type:"button",className:"wp-member-chevron","aria-label":text("Show member names|Ipakita ang mga pangalan|Ipakita ang mga ngalan"),"aria-expanded":open,
      onMouseDown:event=>event.preventDefault(),onClick:()=>{if(open){close();return;}input.current?.focus({preventScroll:true});start()},children:n.jsx("svg",{viewBox:"0 0 20 20",width:18,height:18,fill:"none",stroke:"currentColor",strokeWidth:1.8,strokeLinecap:"round",strokeLinejoin:"round","aria-hidden":true,children:n.jsx("path",{d:open?"m5 12 5-5 5 5":"m5 8 5 5 5-5"})})})
   ]}),
   open&&n.jsxs("div",{className:"hymn-floating-results wp-member-results"+(placement.above?" hymn-above":""),style:{maxHeight:Math.max(0,placement.height),visibility:placement.height<64?"hidden":"visible"},children:[
    n.jsx("small",{"aria-live":"polite",children:text("Saved member names|Mga naka-save na pangalan|Mga gitipig nga ngalan")+" · "+matched.length}),
    !rows.length&&n.jsx("small",{children:text("No saved names match. Type a name directly.|Walang tugmang pangalan. Mag-type ng pangalan.|Walay motakdo. Isulat ang ngalan.")}),
    n.jsx("div",{role:"listbox",id:id+"-options","aria-label":text("Member names|Mga pangalan|Mga ngalan"),ref:list,className:"wp-member-list",children:rows.map((row,index)=>n.jsxs("button",{type:"button",role:"option",id:id+"-item-"+index,tabIndex:-1,className:"hymnResult wp-member-option"+(row.manual?" wp-member-manual":""),"data-active":active===index,"aria-selected":!row.manual&&norm(value)===norm(row.value),onMouseDown:event=>event.preventDefault(),onClick:()=>select(row),children:[
      n.jsx("span",{children:row.manual?text("Use typed name|Gamitin ang inilagay na pangalan|Gamita ang gisulat nga ngalan")+": "+row.value:row.value}),
      !row.manual&&norm(value)===norm(row.value)&&n.jsx("svg",{viewBox:"0 0 20 20",width:18,height:18,fill:"none",stroke:"currentColor",strokeLinecap:"round",strokeLinejoin:"round",strokeWidth:2,"aria-hidden":true,children:n.jsx("path",{d:"m4 10 4 4 8-8"})})
    ]},(row.manual?"manual-":"saved-")+row.value))})
   ]})
  ]})
 ]});
}
