function ga({i:item,l:editLanguage,programLanguage=editLanguage,save,t,manual}) {
    const [query,setQuery]=Ca.useState(""),[focused,setFocused]=Ca.useState(false),[all,setAll]=Ca.useState(false),[page,setPage]=Ca.useState(0),[above,setAbove]=Ca.useState(false),[popHeight,setPopHeight]=Ca.useState(240);
    const anchor=Ca.useRef(null),blurTimer=Ca.useRef(null);
    const edition=Number.isInteger(item.hymnEdition)&&item.hymnEdition>=0&&item.hymnEdition<D.length?String(item.hymnEdition):"match";
    const lang=edition==="match"?programLanguage:Number(edition);
    const resolved=ee(item,programLanguage),bik=bikolEntry(item);
    const normalized=wa(query).replace(/^#/,"");
    const regular=hymnMatches(normalized,lang===3?0:lang,!all);
    const rows=lang===3?bikolSearch(query).map(entry=>({id:entry.id,bikol:true,number:String(entry.number),title:entry.title,entry,source:entry.source})):regular.map(entry=>{
      const index=entry[lang]?lang:entry.findIndex(Boolean);
      return {id:entry[0][0],bikol:false,number:entry[index][0],title:entry[index][1],entry,index};
    });
    const pages=Math.max(1,Math.ceil(rows.length/15)),current=Math.min(page,pages-1),visible=rows.slice(current*15,(current+1)*15);
    const close=()=>{clearTimeout(blurTimer.current);setFocused(false)};
    const measure=target=>{
      if(!target?.getBoundingClientRect)return;
      const rect=target.getBoundingClientRect(),viewport=globalThis.visualViewport,top=viewport?.offsetTop||0,bottom=top+(viewport?.height||globalThis.innerHeight||800);
      const below=Math.max(0,bottom-rect.bottom-8),up=Math.max(0,rect.top-top-8),preferAbove=below<240&&up>below;
      setAbove(preferAbove);setPopHeight(Math.min(240,preferAbove?up:below));
    };
    const open=event=>{clearTimeout(blurTimer.current);setFocused(true);measure(event?.currentTarget||anchor.current)};
    Ca.useEffect(()=>{
      if(!focused||!anchor.current?.getBoundingClientRect)return;
      const move=()=>measure(anchor.current);
      const target=globalThis.visualViewport;
      move();target?.addEventListener("resize",move);target?.addEventListener("scroll",move);
      globalThis.addEventListener?.("resize",move);globalThis.addEventListener?.("scroll",move,true);
      return()=>{target?.removeEventListener("resize",move);target?.removeEventListener("scroll",move);globalThis.removeEventListener?.("resize",move);globalThis.removeEventListener?.("scroll",move,true)};
    },[focused]);
    const hide=()=>{clearTimeout(blurTimer.current);blurTimer.current=setTimeout(()=>setFocused(false),200)};
    Ca.useEffect(()=>()=>clearTimeout(blurTimer.current),[]);
    const changeEdition=value=>{
      if(value==="match")delete item.hymnEdition;else item.hymnEdition=Number(value);
      item.stale=item.script.map(Boolean);setQuery("");setPage(0);setAll(false);close();save();
    };
    const choose=async row=>{
      if(row.bikol){
        if(hasHymn(item)&&bik?.id!==row.entry.id&&!(await confirm(t("Use this Bikol hymn? Existing other-edition details are kept."))))return;
        selectBikol(item,row.entry);
        if(edition==="match")delete item.hymnEdition;
      }else{
        if(hasHymn(item)&&!(await confirm(t("Replace hymn details in all languages?|Palitan ang himno sa lahat ng wika?|Ilisan ang himno sa tanang pinulongan?"))))return;
        item.num=row.entry.map(value=>value?.[0]||"");
        item.text=row.entry.map(value=>value?.[1]||"");
        if(edition==="match")delete item.hymnEdition;
        item.stale=item.script.map(Boolean);
      }
      setQuery("");setPage(0);close();save();
    };
    const searchLabel=lang===3?t("Search Bikol hymns by number or title"):t("Search hymns by number or title|Hanapin ang himno sa numero o pamagat|Pangitaa ang himno pinaagi sa numero o titulo");
    const results=focused&&(normalized||lang===3)&&W.jsxs("div",{className:"hymn-floating-results"+(above?" hymn-above":""),style:{maxHeight:Math.max(0,popHeight),visibility:popHeight<64?"hidden":"visible"},role:"region","aria-label":t("Hymn suggestions|Mga mungkahing himno|Mga sugyot nga himno"),onFocusCapture:()=>{clearTimeout(blurTimer.current);setFocused(true)},onBlurCapture:hide,children:[
      W.jsx("small",{children:t("Matches|Mga resulta|Mga resulta")+": "+rows.length+" · "+t("Page|Pahina|Panid")+" "+(current+1)+"/"+pages}),
      !rows.length&&W.jsx("small",{children:t("No match. Enter manually below.|Walang resulta. I-type sa ibaba.|Walay resulta. Isulat sa ubos.")}),
      ...visible.map(row=>W.jsxs("button",{type:"button",className:"hymnResult",onMouseDown:event=>event.preventDefault(),onClick:()=>choose(row),children:[
        W.jsx("strong",{children:"#"+row.number+" "+row.title}),
        W.jsx("small",{children:row.bikol?D[3]:D[row.index]})
      ]},row.id)),
      pages>1&&W.jsxs("div",{className:"buttons",children:[
        W.jsx("button",{type:"button",className:"outline",disabled:current===0,onMouseDown:event=>event.preventDefault(),onClick:()=>setPage(current-1),children:t("Previous page|Nakaraang pahina|Miaging panid")}),
        W.jsx("button",{type:"button",className:"outline",disabled:current+1>=pages,onMouseDown:event=>event.preventDefault(),onClick:()=>setPage(current+1),children:t("Next page|Susunod na pahina|Sunod nga panid")})
      ]})
    ]});
    return W.jsxs("div",{className:"lookup compact-hymn-picker",children:[
      W.jsxs("label",{children:[t("Hymn edition|Edisyon ng himno|Edisyon sa himno"),
        W.jsxs("select",{"aria-label":t("Hymn edition|Edisyon ng himno|Edisyon sa himno"),value:edition,onChange:event=>changeEdition(event.target.value),children:[
          W.jsx("option",{value:"match",children:t("Match program language|Itugma sa wika ng programa|Ipares sa pinulongan sa programa")}),
          ...D.map((name,index)=>W.jsx("option",{value:String(index),children:name},index))
        ]})
      ]}),
      W.jsxs("div",{className:"hymn-selected",children:[
        W.jsx("strong",{children:resolved.title?((resolved.number?"#"+resolved.number+" · ":"")+resolved.title):t("No hymn selected|Wala pang napiling himno|Wala pay napili nga himno")}),
        resolved.title&&W.jsx("small",{children:resolved.edition+(resolved.fallback?" · "+t("No local entry. Showing|Walang lokal na entry. Ipinapakita ang|Walay lokal nga entry. Gipakita ang")+" "+resolved.fallback:"")}),
        resolved.source&&W.jsx("a",{className:"link",href:resolved.source,target:"_blank",rel:"noopener noreferrer",children:t("Official selected hymn source")})
      ]}),
      W.jsxs("div",{className:"hymn-search-anchor",ref:anchor,onBlurCapture:event=>{if(!event.currentTarget?.contains?.(event.relatedTarget))hide()},children:[
        W.jsx("input",{type:"search",value:query,placeholder:searchLabel,"aria-label":searchLabel,"aria-expanded":!!results,"data-hymn-search":true,onFocus:open,onClick:open,onBlur:hide,onChange:event=>{setQuery(event.target.value);setPage(0);setFocused(true)},onKeyDown:event=>{
          if(event.key==="Escape"){close();event.preventDefault()}
          if(event.key==="ArrowDown"){event.preventDefault();setFocused(true);const parent=event.currentTarget.parentElement;clearTimeout(blurTimer.current);setTimeout(()=>parent?.querySelector(".hymnResult")?.focus(),0)}
        }}),
        results
      ]}),
      W.jsxs("details",{className:"hymn-other",children:[
        W.jsx("summary",{children:t("Other editions & manual entry|Ibang edisyon at manu-manong paglalagay|Ubang edisyon ug manwal nga pagsulod")}),
        W.jsxs("div",{className:"hymn-other-fields",children:[
          W.jsx("small",{children:t("Hymn edition is independent of program language. Existing saved hymn details are not overwritten.")}),
          lang!==3&&W.jsxs("label",{children:[W.jsx("input",{type:"checkbox",checked:all,onChange:event=>{setAll(event.target.checked);setPage(0)}}),t("Include other editions in search|Isama ang ibang edisyon sa paghahanap|Iapil ang ubang edisyon sa pagpangita")]}),
          bik&&W.jsxs("div",{children:[W.jsx("strong",{children:"#"+bik.number+" · "+bik.title}),W.jsx("a",{className:"link",href:bik.source,target:"_blank",rel:"noopener noreferrer",children:t("Official selected hymn source")})]}),
          W.jsx("a",{className:"link",href:bikolManifest.source,target:"_blank",rel:"noopener noreferrer",children:t("Official Bikol hymnal source")}),
          ...D.slice(0,3).map((name,index)=>W.jsx("small",{children:name+" · "+(item.num[index]?"#"+item.num[index]+" ":"")+(item.text[index]||"—")},index)),
          editLanguage===3?W.jsx("small",{children:t("No verified Bikol edition match. Keep the original hymn or choose another.")}):manual
        ]})
      ]})
    ]});
  }
  function _a({d:data,t,roles,labels,save,display,enter}) {
    const [query,setQuery]=Ca.useState(""),[selected,setSelected]=Ca.useState(""),[expanded,setExpanded]=Ca.useState(false);
    const saved=data.members||[], assignments=data.list.flatMap(program=>[
      ...program.roles.slice(0,4).map((name,index)=>({name,role:roles[index],program})),
      ...program.items.filter(item=>!item.hidden&&![0,6,12,14,16].includes(item.k)).map(item=>({name:item.name,role:labels[item.k],program}))
    ]).filter(entry=>entry.name?.trim()).sort((a,b)=>b.program.day.localeCompare(a.program.day));
    const isSaved=name=>saved.some(value=>wa(value)===wa(name));
    const names=Ta([...saved,...assignments.map(entry=>entry.name)]).filter(name=>wa(name).includes(wa(query)));
    const history=assignments.filter(entry=>selected?wa(entry.name)===wa(selected):wa(entry.name).includes(wa(query)));
    const commitName=async name=>{
      if(isSaved(name)){
        if(!await confirm(t("Remove this saved name? Assignment history is kept.|Alisin ang naka-save na pangalan? Mananatili ang kasaysayan.|Kuhaon ang gitipig nga ngalan? Magpabilin ang kasaysayan.")))return;
        data.members=(data.members||[]).filter(value=>wa(value)!==wa(name));
      }else data.members=Ta([...(data.members||[]),name.trim()]);
      save();
    };
    const add=event=>{event?.preventDefault?.();if(query.trim()&&!isSaved(query)){commitName(query);setSelected(query.trim());setQuery("");setExpanded(true)}};
    const saveLabel=t("Save|I-save|Tipigi"),searchLabel=t("Search or add a name|Maghanap o magdagdag ng pangalan|Pangitaa o idugang ang ngalan"),historyLabel=t("Assignment history|Mga naitalagang gawain|Mga buluhaton");
    return W.jsxs("section",{className:"panel directory compact-directory",children:[
      W.jsx("h2",{children:t("Member directory|Listahan ng mga miyembro|Lista sa mga miyembro")}),
      W.jsx("small",{children:t("Save names for autocomplete.|I-save ang mga pangalan para sa mga suhestiyon.|Tipigi ang mga ngalan para sa mga sugyot.")}),
      W.jsxs("form",{className:"directory-search",onSubmit:add,children:[
        W.jsx("input",{type:"search","aria-label":searchLabel,value:query,placeholder:searchLabel,"data-directory-input":true,onChange:event=>{setQuery(event.target.value);setSelected("");setExpanded(false)}}),
        W.jsx("button",{className:"primary",type:"submit",disabled:!query.trim()||isSaved(query),children:saveLabel})
      ]}),
      W.jsx("div",{className:"directoryGrid",children:[
        W.jsxs("div",{className:"directory-names",children:[
          names.length===0&&W.jsx("small",{children:query?t("No matching names.|Walang tugmang pangalan.|Walay motakdo nga ngalan."):t("No saved names yet.|Wala pang naka-save na pangalan.|Wala pay gitipig nga ngalan.")}),
          ...names.map(name=>W.jsxs("div",{className:"directory-row",children:[
            W.jsx("button",{className:"directory-name",type:"button","aria-pressed":wa(name)===wa(selected),onClick:()=>{setSelected(name);setExpanded(true)},children:name}),
            W.jsx("button",{className:"directory-name-action",type:"button","aria-label":t(isSaved(name)?"Remove from saved names|Alisin sa listahan|Kuhaa sa lista":"Save name|I-save|Tipigi")+": "+name,title:t(isSaved(name)?"Remove from saved names|Alisin sa listahan|Kuhaa sa lista":"Save name|I-save|Tipigi"),onClick:()=>commitName(name),children:isSaved(name)?W.jsx(Ei,{}):W.jsx(ni,{})})
          ]},name))
        ]}),
        W.jsxs("div",{className:"directory-history",children:[
          W.jsx("button",{className:"directory-history-toggle",type:"button","aria-expanded":expanded,onClick:()=>setExpanded(!expanded),children:historyLabel+" ("+history.length+") "+(expanded?"▴":"▾")}),
          selected&&W.jsx("strong",{children:selected}),
          (!history.length||expanded)&&W.jsxs("div",{className:"directory-history-list",children:[
            !history.length&&W.jsx("small",{children:t("No assignments yet.|Wala pang naitalagang gawain.|Wala pay buluhaton.")}),
            ...history.map(({name,program,role},index)=>W.jsx("button",{className:"directory-history-entry",type:"button",onClick:()=>enter(program),children:program.day+" · "+display(program,data.ui)+" — "+name+" · "+t(role)},index)),
            expanded&&history.length>0&&W.jsx("small",{children:t("Includes archived meetings.|Kasama ang mga naka-archive na pulong.|Apil ang gi-archive nga mga miting.")})
          ]})
        ]})
      ]})
    ]});
  }
  