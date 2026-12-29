// Platform-neutral component factory: pass the native React primitives from the caller.
module.exports = function createProgramBrowser(React, RN) {
  const {
    useState,
    useEffect
  } = React;
  const {
    View,
    Text,
    TextInput,
    Pressable,
    Modal,
    ScrollView,
    useWindowDimensions,
    Glyph
  } = RN;
  const h=React.createElement;
  const glyph=(name,size=18,color=blue)=>Glyph?h(Glyph,{name,size,color,accessible:false}):null;
  const {
    searchPrograms,
    paginate,
    localISO,
    parseDay,
    moveMonth,
    monthCells,
    agendaFor,
    eventCounts
  } = require("./program-browser.cjs");
  const navy = "#153650",
    ink = "#173651",
    blue = "#195176",
    gold = "#e9c588",
    edge = "#c5d2da",
    soft = "#e3edf3",
    muted = "#526b7d",
    white = "#fff";
  const text = {
    fontFamily: "Source",
    fontSize: 15,
    color: ink,
    minWidth: 0,
    flexShrink: 1,
    includeFontPadding: false
  };
  const strong = {
    ...text,
    fontFamily: "SourceSemibold"
  };
  const panel = {
    backgroundColor: white,
    borderWidth: 1,
    borderColor: edge,
    borderRadius: 11
  };
  const title = {
    ...text,
    fontFamily: "Lora",
    fontSize: 20,
    lineHeight: 27
  };
  const tr = (locale, ...values) => values[locale] || values[0];
  const labels = lang => ({
    list: tr(lang, "List", "Listahan", "Listahan", "Listahan"),
    grid: tr(lang, "Grid", "Grid", "Grid", "Grid"),
    calendar: tr(lang, "Calendar", "Kalendaryo", "Kalendaryo", "Kalendaryo"),
    filters: tr(lang,"Program status","Katayuan ng programa","Kahimtang sa programa","Estado kan programa"),
    query: tr(lang, "Search programs…", "Maghanap ng programa…", "Pangitaa ang programa…", "Maghanap nin programa…"),
    noResults: tr(lang, "No matching programs.", "Walang katugmang programa.", "Walay miangay nga programa.", "Mayong tugmang programa."),
    empty: tr(lang, "No programs here yet.", "Wala pang programa rito.", "Wala pay programa dinhi.", "Mayo pang programa digdi."),
    previous: tr(lang, "Previous", "Nakaraan", "Miagi", "Nakaagi"),
    next: tr(lang, "Next", "Susunod", "Sunod", "Masunod"),
    programs: tr(lang, "programs", "mga programa", "mga programa", "mga programa"),
    program: tr(lang, "program", "programa", "programa", "programa"),
    of: tr(lang, "of", "sa", "sa", "sa"),
    clear: tr(lang, "Clear search", "Burahin ang paghahanap", "Hawani ang pagpangita", "Haleon an paghanap"),
    menu: tr(lang, "Program actions", "Mga aksyon sa programa", "Mga aksyon sa programa", "Mga aksyon sa programa"),
    close: tr(lang, "Close", "Isara", "Sirado", "Isara"),
    month: tr(lang, "Month planner", "Buwanang plano", "Plano sa bulan", "Plano sa bulan"),
    previousMonth: tr(lang, "Previous month", "Nakaraang buwan", "Miaging bulan", "Nakaaging bulan"),
    nextMonth: tr(lang, "Next month", "Susunod na buwan", "Sunod nga bulan", "Masunod na bulan"),
    today: tr(lang, "Today", "Ngayon", "Karon", "Ngonyan"),
    days: tr(lang, "Days with programs", "Mga araw na may programa", "Mga adlaw nga adunay programa", "Mga aldaw na may programa"),
    noDay: tr(lang, "No programs on this date.", "Walang programa sa petsang ito.", "Walay programa niining petsa.", "Mayong programa sa aldaw na ini."),
    add: tr(lang, "Add program", "Magdagdag ng programa", "Pagdugang og programa", "Magdugang nin programa"),
    choose: tr(lang, "Choose program type", "Pumili ng uri ng programa", "Pilia ang matang sa programa", "Magpili nin klase nin programa"),
    largeText: tr(lang, "List layout for larger text", "Listahan para sa malaking teksto", "Listahan alang sa dagkong teksto", "Listahan para sa dakulang teksto")
  });
  const months = [["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], ["Enero", "Pebrero", "Marso", "Abril", "Mayo", "Hunyo", "Hulyo", "Agosto", "Setyembre", "Oktubre", "Nobyembre", "Disyembre"], ["Enero", "Pebrero", "Marso", "Abril", "Mayo", "Hunyo", "Hulyo", "Agosto", "Septiyembre", "Oktubre", "Nobyembre", "Disyembre"], ["Enero", "Pebrero", "Marso", "Abril", "Mayo", "Hunyo", "Hulyo", "Agosto", "Setyembre", "Oktubre", "Nobyembre", "Disyembre"]];
  const weekdays = [["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], ["Linggo", "Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado"], ["Domingo", "Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado"], ["Domingo", "Lunes", "Martes", "Miyerkoles", "Huwebes", "Biyernes", "Sabado"]];
  const monthName = (d, lang) => months[lang]?.[d.getMonth()] || months[0][d.getMonth()];
  const weekName = (d, lang) => weekdays[lang]?.[d.getDay()] || weekdays[0][d.getDay()];
  const dateText = (iso, lang) => {
    const d = parseDay(iso);
    return d ? weekName(d, lang) + ", " + monthName(d, lang) + " " + d.getDate() + ", " + d.getFullYear() : "—";
  };
  function showTime(time) {
    const m = /^(\d{1,2}):(\d{2})$/.exec(time || "");
    if (!m || +m[1] > 23 || +m[2] > 59) return time || "—";
    return String(+m[1] % 12 || 12).padStart(2, "0") + ":" + m[2] + (+m[1] < 12 ? " AM" : " PM");
  }
  function Action({
    children,
    label,
    onPress,
    selected,
    disabled = false,
    solid = false,
    testID,
    style,
    accessibilityRole = "button"
  }) {
    return /*#__PURE__*/React.createElement(Pressable, {
      testID: testID,
      accessibilityRole: accessibilityRole,
      // Android RCTView requires a string; multipart button children are arrays.
      accessibilityLabel: String(label || React.Children.toArray(children).filter(value => typeof value === "string" || typeof value === "number").join("")).trim(),
      accessibilityState: {
        disabled,
        ...(selected === undefined ? {} : {
          selected
        })
      },
      disabled: disabled,
      onPress: onPress,
      style: ({
        pressed
      }) => [{
        minHeight: 44,
        minWidth: 44,
        borderRadius: 8,
        borderWidth: 1,
        borderColor: solid ? navy : edge,
        backgroundColor: disabled ? soft : solid ? navy : white,
        paddingHorizontal: 8,
        paddingVertical: 8,
        alignItems: "center",
        justifyContent: "center",
        opacity: disabled ? .55 : pressed ? .72 : 1
      }, style]
    }, /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        fontSize: 13,
        textAlign: "center",
        color: solid ? white : disabled ? muted : ink
      }]
    }, children));
  }
  function Sheet({
    label,
    visible,
    onClose,
    children,
    closeLabel,
    menuStyle=false
  }) {
    const {width,height}=useWindowDimensions();
    // Landscape Android navigation bars may overlay a transparent Modal. Reserve
    // actual usable height so the fixed Close action stays above system UI.
    const compact=width>height||height<540;
    return /*#__PURE__*/React.createElement(Modal, {
      visible: visible,
      transparent: true,
      animationType: "fade",
      onRequestClose: onClose
    }, /*#__PURE__*/React.createElement(View, {
      accessibilityViewIsModal: true,
      style: {
        flex: 1,
        backgroundColor: "#10273799",
        justifyContent: compact ? "flex-start" : "center",
        alignItems: "center",
        padding: 20
      }
    }, /*#__PURE__*/React.createElement(View, {
      testID: "ward-program-action-sheet",
      style: [panel, {
        width: "100%",
        maxWidth: menuStyle ? 300 : 420,
        maxHeight: compact ? Math.max(150,height-104) : "85%",
        padding: 14,
        gap: 10
      }]
    }, /*#__PURE__*/React.createElement(Text, {
      style: title,
      accessibilityRole: "header"
    }, label), /*#__PURE__*/React.createElement(ScrollView, {
      testID: "ward-program-sheet-scroll",
      style: {
        flexGrow: 0,
        flexShrink: 1,
        minHeight: 0
      },
      contentContainerStyle: {
        gap: menuStyle ? 0 : 7
      }
    }, children), /*#__PURE__*/React.createElement(Action, {
      testID: "ward-program-sheet-close",
      style:{minHeight:48,flexShrink:0},
      onPress: onClose
    }, closeLabel))));
  }
  function ProgramCard({
    program,
    info,
    variant,
    locale,
    onOpen,
    onMenu,
    L
  }) {
    const d = parseDay(program.day),
      grid = variant === "grid",
      agenda = variant === "agenda";
    const date = d ? monthName(d, locale).slice(0, 3).toUpperCase() : "—",
      weekday = d ? weekName(d, locale).slice(0, 3).toUpperCase() : "";
    const dateBadge = !agenda && /*#__PURE__*/React.createElement(View, {
      testID: "ward-compact-date-badge",
      style: {
        backgroundColor: soft,
        borderRadius: 8,
        alignSelf: grid ? "flex-start" : "stretch",
        minWidth: grid ? 55 : 52,
        paddingVertical: 6,
        paddingHorizontal: 7,
        gap: 1,
        justifyContent: "center",
        alignItems: "center",
        flexDirection: grid ? "row" : "column",
        flexShrink: 0
      }
    }, /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        fontSize: 11,
        color: blue
      }]
    }, date), /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        fontSize: grid ? 12 : 22,
        color: ink
      }]
    }, d?.getDate() || "—"), !grid && !!weekday && /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        fontSize: 10,
        color: blue
      }]
    }, weekday));
    return /*#__PURE__*/React.createElement(View, {
      testID: "ward-compact-program-" + variant,
      style: [panel, {
        minWidth: 0,
        minHeight: grid ? 170 : 94,
        padding: 9,
        flex: 1,
        flexDirection: grid ? "column" : "row",
        alignItems: "stretch",
        gap: 8
      }]
    }, grid ? /*#__PURE__*/React.createElement(View, {
      style: {
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 4
      }
    }, dateBadge, /*#__PURE__*/React.createElement(Action, {
      testID: "ward-program-menu",
      label: L.menu + ": " + info.title,
      onPress: onMenu,
      style: {
        backgroundColor: soft,
        borderWidth: 0,
        paddingHorizontal: 8,
        minHeight: 44,
        minWidth: 44
      }
    }, "\u22EE")) : dateBadge, /*#__PURE__*/React.createElement(Pressable, {
      testID: "ward-program-open",
      accessibilityRole: "button",
      accessibilityLabel: [info.title, dateText(program.day, locale), showTime(program.time), info.status, info.attendance].join(". "),
      onPress: onOpen,
      style: ({
        pressed
      }) => ({
        flex: 1,
        minHeight: 48,
        minWidth: 0,
        gap: 5,
        opacity: pressed ? .75 : 1,
        justifyContent: grid ? "space-between" : "center"
      })
    }, agenda && /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        color: blue,
        fontSize: 13
      }]
    }, showTime(program.time)), /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        fontSize: 16,
        lineHeight: 21
      }]
    }, info.title), /*#__PURE__*/React.createElement(View, {
      style: {
        flexDirection: grid ? "column" : "row",
        alignItems: grid ? "flex-start" : "center",
        flexWrap: "wrap",
        gap: 5,
        minWidth: 0
      }
    }, /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        alignSelf: "flex-start",
        fontSize: 12,
        color: info.draft ? "#805018" : "#22654b",
        backgroundColor: info.draft ? "#fff0d4" : "#dff0e7",
        paddingVertical: 3,
        paddingHorizontal: 7,
        borderRadius: 10
      }]
    }, info.status), !agenda && /*#__PURE__*/React.createElement(Text, {
      style: [strong, {
        fontSize: 12,
        color: muted
      }]
    }, showTime(program.time))), !!program.ward && /*#__PURE__*/React.createElement(Text, {
      style: [text, {
        fontSize: 12,
        color: muted
      }]
    }, program.ward), h(View,{testID:"ward-program-attendance-strip",style:{backgroundColor:soft,borderRadius:7,paddingHorizontal:7,paddingVertical:5,flexDirection:"row",alignItems:"center",gap:5,minWidth:0}},
      glyph("users",18,blue),
      h(Text,{style:[strong,{fontSize:12,color:muted,flex:1,minWidth:0}]},info.attendanceCount==null?(info.attendanceLabel||"Attendance")+" · "+(info.attendanceMissing||"Not recorded"):(info.attendanceLabel||"Attendance")),
      h(Text,{testID:"ward-program-attendance-count",style:[strong,{fontSize:23,lineHeight:29,color:ink,textAlign:"right",fontVariant:["tabular-nums"],flexShrink:1}]},info.attendanceCount==null?"—":String(info.attendanceCount))
    )), !grid && /*#__PURE__*/React.createElement(View, {
      style: {
        alignItems: "center",
        justifyContent: "space-between"
      }
    }, /*#__PURE__*/React.createElement(Action, {
      testID: "ward-program-menu",
      label: L.menu + ": " + info.title,
      onPress: onMenu,
      style: {
        backgroundColor: soft,
        borderWidth: 0
      }
    }, "\u22EE"), /*#__PURE__*/React.createElement(Text, {
      accessible: false,
      style: [strong, {
        color: muted,
        fontSize: 18
      }]
    }, "\u203A")));
  }
  function MenuSheet({
    program,
    describe,
    actions,
    onClose,
    L
  }) {
    const selected = program ? describe(program) : null;
    return /*#__PURE__*/React.createElement(Sheet, {
      label: selected?.title || L.menu,
      visible: !!program,
      onClose: onClose,
      closeLabel: L.close,
      menuStyle:true
    }, program && actions(program).map(({key,label,run,danger},i)=>h(Pressable,{
      key,testID:"ward-program-action-"+key,accessibilityRole:"button",accessibilityLabel:label,
      onPress:()=>{onClose();setTimeout(run,250);},
      style:({pressed})=>({minHeight:44,flexDirection:"row",alignItems:"center",gap:10,paddingVertical:10,paddingHorizontal:8,
        borderTopWidth:i?1:0,borderColor:edge,borderRadius:5,backgroundColor:pressed?soft:white})
    },glyph({share:"share-2",edit:"pen-line",conduct:"play",duplicate:"copy",archive:"archive",restore:"archive",delete:"trash"}[key],18,danger?"#b34d4d":blue),
      h(Text,{style:[strong,{fontSize:15,flex:1,color:danger?"#b34d4d":ink}]},label)
    )));
  }
  function Segment({label,icon,selected,testID,onPress,expand,iconOnly=false,weight=1,compact=false}){
    return h(Pressable,{testID,accessibilityRole:"button",accessibilityLabel:label,accessibilityState:{selected},onPress,
      style:({pressed})=>({flex:expand?weight:undefined,flexShrink:iconOnly?0:1,minWidth:48,minHeight:48,borderRadius:7,paddingHorizontal:compact?4:7,paddingVertical:7,
        borderWidth:1,borderColor:selected?edge:soft,
        backgroundColor:selected?white:soft,flexDirection:"row",flexWrap:"nowrap",alignContent:"center",alignItems:"center",justifyContent:"center",gap:4,opacity:pressed ? .72 : 1})},
      icon&&glyph(icon,iconOnly?21:16,selected?blue:ink),!iconOnly&&h(Text,{style:[strong,{fontSize:compact?12:13,color:selected?blue:ink,textAlign:"center",flexShrink:1}]},label));
  }
  function ProgramBrowser({
    programs,
    locale,
    filter,
    view,
    setView,
    describe,
    onOpen,
    actions,
    filterLabels=[], onFilter, types=[], onAdd=()=>{}, membersPanel, headingLabel, membersLabel, membersOpen, onMembers
  }) {
    const L = labels(locale),
      {
        fontScale = 1, width: windowWidth
      } = useWindowDimensions(),
      [width, setWidth] = useState(0),
      [query, setQuery] = useState(""),
      [page, setPage] = useState(1),
      [menu, setMenu] = useState(null),
      [filterMenu,setFilterMenu]=useState(false);
    const available=width||Math.max(260,(windowWidth||390)-32);
    const filterDropdown=available<342||fontScale>1.15||(locale!==0&&available<420);
    const countLong=available>=350&&fontScale<=1.15;
    const countInBar=available>=650&&fontScale<=1.2;
    const found = searchPrograms(programs, query, p => {
      const i = describe(p);
      return [i.title, p.ward, p.place, p.stake, p.day, dateText(p.day, locale), p.time, showTime(p.time), i.status, i.attendance];
    });
    const result = paginate(found, page),
      effectiveGrid = view === "grid" && fontScale <= 1.25 && width >= 280;
    const columns = effectiveGrid ? width >= 960 ? 4 : width >= 650 ? 3 : 2 : 1;
    const rows = [];
    for (let i = 0; i < result.items.length; i += columns) rows.push(result.items.slice(i, i + columns));
    useEffect(() => {
      setPage(1);
      setMenu(null);
    }, [filter]);
    useEffect(() => {
      if (page !== result.page) setPage(result.page);
    }, [page, result.page]);
    return /*#__PURE__*/React.createElement(View, {
      testID: "ward-compact-programs",
      onLayout: e => setWidth(e.nativeEvent.layout.width),
      style: {
        width: "100%",
        gap: 9
      }
    },h(View,{testID:"ward-program-list-toolbar",style:{width:"100%",flexDirection:"row",alignItems:"center",justifyContent:"space-between",gap:8}},
      h(View,{style:{flex:1,minWidth:0,flexDirection:"row",alignItems:"center",gap:6}},
        headingLabel&&h(Text,{accessibilityRole:"header",style:[title,{fontSize:22,lineHeight:29,flexShrink:1}]},headingLabel),
        !countInBar&&h(Text,{testID:"ward-program-count",accessibilityLabel:found.length+" "+(found.length===1?L.program:L.programs),accessibilityLiveRegion:"polite",
          style:[text,{fontSize:12,color:muted,flexShrink:0,backgroundColor:soft,borderRadius:6,paddingHorizontal:5,paddingVertical:3}]},countLong||!headingLabel?found.length+" "+(found.length===1?L.program:L.programs):String(found.length))
      ),
      onMembers&&h(View,{testID:"ward-program-list-actions",style:{flexShrink:0,maxWidth:"48%",minWidth:96}},
        h(Pressable,{accessibilityRole:"button",accessibilityLabel:membersLabel,accessibilityState:{selected:!!membersOpen},onPress:onMembers,
          style:({pressed})=>({minHeight:48,minWidth:96,borderWidth:1,borderColor:edge,borderRadius:8,backgroundColor:membersOpen?soft:white,paddingHorizontal:8,paddingVertical:6,flexDirection:"row",alignItems:"center",alignContent:"center",justifyContent:"center",flexWrap:"nowrap",gap:5,opacity:pressed ? .72 : 1})},
          glyph("users",19,blue),h(Text,{style:[strong,{fontSize:14,textAlign:"center",flexShrink:1}]},membersLabel))
      )
    ), h(View,{testID:"ward-program-toolbar",style:{gap:8}},
      h(View,{style:[panel,{minWidth:0,minHeight:46,flexDirection:"row",alignItems:"center",paddingHorizontal:10,gap:6}]},
        glyph("search",18,muted),
        h(TextInput,{testID:"ward-program-search",accessibilityLabel:L.query,value:query,onChangeText:v=>{setQuery(v);setPage(1);},placeholder:L.query,placeholderTextColor:muted,autoCorrect:false,returnKeyType:"search",style:[text,{flex:1,minWidth:0,minHeight:46,paddingVertical:8}]}),
        !!query&&h(Action,{testID:"ward-program-search-clear",label:L.clear,onPress:()=>{setQuery("");setPage(1);},style:{borderWidth:0}},"×")
      ),
      h(View,{testID:"ward-program-one-bar",style:{width:"100%",flexDirection:"row",flexWrap:"nowrap",alignItems:"center",justifyContent:"flex-start",gap:5}},
        h(View,{testID:"ward-program-view-segment",style:{flexShrink:0,flexDirection:"row",backgroundColor:soft,borderWidth:1,borderColor:edge,borderRadius:10,padding:3,gap:2}},
          ["list","grid","calendar"].map(v=>h(Segment,{key:v,label:L[v],icon:{list:"list",grid:"grid",calendar:"calendar-days"}[v],selected:view===v,testID:"ward-program-view-"+v,iconOnly:true,expand:false,onPress:()=>{setView(v);setPage(1);}}))
        ),
        filterLabels.length>0&&h(View,{testID:"ward-program-filter-segment",style:{flex:available<500?1:undefined,minWidth:0,flexDirection:"row",backgroundColor:soft,padding:3,gap:2,borderRadius:9}},
          filterDropdown?h(Pressable,{testID:"ward-program-filter-dropdown",accessibilityRole:"button",accessibilityLabel:L.filters+": "+filterLabels[filter],accessibilityState:{expanded:filterMenu},onPress:()=>setFilterMenu(true),style:({pressed})=>({flex:1,minHeight:48,minWidth:48,flexDirection:"row",alignItems:"center",justifyContent:"center",gap:3,paddingHorizontal:4,paddingVertical:6,borderRadius:7,backgroundColor:white,borderWidth:1,borderColor:edge,opacity:pressed ? .72 : 1})},
            h(Text,{style:[strong,{fontSize:13,textAlign:"center",flexShrink:1}]},filterLabels[filter]),glyph("chevron-down",16,ink)):
          filterLabels.map((label,i)=>h(Segment,{key:i,label,selected:filter===i,testID:"ward-program-filter-"+i,onPress:()=>onFilter(i),expand:available<500,weight:[1.2,.75,1.05][i],compact:available<500}))
        ),countInBar&&h(Text,{testID:"ward-program-count",accessibilityLiveRegion:"polite",style:[text,{fontSize:13,color:muted,marginLeft:"auto",flexShrink:0}]},found.length+" "+(found.length===1?L.program:L.programs))
      ),
      filterMenu&&h(Sheet,{menuStyle:true,label:L.filters,visible:true,closeLabel:L.close,onClose:()=>setFilterMenu(false)},
        filterLabels.map((label,i)=>h(Segment,{key:i,label,selected:filter===i,testID:"ward-program-filter-"+i,onPress:()=>{setFilterMenu(false);onFilter(i);},expand:false})))
    ),membersPanel,view==="calendar" ? h(MonthBrowser,{programs:found,locale,types,describe,onOpen,actions,onAdd}) : h(React.Fragment,null,
    view === "grid" && !effectiveGrid && width > 0 && h(Text,{style:[text,{fontSize:13,color:muted}]},L.largeText),
    !result.count && /*#__PURE__*/React.createElement(View, {
      style: [panel, {
        padding: 16
      }]
    }, /*#__PURE__*/React.createElement(Text, {
      style: text
    }, query.trim() ? L.noResults : L.empty)), rows.map((row, idx) => /*#__PURE__*/React.createElement(View, {
      key: idx,
      testID: "ward-program-row",
      style: {
        flexDirection: "row",
        alignItems: "stretch",
        gap: 8
      }
    }, row.map(p => /*#__PURE__*/React.createElement(View, {
      key: p.id,
      style: {
        flex: 1,
        minWidth: 0
      }
    }, /*#__PURE__*/React.createElement(ProgramCard, {
      program: p,
      info: describe(p),
      locale: locale,
      variant: effectiveGrid ? "grid" : "list",
      onOpen: () => onOpen(p),
      onMenu: () => setMenu(p.id),
      L: L
    }))), Array.from({
      length: columns - row.length
    }, (_, i) => /*#__PURE__*/React.createElement(View, {
      key: "empty" + i,
      style: {
        flex: 1,
        minWidth: 0
      },
      importantForAccessibility: "no-hide-descendants"
    })))), result.pages > 1 && /*#__PURE__*/React.createElement(View, {
      testID: "ward-program-pagination",
      style: {
        flexDirection: "row",
        alignItems: "center",
        gap: 6
      }
    }, /*#__PURE__*/React.createElement(Action, {
      testID: "ward-program-prev",
      disabled: result.page === 1,
      onPress: () => setPage(p => Math.max(1, p - 1)),
      style: {
        flex: 1,
        minWidth: 60
      }
    }, "\u2039 ", L.previous), /*#__PURE__*/React.createElement(Text, {
      testID: "ward-program-range",
      accessibilityLiveRegion: "polite",
      style: [strong, {
        fontSize: 12,
        textAlign: "center",
        color: muted,
        flexShrink: 0
      }]
    }, result.start + "–" + result.end + " " + L.of + " " + result.count), /*#__PURE__*/React.createElement(Action, {
      testID: "ward-program-next",
      disabled: result.page === result.pages,
      onPress: () => setPage(p => Math.min(result.pages, p + 1)),
      style: {
        flex: 1,
        minWidth: 60
      }
    }, L.next, " \u203A")), !!menu && /*#__PURE__*/React.createElement(MenuSheet, {
      program: programs.find(p => p.id === menu),
      describe: describe,
      actions: actions,
      L: L,
      onClose: () => setMenu(null)
    })));
  }
  function MonthBrowser({
    programs,
    locale,
    types,
    describe,
    onOpen,
    actions,
    onAdd
  }) {
    const L = labels(locale),
      {
        fontScale = 1
      } = useWindowDimensions(),
      [width, setWidth] = useState(0),
      [selected, setSelected] = useState(() => localISO(new Date())),
      [menu, setMenu] = useState(null),
      [choose, setChoose] = useState(false);
    const d = parseDay(selected) || new Date(),
      cells = monthCells(selected),
      counts = eventCounts(programs),
      agenda = agendaFor(programs, selected),
      rows = [];
    for (let i = 0; i < cells.length; i += 7) rows.push(cells.slice(i, i + 7));
    const wide = width >= 700 && fontScale <= 1.25,
      now = localISO(new Date());
    return /*#__PURE__*/React.createElement(View, {
      testID: "ward-month-browser",
      onLayout: e => setWidth(e.nativeEvent.layout.width),
      style: {
        width: "100%",
        flexDirection: wide ? "row" : "column",
        alignItems: "flex-start",
        gap: 12
      }
    }, /*#__PURE__*/React.createElement(View, {
      testID: "ward-month-calendar",
      style: [panel, {
        width: wide ? undefined : "100%",
        maxWidth: 500,
        alignSelf: wide?"flex-start":"center",
        flex: wide ? 1.25 : undefined,
        padding: 10,
        gap: 8
      }]
    }, /*#__PURE__*/React.createElement(Text, {
      style: title,
      accessibilityRole: "header"
    }, L.month), /*#__PURE__*/React.createElement(View, {
      style: {
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 7
      }
    }, /*#__PURE__*/React.createElement(Action, {
      testID: "ward-month-prev",
      label: L.previousMonth,
      onPress: () => setSelected(v => moveMonth(v, -1) || v)
    }, "\u2039"), /*#__PURE__*/React.createElement(Text, {
      testID: "ward-month-label",
      accessibilityLiveRegion: "polite",
      style: [title, {
        fontSize: 18,
        textAlign: "center",
        flex: 1
      }]
    }, monthName(d, locale) + " " + d.getFullYear()), /*#__PURE__*/React.createElement(Action, {
      testID: "ward-month-next",
      label: L.nextMonth,
      onPress: () => setSelected(v => moveMonth(v, 1) || v)
    }, "\u203A")), /*#__PURE__*/React.createElement(View, {
      style: {
        flexDirection: "row",
        gap: 3
      }
    }, weekdays[locale]?.map((day, i) => /*#__PURE__*/React.createElement(Text, {
      key: i,
      style: [strong, {
        fontSize: 11,
        color: muted,
        textAlign: "center",
        flex: 1
      }]
    }, day.slice(0, 3)))), rows.map((week, i) => /*#__PURE__*/React.createElement(View, {
      key: i,
      style: {
        flexDirection: "row",
        alignItems: "flex-start",
        gap: 3
      }
    }, week.map((day, j) => {
      if (!day) return /*#__PURE__*/React.createElement(View, {
        key: j,
        style: {
          flex: 1,
          minWidth: 0
        },
        importantForAccessibility: "no-hide-descendants"
      });
      const active = day === selected,
        count = counts[day] || 0;
      return /*#__PURE__*/React.createElement(Pressable, {
        key: day,
        testID: "ward-month-day-" + day,
        accessibilityRole: "button",
        accessibilityLabel: dateText(day, locale) + ", " + count + " " + (count === 1 ? L.program : L.programs) + (day === now ? ", " + L.today : ""),
        accessibilityState: {
          selected: active
        },
        onPress: () => setSelected(day),
        style: ({
          pressed
        }) => ({
          flex: 1,
          minWidth: 0,
          aspectRatio: 1,
          borderRadius: 6,
          borderWidth: 1,
          borderColor: active ? navy : day === now ? blue : edge,
          backgroundColor: active ? navy : "#f5f8fa",
          opacity: pressed ? .7 : 1,
          alignItems: "center",
          justifyContent: "center",
          paddingVertical: 0,
          gap: 1
        })
      }, /*#__PURE__*/React.createElement(Text, {
        style: [strong, {
          color: active ? white : ink,
          fontSize: 14,
          lineHeight: 17
        }],maxFontSizeMultiplier:1.3
      }, +day.slice(-2)), /*#__PURE__*/React.createElement(View, {
        style: {
          height: 7,
          flexDirection: "row",
          gap: 2,
          alignItems: "center"
        }
      }, Array.from({
        length: Math.min(count, 3)
      }, (_, k) => /*#__PURE__*/React.createElement(View, {
        key: k,
        style: {
          width: 5,
          height: 5,
          borderRadius: 3,
          backgroundColor: active ? gold : "#b57935"
        }
      }))));
    }))), /*#__PURE__*/React.createElement(View, {
      style: {
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 5
      }
    }, /*#__PURE__*/React.createElement(Text, {
      style: [text, {
        fontSize: 12,
        color: muted,
        flex: 1
      }]
    }, "\u25CF ", L.days), /*#__PURE__*/React.createElement(Action, {
      testID: "ward-month-today",
      onPress: () => setSelected(now)
    }, L.today))), /*#__PURE__*/React.createElement(View, {
      testID: "ward-selected-date-agenda",
      style: {
        width: wide ? undefined : "100%",
        flex: wide ? 1 : undefined,
        minWidth: 0,
        gap: 9
      }
    }, /*#__PURE__*/React.createElement(View, {
      style: {
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 5,
        flexWrap: "wrap"
      }
    }, /*#__PURE__*/React.createElement(Text, {
      testID: "ward-selected-date-label",
      style: [title, {
        flexShrink: 1
      }]
    }, dateText(selected, locale)), /*#__PURE__*/React.createElement(Text, {
      style: [text, {
        fontSize: 13,
        color: muted
      }]
    }, agenda.length + " " + (agenda.length === 1 ? L.program : L.programs))), !agenda.length && /*#__PURE__*/React.createElement(View, {
      style: [panel, {
        padding: 14
      }]
    }, /*#__PURE__*/React.createElement(Text, {
      style: text
    }, L.noDay)), agenda.map(p => /*#__PURE__*/React.createElement(ProgramCard, {
      key: p.id,
      program: p,
      info: describe(p),
      locale: locale,
      variant: "agenda",
      onOpen: () => onOpen(p),
      onMenu: () => setMenu(p.id),
      L: L
    })), /*#__PURE__*/React.createElement(Action, {
      testID: "ward-month-add-program",
      solid: true,
      onPress: () => setChoose(true)
    }, "+ ", L.add)), !!menu && /*#__PURE__*/React.createElement(MenuSheet, {
      program: programs.find(p => p.id === menu),
      describe: describe,
      actions: actions,
      L: L,
      onClose: () => setMenu(null)
    }), choose && /*#__PURE__*/React.createElement(Sheet, {
      visible: true,
      label: L.choose,
      closeLabel: L.close,
      onClose: () => setChoose(false)
    }, types.map((label, i) => /*#__PURE__*/React.createElement(Action, {
      key: i,
      testID: "ward-month-program-type-" + i,
      onPress: () => {
        setChoose(false);
        onAdd(i, selected);
      }
    }, label))));
  }
  return {
    ProgramBrowser,
    MonthBrowser
  };
};
