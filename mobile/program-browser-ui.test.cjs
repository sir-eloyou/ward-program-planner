const assert=require("node:assert/strict"),React=require("react"),{act,create}=require("react-test-renderer");
global.IS_REACT_ACT_ENVIRONMENT=true;
let viewport={width:390,height:844,fontScale:1};
const {ProgramBrowser,MonthBrowser}=require("./program-browser")(React,{View:"View",Text:"Text",TextInput:"TextInput",Pressable:"Pressable",Modal:"Modal",ScrollView:"ScrollView",useWindowDimensions:()=>viewport});
const data=Array.from({length:24},(_,i)=>({id:String(i),title:"QA Program "+String(i+1).padStart(2,"0"),day:i<2?"2027-01-03":"2027-01-"+String(i+2).padStart(2,"0"),time:i===1?"11:15":"09:00",attendance:i===0?7:i===1?0:null,ward:"Synthetic"}));
const describe=p=>({title:p.title,draft:p.attendance==null,status:p.attendance==null?"Draft":"Ready",attendanceCount:p.attendance,attendanceLabel:"Attendance",attendanceMissing:"Not recorded",attendance:p.attendance==null?"Attendance not recorded":"Attendance: "+p.attendance});
let tree,view="list",opened,called,selectedFilter=0;
const actions=p=>["share","edit","conduct","duplicate","archive","delete"].map(key=>({key,label:key,run:()=>{called=key+":"+p.id}}));
function host(type,id){return tree.root.findAllByType(type).find(n=>n.props.testID===id)}
function press(id){const p=host("Pressable",id);assert.ok(p,id);act(()=>p.props.onPress());}
const str=()=>JSON.stringify(tree.toJSON());
function render(filter=selectedFilter){return React.createElement(ProgramBrowser,{programs:filter===0?data:[],locale:0,filter,view,setView:v=>{view=v;tree.update(render(filter));},describe,onOpen:p=>{opened=p.id},actions,filterLabels:["Upcoming","Past","Archived"],onFilter:v=>{selectedFilter=v;tree.update(render(v));},types:["Sacrament"]});}
act(()=>{tree=create(render());});
act(()=>host("View","ward-compact-programs").props.onLayout({nativeEvent:{layout:{width:358}}}));
assert.equal(tree.root.findAllByType("View").filter(x=>x.props.testID==="ward-compact-program-list").length,6);
assert.equal(tree.root.findAllByType("View").filter(x=>x.props.testID==="ward-program-view-segment").length,1);for(const [v,label] of [["list","List"],["grid","Grid"],["calendar","Calendar"]]){const seg=host("Pressable","ward-program-view-"+v);assert.equal(seg.props.accessibilityLabel,label);assert.equal(seg.findAllByType("Text").length,0,"icon-only segment must retain a spoken label");}assert.equal(tree.root.findAllByType("View").filter(x=>x.props.testID==="ward-program-filter-segment").length,1);
const oneBar=host("View","ward-program-one-bar");assert.equal(oneBar.props.style.flexDirection,"column");assert.ok(oneBar.findAllByType("View").some(n=>n.props.testID==="ward-program-view-segment"));assert.ok(oneBar.findAllByType("View").some(n=>n.props.testID==="ward-program-filter-segment"));
assert.deepEqual(tree.root.findAllByType("Text").filter(x=>x.props.testID==="ward-program-attendance-count").slice(0,3).map(x=>x.props.children),["7","0","—"]);
assert.equal(host("View","ward-compact-date-badge").props.style.backgroundColor,"#fff0d4");assert.equal(host("Text","ward-compact-date-day").props.style[0].fontFamily,"Lora");assert.ok(host("Text","ward-compact-date-day").props.style[1].lineHeight>host("Text","ward-compact-date-day").props.style[1].fontSize);assert.equal(host("Pressable","ward-program-menu").props.style({pressed:false}).minHeight,48);
press("ward-program-filter-1");assert.ok(str().includes("0 programs"));press("ward-program-filter-2");assert.ok(str().includes("0 programs"));press("ward-program-filter-0");assert.ok(str().includes("24 programs"));
press("ward-program-view-calendar");assert.ok(host("View","ward-month-browser"));assert.ok(host("TextInput","ward-program-search"));press("ward-program-view-list");assert.ok(!host("View","ward-month-browser"));
assert.ok(str().includes("1–6 of 24"));press("ward-program-next");assert.ok(str().includes("7–12 of 24"));press("ward-program-next");press("ward-program-next");assert.ok(str().includes("19–24 of 24"));
act(()=>host("TextInput","ward-program-search").props.onChangeText("QA Program 01"));assert.ok(str().includes("QA Program 01"));assert.ok(!host("View","ward-program-pagination"));
press("ward-program-search-clear");assert.ok(str().includes("1–6 of 24"));
press("ward-program-view-grid");assert.equal(tree.root.findAllByType("View").filter(x=>x.props.testID==="ward-compact-program-grid").length,6);
viewport={width:844,height:390,fontScale:1};act(()=>tree.update(render()));press("ward-program-menu");assert.equal(host("View","ward-program-action-sheet").props.style.at(-1).maxHeight,286,"landscape sheet stays above system navigation");assert.equal(host("Pressable","ward-program-sheet-close").props.style({pressed:false}).at(-1).flexShrink,0);for(const key of ["share","edit","conduct","duplicate","archive","delete"])assert.ok(host("Pressable","ward-program-action-"+key));
act(()=>tree.root.findAllByType("Pressable").find(x=>x.props.accessibilityLabel==="Close").props.onPress());
press("ward-program-open");assert.equal(opened,"0");
viewport={width:390,height:844,fontScale:1.3};act(()=>tree.update(render()));assert.equal(tree.root.findAllByType("View").filter(x=>x.props.testID==="ward-compact-program-list").length,6);assert.ok(str().includes("List layout for larger text"));
act(()=>host("View","ward-compact-programs").props.onLayout({nativeEvent:{layout:{width:288}}}));assert.ok(host("Pressable","ward-program-filter-dropdown"));press("ward-program-filter-dropdown");assert.ok(host("View","ward-program-status-sheet"));assert.equal(host("ScrollView","ward-program-sheet-scroll").props.contentContainerStyle.gap,10);assert.equal(host("Pressable","ward-program-filter-0").props.accessibilityState.selected,true);assert.equal(host("Pressable","ward-program-filter-0").props.style({pressed:false}).backgroundColor,"#195176");assert.ok(host("Pressable","ward-program-sheet-close"));press("ward-program-filter-1");assert.ok(str().includes("0 programs"));press("ward-program-filter-dropdown");press("ward-program-filter-0");assert.ok(str().includes("24 programs"));
// Status width is bounded and never expanded; narrow phone uses a second row,
 // ample tablet width aligns both groups. Tiny/large-text fallback remains usable.
for(const w of [288,358,568,640,768,1000,1400]){
 viewport={width:w+32,height:900,fontScale:1};act(()=>tree.update(render()));act(()=>host("View","ward-compact-programs").props.onLayout({nativeEvent:{layout:{width:w}}}));
 const bar=host("View","ward-program-one-bar"), group=host("View","ward-program-filter-segment");
 assert.equal(group.props.style.flexGrow,0);assert.equal(group.props.style.flexShrink,0);
 assert.equal(group.props.style.width,Math.min(w,294));
 assert.equal(bar.props.style.flexDirection,w>=566?"row":"column");
 assert.equal(tree.root.findAllByType("Text").filter(x=>x.props.testID==="ward-program-count").length,1);
 if(w<294){assert.ok(host("Pressable","ward-program-filter-dropdown"));continue;}
 for(let i=0;i<3;i++){const p=host("Pressable","ward-program-filter-"+i);assert.ok(p);const st=p.props.style({pressed:false});assert.equal(st.width,[94,90,98][i]);assert.equal(st.flex,undefined);assert.equal(st.minHeight,48);assert.equal(p.props.accessibilityState.selected,i===selectedFilter);}
 for(const v of ["list","grid","calendar"]){const st=host("Pressable","ward-program-view-"+v).props.style({pressed:false});assert.equal(st.width,48);assert.equal(st.minHeight,48);}
}
act(()=>tree.unmount());
viewport={width:768,height:1024,fontScale:1};act(()=>{tree=create(React.createElement(MonthBrowser,{programs:data,locale:0,types:["Sacrament"],describe,onOpen:()=>{},actions,onAdd:()=>{}}));});
act(()=>host("View","ward-month-browser").props.onLayout({nativeEvent:{layout:{width:720}}}));
for(const button of tree.root.findAllByType("Pressable"))assert.equal(typeof button.props.accessibilityLabel,"string","Android calendar action label must be a string");
assert.match(host("Pressable","ward-month-add-program").props.accessibilityLabel,/^\+ /);
const now=new Date();const target=(2027-now.getFullYear())*12-now.getMonth();for(let x=0;x<Math.abs(target);x++)press(target>0?"ward-month-next":"ward-month-prev");
assert.ok(host("Pressable","ward-month-day-2027-01-31"));assert.equal(host("Pressable","ward-month-day-2027-01-31").props.style({pressed:false}).aspectRatio,1);press("ward-month-day-2027-01-03");assert.ok(str().includes("2 programs"));assert.ok(str().includes("QA Program 01"));assert.ok(str().includes("QA Program 02"));assert.ok(!str().includes("QA Program 04"));
press("ward-month-next");assert.ok(!host("Pressable","ward-month-day-2027-01-31"));press("ward-month-prev");assert.ok(host("Pressable","ward-month-day-2027-01-31"));act(()=>tree.unmount());
console.log("PASS actual native component factory: 24 synthetic programs, four pages/search/grid, menu actions, large-text fallback, month navigation and selected agenda (mocked OS).");
