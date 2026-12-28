import React,{useState,useEffect} from "react";
import {View,Text,TextInput,Pressable,Modal,ScrollView,useWindowDimensions} from "react-native";
const {searchPrograms,paginate,localISO,parseDay,moveMonth,monthCells,agendaFor,eventCounts}=require("./program-browser.cjs");
const navy="#153650",ink="#173651",blue="#195176",gold="#e9c588",edge="#c5d2da",soft="#e3edf3",muted="#526b7d",white="#fff";
const text={fontFamily:"Source",fontSize:15,color:ink,minWidth:0,flexShrink:1,includeFontPadding:false};
const strong={...text,fontFamily:"SourceSemibold"};
const panel={backgroundColor:white,borderWidth:1,borderColor:edge,borderRadius:11};
const title={...text,fontFamily:"Lora",fontSize:20,lineHeight:27};
const tr=(locale,...values)=>values[locale]||values[0];
const labels=(lang)=>({
list:tr(lang,"List","Listahan","Listahan","Listahan"),grid:tr(lang,"Grid","Grid","Grid","Grid"),
query:tr(lang,"Search programs…","Maghanap ng programa…","Pangitaa ang programa…","Maghanap nin programa…"),
noResults:tr(lang,"No matching programs.","Walang katugmang programa.","Walay miangay nga programa.","Mayong tugmang programa."),
empty:tr(lang,"No programs here yet.","Wala pang programa rito.","Wala pay programa dinhi.","Mayo pang programa digdi."),
previous:tr(lang,"Previous","Nakaraan","Miagi","Nakaagi"),next:tr(lang,"Next","Susunod","Sunod","Masunod"),
programs:tr(lang,"programs","mga programa","mga programa","mga programa"),
program:tr(lang,"program","programa","programa","programa"),
of:tr(lang,"of","sa","sa","sa"),clear:tr(lang,"Clear search","Burahin ang paghahanap","Hawani ang pagpangita","Haleon an paghanap"),
menu:tr(lang,"Program actions","Mga aksyon sa programa","Mga aksyon sa programa","Mga aksyon sa programa"),
close:tr(lang,"Close","Isara","Sirado","Isara"),
month:tr(lang,"Month planner","Buwanang plano","Plano sa bulan","Plano sa bulan"),
previousMonth:tr(lang,"Previous month","Nakaraang buwan","Miaging bulan","Nakaaging bulan"),
nextMonth:tr(lang,"Next month","Susunod na buwan","Sunod nga bulan","Masunod na bulan"),
today:tr(lang,"Today","Ngayon","Karon","Ngonyan"),
days:tr(lang,"Days with programs","Mga araw na may programa","Mga adlaw nga adunay programa","Mga aldaw na may programa"),
noDay:tr(lang,"No programs on this date.","Walang programa sa petsang ito.","Walay programa niining petsa.","Mayong programa sa aldaw na ini."),
add:tr(lang,"Add program","Magdagdag ng programa","Pagdugang og programa","Magdugang nin programa"),
choose:tr(lang,"Choose program type","Pumili ng uri ng programa","Pilia ang matang sa programa","Magpili nin klase nin programa"),
largeText:tr(lang,"List layout for larger text","Listahan para sa malaking teksto","Listahan alang sa dagkong teksto","Listahan para sa dakulang teksto"),
});
const months=[
["January","February","March","April","May","June","July","August","September","October","November","December"],
["Enero","Pebrero","Marso","Abril","Mayo","Hunyo","Hulyo","Agosto","Setyembre","Oktubre","Nobyembre","Disyembre"],
["Enero","Pebrero","Marso","Abril","Mayo","Hunyo","Hulyo","Agosto","Septiyembre","Oktubre","Nobyembre","Disyembre"],
["Enero","Pebrero","Marso","Abril","Mayo","Hunyo","Hulyo","Agosto","Setyembre","Oktubre","Nobyembre","Disyembre"]];
const weekdays=[
["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],
["Linggo","Lunes","Martes","Miyerkules","Huwebes","Biyernes","Sabado"],
["Domingo","Lunes","Martes","Miyerkules","Huwebes","Biyernes","Sabado"],
["Domingo","Lunes","Martes","Miyerkoles","Huwebes","Biyernes","Sabado"]];
const monthName=(d,lang)=>months[lang]?.[d.getMonth()]||months[0][d.getMonth()];
const weekName=(d,lang)=>weekdays[lang]?.[d.getDay()]||weekdays[0][d.getDay()];
const dateText=(iso,lang)=>{const d=parseDay(iso);return d?weekName(d,lang)+", "+monthName(d,lang)+" "+d.getDate()+", "+d.getFullYear():"—";};
function showTime(time){const m=/^(\d{1,2}):(\d{2})$/.exec(time||"");if(!m||+m[1]>23||+m[2]>59)return time||"—";return String((+m[1]%12)||12).padStart(2,"0")+":"+m[2]+(+m[1]<12?" AM":" PM");}
function Action({children,label,onPress,selected,disabled=false,solid=false,testID,style,accessibilityRole="button"}){
 return <Pressable testID={testID} accessibilityRole={accessibilityRole} accessibilityLabel={label||children} accessibilityState={{disabled,...(selected===undefined?{}:{selected})}} disabled={disabled} onPress={onPress} style={({pressed})=>[{minHeight:44,minWidth:44,borderRadius:8,borderWidth:1,borderColor:solid?navy:edge,backgroundColor:disabled?soft:solid?navy:white,paddingHorizontal:8,paddingVertical:8,alignItems:"center",justifyContent:"center",opacity:disabled ? .55 : pressed ? .72 : 1},style]}><Text style={[strong,{fontSize:13,textAlign:"center",color:solid?white:disabled?muted:ink}]}>{children}</Text></Pressable>;
}
function Sheet({label,visible,onClose,children,closeLabel}){
 return <Modal visible={visible} transparent animationType="fade" onRequestClose={onClose}><View accessibilityViewIsModal style={{flex:1,backgroundColor:"#10273799",justifyContent:"center",alignItems:"center",padding:20}}>
   <View testID="ward-program-action-sheet" style={[panel,{width:"100%",maxWidth:420,maxHeight:"85%",padding:14,gap:10}]}>
    <Text style={title} accessibilityRole="header">{label}</Text><ScrollView style={{flexGrow:0}} contentContainerStyle={{gap:7}}>{children}</ScrollView><Action onPress={onClose}>{closeLabel}</Action>
   </View>
 </View></Modal>;
}
function ProgramCard({program,info,variant,locale,onOpen,onMenu,L}){
 const d=parseDay(program.day),grid=variant==="grid",agenda=variant==="agenda";
 const date=d?monthName(d,locale).slice(0,3).toUpperCase():"—",weekday=d?weekName(d,locale).slice(0,3).toUpperCase():"";
 const dateBadge=!agenda&&<View testID="ward-compact-date-badge" style={{backgroundColor:soft,borderRadius:8,alignSelf:grid?"flex-start":"stretch",minWidth:grid?55:52,paddingVertical:6,paddingHorizontal:7,gap:1,justifyContent:"center",alignItems:"center",flexDirection:grid?"row":"column",flexShrink:0}}><Text style={[strong,{fontSize:11,color:blue}]}>{date}</Text><Text style={[strong,{fontSize:grid?12:22,color:ink}]}>{d?.getDate()||"—"}</Text>{!grid&&!!weekday&&<Text style={[strong,{fontSize:10,color:blue}]}>{weekday}</Text>}</View>;
 return <View testID={"ward-compact-program-"+variant} style={[panel,{minWidth:0,minHeight:grid?170:94,padding:9,flex:1,flexDirection:grid?"column":"row",alignItems:"stretch",gap:8}]}>
   {grid? <View style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:4}}>{dateBadge}<Action testID="ward-program-menu" label={L.menu+": "+info.title} onPress={onMenu} style={{backgroundColor:soft,borderWidth:0,paddingHorizontal:8,minHeight:44,minWidth:44}}>⋮</Action></View>:dateBadge}
   <Pressable testID="ward-program-open" accessibilityRole="button" accessibilityLabel={[info.title,dateText(program.day,locale),showTime(program.time),info.status,info.attendance].join(". ")} onPress={onOpen} style={({pressed})=>({flex:1,minHeight:48,minWidth:0,gap:5,opacity:pressed ? .75 : 1,justifyContent:grid?"space-between":"center"})}>
   {agenda&&<Text style={[strong,{color:blue,fontSize:13}]}>{showTime(program.time)}</Text>}
   <Text style={[strong,{fontSize:16,lineHeight:21}]}>{info.title}</Text>
   <View style={{flexDirection:grid?"column":"row",alignItems:grid?"flex-start":"center",flexWrap:"wrap",gap:5,minWidth:0}}>
    <Text style={[strong,{alignSelf:"flex-start",fontSize:12,color:info.draft?"#805018":"#22654b",backgroundColor:info.draft?"#fff0d4":"#dff0e7",paddingVertical:3,paddingHorizontal:7,borderRadius:10}]}>{info.status}</Text>
    {!agenda&&<Text style={[strong,{fontSize:12,color:muted}]}>{showTime(program.time)}</Text>}
   </View>
   {!!program.ward&&<Text style={[text,{fontSize:12,color:muted}]}>{program.ward}</Text>}
   <Text style={[text,{fontSize:13,color:muted}]}>{info.attendance}</Text>
   </Pressable>
   {!grid&&<View style={{alignItems:"center",justifyContent:"space-between"}}><Action testID="ward-program-menu" label={L.menu+": "+info.title} onPress={onMenu} style={{backgroundColor:soft,borderWidth:0}}>⋮</Action><Text accessible={false} style={[strong,{color:muted,fontSize:18}]}>›</Text></View>}
 </View>;
}
function MenuSheet({program,describe,actions,onClose,L}){
 const selected=program?describe(program):null;
 return <Sheet label={selected?.title||L.menu} visible={!!program} onClose={onClose} closeLabel={L.close}>
   {program&&actions(program).map(({key,label,run,danger})=><Action key={key} testID={"ward-program-action-"+key} label={label} onPress={()=>{onClose();setTimeout(run,250);}} style={danger?{borderColor:"#b34d4d"}:undefined}>{label}</Action>)}
 </Sheet>;
}
export function ProgramBrowser({programs,locale,filter,view,setView,describe,onOpen,actions}){
 const L=labels(locale),{fontScale=1}=useWindowDimensions(),[width,setWidth]=useState(0),[query,setQuery]=useState(""),[page,setPage]=useState(1),[menu,setMenu]=useState(null);
 const found=searchPrograms(programs,query,p=>{const i=describe(p);return [i.title,p.ward,p.place,p.stake,p.day,dateText(p.day,locale),p.time,showTime(p.time),i.status,i.attendance]});
 const result=paginate(found,page),effectiveGrid=view==="grid"&&fontScale<=1.25&&width>=280;
 const columns=effectiveGrid?(width>=960?4:width>=650?3:2):1;
 const rows=[];for(let i=0;i<result.items.length;i+=columns)rows.push(result.items.slice(i,i+columns));
 useEffect(()=>{setPage(1);setMenu(null)},[filter]);
 useEffect(()=>{if(page!==result.page)setPage(result.page)},[page,result.page]);
 return <View testID="ward-compact-programs" onLayout={e=>setWidth(e.nativeEvent.layout.width)} style={{width:"100%",gap:9}}>
  <View style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:6,flexWrap:"wrap"}}>
   <Text testID="ward-program-count" style={[strong,{color:muted}]}>{found.length+" "+(found.length===1?L.program:L.programs)}</Text>
   <View style={{flexDirection:"row",gap:4,padding:3,backgroundColor:soft,borderRadius:9}}>
    {["list","grid"].map(v=><Action key={v} testID={"ward-program-view-"+v} selected={view===v} solid={view===v} onPress={()=>{setView(v);setPage(1);}}>{L[v]}</Action>)}
   </View>
  </View>
  {view==="grid"&&!effectiveGrid&&width>0&&<Text style={[text,{fontSize:13,color:muted}]}>{L.largeText}</Text>}
  <View style={[panel,{minHeight:48,flexDirection:"row",alignItems:"center",paddingHorizontal:10,gap:5}]}>
   <TextInput testID="ward-program-search" accessibilityLabel={L.query} value={query} onChangeText={v=>{setQuery(v);setPage(1);}} placeholder={L.query} placeholderTextColor={muted} autoCorrect={false} returnKeyType="search" style={[text,{flex:1,minHeight:48,paddingVertical:8}]}/>
   {!!query&&<Action testID="ward-program-search-clear" label={L.clear} onPress={()=>{setQuery("");setPage(1);}} style={{borderWidth:0}}>×</Action>}
  </View>
  {!result.count&&<View style={[panel,{padding:16}]}><Text style={text}>{query.trim()?L.noResults:L.empty}</Text></View>}
  {rows.map((row,idx)=><View key={idx} testID="ward-program-row" style={{flexDirection:"row",alignItems:"stretch",gap:8}}>
   {row.map(p=><View key={p.id} style={{flex:1,minWidth:0}}><ProgramCard program={p} info={describe(p)} locale={locale} variant={effectiveGrid?"grid":"list"} onOpen={()=>onOpen(p)} onMenu={()=>setMenu(p.id)} L={L}/></View>)}
   {Array.from({length:columns-row.length},(_,i)=><View key={"empty"+i} style={{flex:1,minWidth:0}} importantForAccessibility="no-hide-descendants"/>)}
  </View>)}
  {result.pages>1&&<View testID="ward-program-pagination" style={{flexDirection:"row",alignItems:"center",gap:6}}>
   <Action testID="ward-program-prev" disabled={result.page===1} onPress={()=>setPage(p=>Math.max(1,p-1))} style={{flex:1,minWidth:60}}>‹ {L.previous}</Action>
   <Text testID="ward-program-range" accessibilityLiveRegion="polite" style={[strong,{fontSize:12,textAlign:"center",color:muted,flexShrink:0}]}>{result.start+"–"+result.end+" "+L.of+" "+result.count}</Text>
   <Action testID="ward-program-next" disabled={result.page===result.pages} onPress={()=>setPage(p=>Math.min(result.pages,p+1))} style={{flex:1,minWidth:60}}>{L.next} ›</Action>
  </View>}
  {!!menu&&<MenuSheet program={programs.find(p=>p.id===menu)} describe={describe} actions={actions} L={L} onClose={()=>setMenu(null)}/>}
 </View>;
}
export function MonthBrowser({programs,locale,types,describe,onOpen,actions,onAdd}){
 const L=labels(locale),{fontScale=1}=useWindowDimensions(),[width,setWidth]=useState(0),[selected,setSelected]=useState(()=>localISO(new Date())),[menu,setMenu]=useState(null),[choose,setChoose]=useState(false);
 const d=parseDay(selected)||new Date(),cells=monthCells(selected),counts=eventCounts(programs),agenda=agendaFor(programs,selected),rows=[];
 for(let i=0;i<cells.length;i+=7)rows.push(cells.slice(i,i+7));
 const wide=width>=700&&fontScale<=1.25,now=localISO(new Date());
 return <View testID="ward-month-browser" onLayout={e=>setWidth(e.nativeEvent.layout.width)} style={{width:"100%",flexDirection:wide?"row":"column",alignItems:"flex-start",gap:12}}>
  <View testID="ward-month-calendar" style={[panel,{width:wide?undefined:"100%",flex:wide?1.25:undefined,padding:10,gap:8}]}>
   <Text style={title} accessibilityRole="header">{L.month}</Text>
   <View style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:7}}>
    <Action testID="ward-month-prev" label={L.previousMonth} onPress={()=>setSelected(v=>moveMonth(v,-1)||v)}>‹</Action>
    <Text testID="ward-month-label" accessibilityLiveRegion="polite" style={[title,{fontSize:18,textAlign:"center",flex:1}]}>{monthName(d,locale)+" "+d.getFullYear()}</Text>
    <Action testID="ward-month-next" label={L.nextMonth} onPress={()=>setSelected(v=>moveMonth(v,1)||v)}>›</Action>
   </View>
   <View style={{flexDirection:"row",gap:3}}>{weekdays[locale]?.map((day,i)=><Text key={i} style={[strong,{fontSize:11,color:muted,textAlign:"center",flex:1}]}>{day.slice(0,3)}</Text>)}</View>
   {rows.map((week,i)=><View key={i} style={{flexDirection:"row",alignItems:"stretch",gap:3}}>
   {week.map((day,j)=>{if(!day)return <View key={j} style={{flex:1,minWidth:0}} importantForAccessibility="no-hide-descendants"/>;const active=day===selected,count=counts[day]||0;
    return <Pressable key={day} testID={"ward-month-day-"+day} accessibilityRole="button" accessibilityLabel={dateText(day,locale)+", "+count+" "+(count===1?L.program:L.programs)+(day===now?", "+L.today:"")} accessibilityState={{selected:active}} onPress={()=>setSelected(day)} style={({pressed})=>({flex:1,minWidth:0,minHeight:44,borderRadius:6,borderWidth:1,borderColor:active?navy:day===now?blue:edge,backgroundColor:active?navy:"#f5f8fa",opacity:pressed ? .7 : 1,alignItems:"center",justifyContent:"center",paddingVertical:4,gap:2})}>
     <Text style={[strong,{color:active?white:ink,fontSize:14}]}>{+day.slice(-2)}</Text>
     <View style={{height:7,flexDirection:"row",gap:2,alignItems:"center"}}>{Array.from({length:Math.min(count,3)},(_,k)=><View key={k} style={{width:5,height:5,borderRadius:3,backgroundColor:active?gold:"#b57935"}}/>)}</View>
    </Pressable>;})}</View>)}
   <View style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:5}}>
    <Text style={[text,{fontSize:12,color:muted,flex:1}]}>● {L.days}</Text><Action testID="ward-month-today" onPress={()=>setSelected(now)}>{L.today}</Action>
   </View>
  </View>
  <View testID="ward-selected-date-agenda" style={{width:wide?undefined:"100%",flex:wide?1:undefined,minWidth:0,gap:9}}>
    <View style={{flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:5,flexWrap:"wrap"}}>
     <Text testID="ward-selected-date-label" style={[title,{flexShrink:1}]}>{dateText(selected,locale)}</Text>
     <Text style={[text,{fontSize:13,color:muted}]}>{agenda.length+" "+(agenda.length===1?L.program:L.programs)}</Text>
    </View>
    {!agenda.length&&<View style={[panel,{padding:14}]}><Text style={text}>{L.noDay}</Text></View>}
    {agenda.map(p=><ProgramCard key={p.id} program={p} info={describe(p)} locale={locale} variant="agenda" onOpen={()=>onOpen(p)} onMenu={()=>setMenu(p.id)} L={L}/>)}
    <Action testID="ward-month-add-program" solid onPress={()=>setChoose(true)}>+ {L.add}</Action>
  </View>
  {!!menu&&<MenuSheet program={programs.find(p=>p.id===menu)} describe={describe} actions={actions} L={L} onClose={()=>setMenu(null)}/>}
  <Sheet visible={choose} label={L.choose} closeLabel={L.close} onClose={()=>setChoose(false)}>
    {types.map((label,i)=><Action key={i} testID={"ward-month-program-type-"+i} onPress={()=>{setChoose(false);onAdd(i,selected);}}>{label}</Action>)}
  </Sheet>
 </View>;
}
