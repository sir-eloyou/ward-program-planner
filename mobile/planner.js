// Native React implementation derived from the verified Ward Planner production snapshot.
// All wording, hymn listings, program defaults and field mutations are retained.
module.exports = function planner(runtime) {
  const {
    React: e,
    jsx: n,
    icon,
    crypto,
    document,
    navigator,
    confirm,
    prompt,
    alert,
    window,
    location,
    sessionStorage,
    S,
    dl,
    Sa,
    k,
    v,
  } = runtime;
  const structuredClone = (value) => JSON.parse(JSON.stringify(value));
  const W = n,
    Ca = e,
    D = ["English", "Tagalog", "Cebuano", "Bikol (Bicolano)"];
  const xe = icon("archive"),
    we = icon("arrow-down"),
    et = icon("arrow-left"),
    rt = icon("arrow-up"),
    ot = icon("book-open"),
    lt = icon("calendar-days"),
    ft = icon("check"),
    mt = icon("chevron-down"),
    B = icon("chevron-left"),
    yt = icon("chevron-right"),
    St = icon("church"),
    Tt = icon("clock"),
    tn = icon("cloud-off"),
    rn = icon("copy"),
    sn = icon("download"),
    un = icon("ellipsis"),
    pn = icon("file-plus-corner"),
    gn = icon("files"),
    yn = icon("flame"),
    Sn = icon("flower-2"),
    Tn = icon("globe"),
    tr = icon("heart"),
    ir = icon("layout-dashboard"),
    sr = icon("layout-template"),
    U = icon("link"),
    dr = icon("maximize"),
    mr = icon("mic"),
    _r = icon("moon"),
    br = icon("pause"),
    Cr = icon("pen-line"),
    Er = icon("play"),
    ni = icon("plus"),
    ai = icon("printer"),
    ci = icon("qr-code"),
    di = icon("send"),
    mi = icon("settings"),
    _i = icon("share-2"),
    bi = icon("star"),
    Ci = icon("sunrise"),
    Ei = icon("trash"),
    na = icon("user-plus"),
    aa = icon("users"),
    ca = icon("waves-horizontal"),
    da = icon("x");
  const d = {
      0: `People to acknowledge (optional)|Mga nais batiin (opsyonal)|Mga gustong abi-abihon (opsyonal)`,
      1: `Announcement presenter (optional)|Tagapagbigay ng anunsyo (opsyonal)|Tigpahibalo (opsyonal)`,
      3: `Opening prayer led by|Mangunguna sa pambungad na panalangin|Mohatag sa pangbukas nga pag-ampo`,
      4: `Leader presenting business (optional)|Lider na maglalahad ng mga usapin (opsyonal)|Lider nga mopresentar sa mga buluhaton (opsyonal)`,
      7: `Speaker’s name|Pangalan ng tagapagsalita|Ngalan sa mamumulong`,
      8: `Performer or group|Mang-aawit, musikero o grupo|Tigpasundayag o grupo`,
      9: `Closing speaker (if different from conductor)|Magbibigay ng pangwakas na mensahe kung iba sa nangangasiwa|Mosulti sa panapos kon lahi sa tigpahigayon`,
      11: `Closing prayer led by|Mangunguna sa pangwakas na panalangin|Mohatag sa panapos nga pag-ampo`,
      13: `Activity leader (optional)|Mamumuno sa aktibidad (opsyonal)|Manguna sa kalihokan (opsyonal)`,
      14: `Person being baptized|Pangalan ng bibinyagan|Ngalan sa bunyagan`,
      15: `Person leading this part (optional)|Mangunguna sa bahaging ito (opsyonal)|Manguna niini nga bahin (opsyonal)`,
      16: `Person receiving the ordinance (optional)|Tatanggap ng ordenansa (opsyonal)|Modawat sa ordinansa (opsyonal)`,
    },
    f = {
      0: `Additional welcome remarks|Dagdag na pagbati|Dugang nga pag-abiabi`,
      1: `Announcement|Anunsyo|Pahibalo`,
      4: `Ward business to present|Mga usaping ilalahad|Mga buluhaton nga ipresentar`,
      6: `Additional sacrament remarks|Dagdag na sasabihin tungkol sa sakramento|Dugang nga mensahe bahin sa sakramento`,
      7: `Talk topic|Paksa ng mensahe|Hilisgutan sa mensahe`,
      8: `Musical selection title|Pamagat ng piyesa|Titulo sa musika`,
      9: `Closing message|Pangwakas na mensahe|Panapos nga mensahe`,
      12: `Additional invitation to testify|Dagdag na paanyayang magpatotoo|Dugang nga pagdapit sa pagpamatuod`,
      13: `Activity name and instructions|Pangalan at tagubilin sa aktibidad|Ngalan ug mga panudlo sa kalihokan`,
      14: `Baptism instructions|Mga tagubilin sa binyag|Mga panudlo sa bunyag`,
      15: `Program item description|Paglalarawan ng bahagi|Deskripsiyon sa bahin`,
      16: `Ordinance details|Detalye ng ordenansa|Detalye sa ordinansa`,
    };

  // Independent review-only locale. The first three persisted locale indices stay
  // unchanged. The official collection is metadata, not lyrics or scores.
  const bikolManifest={"schemaVersion":1,"editionId":"bik-hymns-and-childrens-songs","languageCode":"bik","title":"Manga Himno asin Manga Kantang Pang-aki","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs?lang=bik","metadataOnly":true,"categoryLabels":{"opening":"Pangbukas","sacrament":"Pangsacramento","closing":"Pangsarado","themes":"Mga Piniling Tema","children":"Manga Kantang Pang-aki"},"numberLabel":"Number (Bikol edition)","entries":[{"id":"bik-hcs-2","number":2,"title":"Madia Kamo","category":"opening","churchSongSlug":"come-come-ye-saints","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/come-come-ye-saints?lang=bik"},{"id":"bik-hcs-4","number":4,"title":"Manga Akin Nin Dios","category":"opening","churchSongSlug":"come-ye-children-of-the-lord","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/come-ye-children-of-the-lord?lang=bik"},{"id":"bik-hcs-5","number":5,"title":"Paratubos kan Israel","category":"opening","churchSongSlug":"redeemer-of-israel","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/redeemer-of-israel?lang=bik"},{"id":"bik-hcs-6","number":6,"title":"Sandigan Uya","category":"opening","churchSongSlug":"how-firm-a-foundation","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/how-firm-a-foundation?lang=bik"},{"id":"bik-hcs-8","number":8,"title":"Bilangon Manga Biyaya Mo","category":"opening","churchSongSlug":"count-your-blessings","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/count-your-blessings?lang=bik"},{"id":"bik-hcs-10","number":10,"title":"Ipadagos an Gibo","category":"opening","churchSongSlug":"let-us-all-press-on","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/let-us-all-press-on?lang=bik"},{"id":"bik-hcs-12","number":12,"title":"Kaipuhan Taka Kagurangnan","category":"opening","churchSongSlug":"i-need-thee-every-hour","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/i-need-thee-every-hour?lang=bik"},{"id":"bik-hcs-13","number":13,"title":"Maogma Na Gibo","category":"opening","churchSongSlug":"sweet-is-the-work","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/sweet-is-the-work?lang=bik"},{"id":"bik-hcs-14","number":14,"title":"Enot na Pamibi ni Joseph Smith","category":"opening","churchSongSlug":"joseph-smiths-first-prayer","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/joseph-smiths-first-prayer?lang=bik"},{"id":"bik-hcs-16","number":16,"title":"An Paratubos Nagadan","category":"sacrament","churchSongSlug":"behold-the-great-redeemer-die","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/behold-the-great-redeemer-die?lang=bik"},{"id":"bik-hcs-18","number":18,"title":"O Dios, Amang Sagkod Man","category":"sacrament","churchSongSlug":"o-god-the-eternal-father","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/o-god-the-eternal-father?lang=bik"},{"id":"bik-hcs-19","number":19,"title":"Kadonungan asin Pagkamoot","category":"sacrament","churchSongSlug":"how-great-the-wisdom-and-the-love","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/how-great-the-wisdom-and-the-love?lang=bik"},{"id":"bik-hcs-20","number":20,"title":"Si Jesus Inaking Dukha","category":"sacrament","churchSongSlug":"jesus-once-of-humble-birth","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/jesus-once-of-humble-birth?lang=bik"},{"id":"bik-hcs-21","number":21,"title":"Dios, Ama, Dangoda Man","category":"sacrament","churchSongSlug":"god-our-father-hear-us-pray","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/god-our-father-hear-us-pray?lang=bik"},{"id":"bik-hcs-22","number":22,"title":"Ako Nangangalas","category":"sacrament","churchSongSlug":"i-stand-all-amazed","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/i-stand-all-amazed?lang=bik"},{"id":"bik-hcs-24","number":24,"title":"Sa Harayo Digding Bulod","category":"sacrament","churchSongSlug":"there-is-a-green-hill-far-away","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/there-is-a-green-hill-far-away?lang=bik"},{"id":"bik-hcs-25","number":25,"title":"Magkanta Mag-omaw Kita sa Ngaran ni Jesus","category":"sacrament","churchSongSlug":"well-sing-all-hail-to-jesus-name","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/well-sing-all-hail-to-jesus-name?lang=bik"},{"id":"bik-hcs-26","number":26,"title":"Sa Mababang Boot","category":"sacrament","churchSongSlug":"in-humility-our-savior","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/in-humility-our-savior?lang=bik"},{"id":"bik-hcs-28","number":28,"title":"An Espiritu Nin Dios","category":"closing","churchSongSlug":"the-spirit-of-god","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/the-spirit-of-god?lang=bik"},{"id":"bik-hcs-30","number":30,"title":"Sa Toktok nin Bulod","category":"closing","churchSongSlug":"high-on-the-mountain-top","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/high-on-the-mountain-top?lang=bik"},{"id":"bik-hcs-31","number":31,"title":"Sabihon, Ano an Katotohanan","category":"closing","churchSongSlug":"oh-say-what-is-truth","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/oh-say-what-is-truth?lang=bik"},{"id":"bik-hcs-32","number":32,"title":"Mag-ogma Gabos","category":"closing","churchSongSlug":"now-let-us-rejoice","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/now-let-us-rejoice?lang=bik"},{"id":"bik-hcs-34","number":34,"title":"Panahon na Gibohon an Tama","category":"closing","churchSongSlug":"do-what-is-right","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/do-what-is-right?lang=bik"},{"id":"bik-hcs-36","number":36,"title":"Salamat, O Dios, Sa Propeta","category":"closing","churchSongSlug":"we-thank-thee-o-god-for-a-prophet","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/we-thank-thee-o-god-for-a-prophet?lang=bik"},{"id":"bik-hcs-38","number":38,"title":"An Paratubos Ko Buhay Na","category":"closing","churchSongSlug":"i-know-that-my-redeemer-lives","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/i-know-that-my-redeemer-lives?lang=bik"},{"id":"bik-hcs-40","number":40,"title":"An Dios Mapasaimo Lugod","category":"closing","churchSongSlug":"god-be-with-you-till-we-meet-again","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/god-be-with-you-till-we-meet-again?lang=bik"},{"id":"bik-hcs-42","number":42,"title":"O Ama Ko","category":"closing","churchSongSlug":"o-my-father","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/o-my-father?lang=bik"},{"id":"bik-hcs-44","number":44,"title":"Harong na May Pagyaba","category":"themes","churchSongSlug":"love-at-home","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/love-at-home?lang=bik"},{"id":"bik-hcs-46","number":46,"title":"Minsan Sain","category":"themes","churchSongSlug":"ill-go-where-you-want-me-to-go","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/ill-go-where-you-want-me-to-go?lang=bik"},{"id":"bik-hcs-48","number":48,"title":"Namibi Ka Daw?","category":"themes","churchSongSlug":"did-you-think-to-pray","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/did-you-think-to-pray?lang=bik"},{"id":"bik-hcs-50","number":50,"title":"Omaw sa Nikihuron ki Jehova","category":"themes","churchSongSlug":"praise-to-the-man","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/praise-to-the-man?lang=bik"},{"id":"bik-hcs-52","number":52,"title":"Sa Kapatagan Kan Judea","category":"themes","churchSongSlug":"far-far-away-on-judeas-plains","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/far-far-away-on-judeas-plains?lang=bik"},{"id":"bik-hcs-53","number":53,"title":"Bangging Matuninong","category":"themes","churchSongSlug":"silent-night","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/silent-night?lang=bik"},{"id":"bik-hcs-54","number":54,"title":"Si Cristo Buhay Ngonian","category":"themes","churchSongSlug":"christ-the-lord-is-risen-today","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/christ-the-lord-is-risen-today?lang=bik"},{"id":"bik-hcs-55","number":55,"title":"Buhay Na Siya!","category":"themes","churchSongSlug":"he-is-risen","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/he-is-risen?lang=bik"},{"id":"bik-hcs-58","number":58,"title":"Aki Ako nin Dios","category":"children","churchSongSlug":"i-am-a-child-of-god","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/i-am-a-child-of-god?lang=bik"},{"id":"bik-hcs-59","number":59,"title":"An Ama Ko Buhay","category":"children","churchSongSlug":"i-know-my-father-lives","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/i-know-my-father-lives?lang=bik"},{"id":"bik-hcs-60","number":60,"title":"Inisip Ko An Istoriang Nabasa Ko","category":"children","churchSongSlug":"i-think-when-i-read-that-sweet-story","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/i-think-when-i-read-that-sweet-story?lang=bik"},{"id":"bik-hcs-61","number":61,"title":"Salamat, Mahal na Ama","category":"children","churchSongSlug":"i-thank-thee-dear-father","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/i-thank-thee-dear-father?lang=bik"},{"id":"bik-hcs-62","number":62,"title":"Tinawan Ako kan Kagurangnan nin Templo","category":"children","churchSongSlug":"the-lord-gave-me-a-temple","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/the-lord-gave-me-a-temple?lang=bik"},{"id":"bik-hcs-63","number":63,"title":"Gusto Kong Maboot sa Kapwa","category":"children","churchSongSlug":"kindness-begins-with-me","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/kindness-begins-with-me?lang=bik"},{"id":"bik-hcs-64","number":64,"title":"Tama Nanggad an Gibohon","category":"children","churchSongSlug":"dare-to-do-right","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/dare-to-do-right?lang=bik"},{"id":"bik-hcs-65","number":65,"title":"Manga Plake na Bulawan","category":"children","churchSongSlug":"the-golden-plates","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/the-golden-plates?lang=bik"},{"id":"bik-hcs-66","number":66,"title":"Tukduan Mo Ako na Maglakaw","category":"children","churchSongSlug":"teach-me-to-walk-in-the-light","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/teach-me-to-walk-in-the-light?lang=bik"},{"id":"bik-hcs-67","number":67,"title":"Magtiripon Lumuhod Man","category":"children","churchSongSlug":"family-prayer","source":"https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs/family-prayer?lang=bik"}]};
  const bikolDraft={"schemaVersion":1,"locale":"bik","displayName":"Bikol (Bicolano)","reviewStatus":"draft-native-speaker-review-required","sourceBasis":["https://www.churchofjesuschrist.org/study/manual/translations-and-downloads/languages/bikolano?lang=eng","https://www.churchofjesuschrist.org/study/manual/hymns-and-childrens-songs?lang=bik","https://www.churchofjesuschrist.org/study/manual/general-handbook/29-meetings-in-the-church?lang=eng"],"officialTranslation":false,"strings":{"programLanguage":"Wika kan programa","hymnEdition":"Edisyon kan mga himno","sacramentMeeting":"Pagtipon para sa Sacramento","sacramentMeetingAgenda":"Programa kan pagtipon para sa Sacramento","welcome":"Pag-abiabi","presiding":"Namomoon","conducting":"Nangnginot sa pagtipon","date":"Petsa","time":"Oras","place":"Lugar","announcements":"Mga pahibaro","activities":"Mga aktibidad","openingHymn":"Himno sa pagbukas","openingPrayer":"Pamibi sa pagbukas","musicLeader":"Tagapanginot sa pagkanta","pianist":"Paratugtog nin piyano","wardBusiness":"Mga bagay na para sa ward","sacramentHymn":"Himno para sa Sacramento","administrationSacrament":"Administration of the sacrament","speaker":"Tagapagtaram","speakers":"Mga tagapagtaram","intermediateHymn":"Himno sa tahaw kan pagtipon","closingHymn":"Himno sa pagsarado","closingPrayer":"Pamibi sa pagsarado","notes":"Mga nota","preview":"Hilingon an programa","print":"I-print","share":"Ibahagi","edit":"Baguhon","save":"I-save","cancel":"Kanselahon","unassigned":"Mayo pang nakatalaga","bikolNumber":"Numero sa edisyon na Bikol","englishFallback":"English (bakas na wika)","draftReviewNotice":"Draft na pagsalin sa Bikol; kaipuhan repasohon nin parataraam na Bikol.","officialHymnSource":"Opisyal na reperensya kan himno"},"englishFallbackKeys":["administrationSacrament"],"officerNames":{"Bishop":"Bishop","Bishopric":"Bishopric","Branch President":"Branch President","Stake President":"Stake President"},"templates":{"welcome":"Marhay na aga po sa gabos. Inaabiabi mi po kamo sa satuyang pagtipon para sa Sacramento, lalo na an mga bisita.","welcomeTimeNeutral":"Inaabiabi mi po kamo sa satuyang pagtipon para sa Sacramento, lalo na an mga bisita.","presiding":"An namomoon po sa pagtipon iyo si {presiding}.","conducting":"Ako po si {conducting}, na nangnginot sa pagtipon na ini.","announcements":"May mga pahibaro po kita: {announcements}","openingHymn":"An satuyang himno sa pagbukas iyo an {openingHymn}, numero {openingNumber}.","openingPrayer":"Pagkatapos, si {openingPrayer} an mamibi.","business":"Sunod po an mga bagay na para sa ward: {wardBusiness}","sacramentHymn":"Ngunyan, magkantahon kita kan himno para sa Sacramento, {sacramentHymn}, numero {sacramentNumber}.","administrationSacrament":"Administration of the sacrament","speaker":"An satuyang tagapagtaram iyo si {speaker}.","intermediateHymn":"Magkantahon kita kan {intermediateHymn}, numero {intermediateNumber}.","closingHymn":"An satuyang himno sa pagsarado iyo an {closingHymn}, numero {closingNumber}.","closingPrayer":"Pagkatapos, si {closingPrayer} an mamibi."},"notes":["Original app-adapted prose, NOT official Church translation. Native review required, especially officer titles and ritual headings.","Never insert prayer text, sacrament prayers, lyrics, audio, notation, or translated hymn titles.","Omit each sentence when its required placeholder(s) are absent; never stringify null or present unassigned placeholder as a person. Preserve custom text entered by user. Use time-neutral welcome if start time unknown."]};
  const bikolLabels={
    "Sacrament Meeting":"sacramentMeeting","Welcome":"welcome","Announcements":"announcements",
    "Opening hymn":"openingHymn","Opening prayer":"openingPrayer","Ward business":"wardBusiness",
    "Sacrament hymn":"sacramentHymn","Administration of the sacrament":"administrationSacrament",
    "Speaker":"speaker","Speakers":"speakers","Closing hymn":"closingHymn","Closing prayer":"closingPrayer",
    "Activity":"activities","Presiding":"presiding","Conducting":"conducting","Music leader":"musicLeader",
    "Accompanist":"pianist","Date":"date","Time":"time","Location":"place"
  };
  const bikolText=(value)=>{
    const key=bikolLabels[value];
    return key&&!bikolDraft.englishFallbackKeys.includes(key)?bikolDraft.strings[key]:value+" (English)";
  };
  const bikolEntry=(item)=>{
    const identity=item?.hymnIdentity;
    return identity?.editionId===bikolManifest.editionId
      ? bikolManifest.entries.find(entry=>entry.id===identity.entryId&&entry.number===identity.number&&entry.title===identity.title)||null
      : null;
  };
  const hasHymn=item=>!!bikolEntry(item)||[...(item.num||[]),...(item.text||[])].some(Boolean);
  const selectBikol=(item,entry)=>{
    item.hymnIdentity={editionId:bikolManifest.editionId,entryId:entry.id,number:entry.number,title:entry.title,churchSongSlug:entry.churchSongSlug};
    item.hymnEdition=3;
    item.stale=item.script.map(Boolean);
  };
  const bikolSearch=query=>{
    const q=String(query||"").trim().toLocaleLowerCase().replace(/^#/,"");
    return bikolManifest.entries.filter(entry=>!q||String(entry.number).startsWith(q)||entry.title.toLocaleLowerCase().includes(q)||entry.category.includes(q));
  };
  const bikolSentence=(template,values={})=>{
    if(!template)return "";
    let missing=false;
    const value=template.replace(/\{(\w+)\}/g,(_,key)=>{
      if(values[key]===undefined||values[key]===null||String(values[key]).trim()===""){missing=true;return "";}
      return String(values[key]);
    });
    return missing?"":value;
  };
  function bikolScript(program,items,labels){
    const templates=bikolDraft.templates;
    const join=(...parts)=>parts.filter(Boolean).join("\n\n");
    return items.filter(item=>!item.hidden).map(item=>{
      const label=labels[item.k]||"Program item (English)";
      const name=String(item.name||"").trim();
      const text=(item.text?.[3]||item.text?.find(Boolean)||"").trim();
      const custom=item.script?.[3]?.trim()||item.script?.find(value=>value?.trim())||"";
      let cue="",out="";
      if(custom){out=custom;if(!item.script?.[3]?.trim())cue="Original custom script retained (English/previous language)";}
      else if(item.k===0){
        const roles=program.roles||[];
        out=join(program.k===0?bikolSentence(templates.welcomeTimeNeutral):"Inaabiabi mi po kamo.",bikolSentence(templates.presiding,{presiding:roles[0]}),bikolSentence(templates.conducting,{conducting:roles[1]}),text);
      }else if([2,5,10].includes(item.k)){
        const h=ee(item,3),key=item.k===2?"opening":item.k===5?"sacrament":"closing";
        out=bikolSentence(templates[key+"Hymn"],{[key+"Hymn"]:h.title,[key+"Number"]:h.number});
        if(h.title&&h.number&&h.editionIndex!==3)cue="Using "+h.edition+" hymn edition; original title/number retained.";
        if(h.editionIndex===3)cue="Bikol edition · Official hymn #"+h.number;
        if(!out&&h.title)out=h.title;
      }else if(item.k===3||item.k===11){
        const key=item.k===3?"openingPrayer":"closingPrayer";
        out=join(bikolSentence(templates[key],{[key]:name}),text);
      }else if(item.k===7){
        out=join(bikolSentence(templates.speaker,{speaker:name}),text);
      }else if(item.k===1){out=bikolSentence(templates.announcements,{announcements:text});}
      else if(item.k===4){out=bikolSentence(templates.business,{wardBusiness:text});}
      else if(item.k===6){cue="Administration of the sacrament (English fallback)";out=text;}
      else out=join(name,text);
      return {...item,label,cue,text:out};
    });
  }
  function ee(e, t) {
    // Saved hymn edition is independent from the language of the program.
    // Legacy items have no explicit edition: preserve their previous behavior.
    const explicit = Number.isInteger(e.hymnEdition) && e.hymnEdition >= 0 && e.hymnEdition < D.length;
    const requested = explicit ? e.hymnEdition : t;
    const bik=bikolEntry(e);
    if(requested===3&&bik)return {number:String(bik.number),title:bik.title,fallback:"",edition:D[3],editionIndex:3,explicit,source:bik.source,identity:e.hymnIdentity};
    let n = (t) => e.num[t]?.trim() || e.text[t]?.trim(),
      r = requested<3&&n(requested) ? requested : D.slice(0,3).findIndex((_, t) => n(t));
    return {
      number: e.num[r]?.trim() || ``,
      title: e.text[r]?.trim() || ``,
      fallback: r >= 0 && r !== requested ? D[r] : ``,
      edition: r >= 0 ? D[r] : ``,
      editionIndex: r,
      explicit,
    };
  }
  const resolveHymnEdition = ee;
  const ma = JSON.parse(
    `[[["1","The Morning Breaks"],["1","Umaga Na"],["1","Miabut nang Kabuntagon"]],[["2","The Spirit of God"],["2","Espiritu ng Diyos"],["2","Ang Espiritu sa Dios"]],[["3","Now Let Us Rejoice"],["3","Tayo’y Magalak"],["3","Karon Kita Maglipay"]],[["4","Truth Eternal"],["11","Katotohanan ng Diyos"],["4","Mahangturon nga Kamatuoran"]],[["5","High on the Mountain Top"],["4","Sa Tuktok ng Bundok"],["5","Ibabaw sa Bukid"]],[["6","Redeemer of Israel"],["5","Manunubos ng Israel"],["6","Manunubos sa Israel"]],[["7","Israel, Israel, God Is Calling"],["6","Israel, Diyos ay Tumatawag"],["7","Israel, Israel Dios Nagtawag"]],[["8","Awake and Arise"],["7","Gising, Magbangon"],["8","Pagmata ug Bangon"]],[["9","Come, Rejoice"],null,null],[["10","Come, Sing to the Lord"],["9","Sa Panginoon, Tayo ay Umawit"],["36","Dali, Awitan ang Ginoo"]],[["11","What Was Witnessed in the Heavens?"],null,null],[["12","’Twas Witnessed in the Morning Sky"],null,null],[["13","An Angel from on High"],["10","Minsan May Isang Anghel"],["11","Ang Anghel nga Gikan sa Kalangitan"]],[["14","Sweet Is the Peace the Gospel Brings"],["13","Kapayapaan ang Dulot N’yaring Ebanghelyo"],["12","Katam-is sa Kalinaw nga Dala sa Ebanghelyo"]],[["15","I Saw a Mighty Angel Fly"],null,null],[["16","What Glorious Scenes Mine Eyes Behold"],null,null],[["17","Awake, Ye Saints of God, Awake!"],["8","Mga Banal ng Diyos, Gising!"],["9","Pagmata Kamo Santos sa Dios!"]],[["18","The Voice of God Again Is Heard"],["12","Muli Nating Naririnig"],["10","Ang Tingog sa Dios Madunggan na Usab"]],[["19","We Thank Thee, O God, for a Prophet"],["15","Salamat, O Diyos, sa Aming Propeta"],["13","Salamat, O Dios sa Propeta"]],[["20","God of Power, God of Right"],["19","Diyos ng Kapangyarihan"],["14","Dios sa Gahum, Dios sa Katarung"]],[["21","Come, Listen to a Prophet’s Voice"],["14","Halina, Tinig ng Propeta’y Dinggin"],["15","Dali, ug Paminawon Nato ang Pulong sa Propeta"]],[["22","We Listen to a Prophet’s Voice"],["16","Tinig ng Propeta"],["16","Maminaw Kita sa Propeta"]],[["23","We Ever Pray for Thee"],["17","Para sa Inyo Kami’y Nagdarasal"],["17","Amo Ka nga Giampo sa Kanunay"]],[["24","God Bless Our Prophet Dear"],["18","Ang Aming Propeta’y Basbasan Nawa"],["18","Dios Panalangini ang Among Propeta"]],[["25","Now We’ll Sing with One Accord"],null,null],[["26","Joseph Smith’s First Prayer"],["20","Unang Panalangin ni Joseph Smith"],["21","Unang Pag-ampo ni Joseph Smith"]],[["27","Praise to the Man"],["21","Purihin ang Propeta"],["19","Pagdayeg sa Tawo"]],[["28","Saints, Behold How Great Jehovah"],null,null],[["29","A Poor Wayfaring Man of Grief"],["22","Isang Taong Manlalakbay"],["20","Ang Subo nga Magpapanaw"]],[["30","Come, Come, Ye Saints"],["23","Mga Banal, Halina"],["23","Mga Santos Dali Na"]],[["31","O God, Our Help in Ages Past"],null,null],[["32","The Happy Day at Last Has Come"],null,null],[["33","Our Mountain Home So Dear"],null,null],[["34","O Ye Mountains High"],["24","Kay Tayog na Bundok"],["25","O Kabukiran nga Halangdon"]],[["35","For the Strength of the Hills"],["25","Sa Tatag N’yaring Kabundukan"],["22","Sa Lig-ong mga Kabungturan"]],[["36","They, the Builders of the Nation"],null,null],[["37","The Wintry Day, Descending to Its Close"],null,null],[["38","Come, All Ye Saints of Zion"],["26","Mga Banal ng Sion"],null],[["39","O Saints of Zion"],null,null],[["40","Arise, O Glorious Zion"],null,null],[["41","Let Zion in Her Beauty Rise"],null,null],[["42","Hail to the Brightness of Zion’s Glad Morning!"],null,null],[["43","Zion Stands with Hills Surrounded"],null,null],[["44","Beautiful Zion, Built Above"],["27","Kaygandang Sion, Nasa Langit"],["26","Nindot nga Zion, Gitukod"]],[["45","Lead Me into Life Eternal"],["28","Sa Walang Hangganang Buhay"],["27","Giyahi Ako Padulong sa Kinabuhing Dayon"]],[["46","Glorious Things of Thee Are Spoken"],null,null],[["47","We Will Sing of Zion"],null,null],[["48","Glorious Things Are Sung of Zion"],null,null],[["49","Adam-ondi-Ahman"],null,null],[["50","Come, Thou Glorious Day of Promise"],null,null],[["51","Sons of Michael, He Approaches"],null,null],[["52","The Day Dawn Is Breaking"],["29","Ang Araw ay Sumisikat"],["28","Duol na ang Kaadlawon"]],[["53","Let Earth’s Inhabitants Rejoice"],null,null],[["54","Behold, the Mountain of the Lord"],null,null],[["55","Lo, the Mighty God Appearing!"],null,null],[["56","Softly Beams the Sacred Dawning"],null,null],[["57","We’re Not Ashamed to Own Our Lord"],["31","’Di Namin Ikinahihiya"],["32","Dili Nato Ikaulaw ang Dios"]],[["58","Come, Ye Children of the Lord"],["30","O mga Anak ng Diyos"],["29","Duol, Kamo mga Anak sa Ginoo"]],[["59","Come, O Thou King of Kings"],["32","Halina, Hari ng Lahat"],["30","Dali, O Hari sa mga Hari"]],[["60","Battle Hymn of the Republic"],null,null],[["61","Raise Your Voices to the Lord"],null,null],[["62","All Creatures of Our God and King"],["34","O Bawat Nilalang ng Diyos"],["31","Tanan nga Nilalang sa Atong Dios"]],[["63","Great King of Heaven"],null,null],[["64","On This Day of Joy and Gladness"],null,null],[["65","Come, All Ye Saints Who Dwell on Earth"],null,null],[["66","Rejoice, the Lord Is King!"],["33","Panginoo’y Hari!"],["33","Paglipay, ang Ginoo Hari!"]],[["67","Glory to God on High"],["37","Luwalhati sa Ating Diyos"],["24","Himaya sa Dios sa Kahitas-an"]],[["68","A Mighty Fortress Is Our God"],["36","Diyos Natin ay Moog na Matibay"],["34","Kutang Malig-on ang Atong Dios"]],[["69","All Glory, Laud, and Honor"],["38","Luwalhati at Papuri"],["35","Tanan nga Pagdayeg ug Himaya"]],[["70","Sing Praise to Him"],null,null],[["71","With Songs of Praise"],["39","Diyos ay Ating Sinasamba"],["37","Mga Awit sa Pagdayeg"]],[["72","Praise to the Lord, the Almighty"],null,["39","Daygon ang Dios, nga Gamhanan"]],[["73","Praise the Lord with Heart and Voice"],null,null],[["74","Praise Ye the Lord"],null,null],[["75","In Hymns of Praise"],["41","Mga Himig ng Papuri"],["38","Awit sa Pagdayeg"]],[["76","God of Our Fathers, We Come unto Thee"],null,null],[["77","Great Is the Lord"],null,null],[["78","God of Our Fathers, Whose Almighty Hand"],["40","Diyos na Lubhang Makapangyarihan"],["48","Dios sa Among mga Amahan"]],[["79","With All the Power of Heart and Tongue"],null,null],[["80","God of Our Fathers, Known of Old"],null,null],[["81","Press Forward, Saints"],["43","Magpunyagi, mga Banal"],["42","Padayon mga Santos"]],[["82","For All the Saints"],["42","Alang-alang Sa Yumaong Banal"],["41","Alang sa Tanan nga mga Santos"]],[["83","Guide Us, O Thou Great Jehovah"],["45","Gabayan Kami, O Jehova"],["40","Giyahi, Kami Jehova"]],[["84","Faith of Our Fathers"],["46","O Pananalig ng Ating Lahi"],["43","Pagtuo sa Atong mga Amahan"]],[["85","How Firm a Foundation"],["47","Saligang Kaytibay"],["44","Unsa Kalig-on ang Tukuranan"]],[["86","How Great Thou Art"],["48","Dakilang Diyos"],["45","Gamhanan Ka"]],[["87","God Is Love"],["50","Diyos ay Pag-ibig"],["49","Ang Dios Gugma"]],[["88","Great God, Attend While Zion Sings"],null,null],[["89","The Lord Is My Light"],["49","Tanglaw Ko ang Diyos"],["46","Ang Dios Kahayag Ko"]],[["90","From All That Dwell below the Skies"],null,null],[["91","Father, Thy Children to Thee Now Raise"],null,null],[["92","For the Beauty of the Earth"],["35","Para sa Angking Kariktan ng Mundo"],["47","Sa Katahum sa Yuta"]],[["93","Prayer of Thanksgiving"],["51","Panalangin ng Pasasalamat"],["51","Pag-ampo sa Pasalamat"]],[["94","Come, Ye Thankful People"],["52","Salamat sa Ating Diyos"],["52","Ngari, Kamong Mapasalamaton"]],[["95","Now Thank We All Our God"],null,null],[["96","Dearest Children, God Is Near You"],["44","Mga Bata, Diyos ay Malapit"],["50","Pinalangga nga mga Anak, ang Dios Duol Kaninyo"]],[["97","Lead, Kindly Light"],["53","Liwanag sa Gitna Nitong Dilim"],["53","Giyahi, Maloloy-on nga Kahayag"]],[["98","I Need Thee Every Hour"],["54","Kailangan Ko Kayo"],["54","Nagkinahanglan Ko Nimo sa Matag Takna"]],[["99","Nearer, Dear Savior, to Thee"],null,null],[["100","Nearer, My God, to Thee"],["55","Sa Inyo, Aking Diyos, Lumalapit"],["55","Mas Magpaduol Ko Dios Kanimo"]],[["101","Guide Me to Thee"],null,null],[["102","Jesus, Lover of My Soul"],["56","O Jesus na Umiibig"],["56","Jesus, Mahigugmaon sa Kalag Ko"]],[["103","Precious Savior, Dear Redeemer"],["57","Tagapagligtas na Tunay"],["58","Bililhon nga Manluluwas, Mahal nga Manunubos"]],[["104","Jesus, Savior, Pilot Me"],["58","O Jesus, Maging Gabay Ko"],["57","Jesus, Ako Giyahi"]],[["105","Master, the Tempest Is Raging"],["60","Guro, Bagyo’y Nagngangalit"],["60","Agalon, ang Unos Kapintas"]],[["106","God Speed the Right"],["61","Diyos ang Gabay"],["65","Katarung Ubanan Sa Dios"]],[["107","Lord, Accept Our True Devotion"],null,null],[["108","The Lord Is My Shepherd"],["62","Ang Panginoon Ay Pastol Kong Tunay"],["61","Ang Dios ang Akong Magbalantay"]],[["109","The Lord My Pasture Will Prepare"],["63","Pastulan Ko ay Alay ng Diyos"],["62","Ginoo Nako Moandam"]],[["110","Cast Thy Burden upon the Lord"],null,null],[["111","Rock of Ages"],null,["59","Pagkalig-on nga Bato"]],[["112","Savior, Redeemer of My Soul"],null,null],[["113","Our Savior’s Love"],["64","Ang Pag-ibig ng Ating Tagapagligtas"],["63","Gugma sa Atong Manluluwas"]],[["114","Come unto Him"],["65","Mangagsilapit sa Kanya"],["67","Duol Ngadto Kaniya"]],[["115","Come, Ye Disconsolate"],["70","Halina, Mga Nalulumbay"],["72","Duol, Mong Naguol"]],[["116","Come, Follow Me"],["67","Magsisunod Kayo sa Akin"],["64","Dali, Sunod Mo Kanako"]],[["117","Come unto Jesus"],["68","Magsipaglapit kay Jesucristo"],["66","Duol Kang Jesus"]],[["118","Ye Simple Souls Who Stray"],null,null],[["119","Come, We That Love the Lord"],["66","Halina, Mga Nagmamahal sa Diyos"],["69","Sa Nagmahal sa Dios, Ngari Maglipay Ta"]],[["120","Lean on My Ample Arm"],null,null],[["121","I’m a Pilgrim, I’m a Stranger"],null,null],[["122","Though Deepening Trials"],["69","Kayrami Man ng Pagsubok"],["68","Bisan sa Grabe nga Pagsulay"]],[["123","Oh, May My Soul Commune with Thee"],null,null],[["124","Be Still, My Soul"],["71","Pumayapa, Aking Kaluluwa"],["70","Akong Kalag, Magmalinawon"]],[["125","How Gentle God’s Commands"],["73","Banayad ang Utos ng Diyos"],["71","Unsa Kalumo ang Sugo sa Dios"]],[["126","How Long, O Lord Most Holy and True"],null,null],[["127","Does the Journey Seem Long?"],null,null],[["128","When Faith Endures"],["72","Kung Mananalig Kailanman"],["74","Kon Molahutay ang Pagtuo"]],[["129","Where Can I Turn for Peace?"],["74","Saan Naroon ang Aking Kapayapaan?"],["75","Ang Kalinaw Asa Ko Pangitaa?"]],[["130","Be Thou Humble"],["75","Magpakumbaba Ka"],["76","Magmapainubsanon Ka"]],[["131","More Holiness Give Me"],["80","Kabanalang Lalo, Aking Kahilingan"],["77","Dugang Kabalaan Hatagi Ako"]],[["132","God Is in His Holy Temple"],null,null],[["133","Father in Heaven"],["59","O Diyos sa Langit"],null],[["134","I Believe in Christ"],["76","Ako’y Naniniwala kay Cristo"],["78","Nagtuo Ako Kang Kristo"]],[["135","My Redeemer Lives"],["77","Ang Manunubos Ko’y Buhay"],["79","Buhi ang Akong Manunubos"]],[["136","I Know That My Redeemer Lives"],["78","Buhay ang Aking Manunubos"],["80","Buhi ang Manunubos Ko, Niini Nasayud Ako"]],[["137","Testimony"],["79","Patotoo"],["81","Pagpamatuod"]],[["138","Bless Our Fast, We Pray"],null,null],[["139","In Fasting We Approach Thee"],null,null],[["140","Did You Think to Pray?"],["82","Naisip Bang Manalangin?"],["82","Ikaw Naghunahuna Ba sa Pag-ampo?"]],[["141","Jesus, the Very Thought of Thee"],["83","Jesus, ang Inyong Alaala"],["83","Jesus, ang Paghunahuna Ko Kanimo Katam-is"]],[["142","Sweet Hour of Prayer"],["84","Sintang Oras ng Dalangin"],["84","Tam-is nga Takna sa Pag-ampo"]],[["143","Let the Holy Spirit Guide"],["85","Banal na Espiritu"],["85","Paggiyaha ang Espiritu"]],[["144","Secret Prayer"],["86","Dalanging Taimtim"],["86","Hilum nga Pag-ampo"]],[["145","Prayer Is the Soul’s Sincere Desire"],["81","Panalangi’y Mithiing Tunay"],["87","Pag-ampo mao ang Sinsero nga Tinguha sa Kalag"]],[["146","Gently Raise the Sacred Strain"],["87","Sagradong Himig ay Awitin"],["88","Ihinay ang Pagkanta"]],[["147","Sweet Is the Work"],["89","O Kaylugod na Gawain"],["89","Matahum ang Buhat"]],[["148","Sabbath Day"],null,null],[["149","As the Dew from Heaven Distilling"],["88","Tulad ng Hamog na Nagmula sa Langit"],["73","Sama sa Yamog Gikan sa Langit"]],[["150","O Thou Kind and Gracious Father"],null,null],[["151","We Meet, Dear Lord"],null,null],[["152","God Be with You Till We Meet Again"],["90","Patnubayan Ka Nawa ng Diyos"],["90","Ang Dios Magauban Kanimo"]],[["153","Lord, We Ask Thee Ere We Part"],["91","Dalangin sa Paglisan"],["91","Dios, sa Among Pagbiya Panalangini Kami"]],[["154","Father, This Hour Has Been One of Joy"],null,null],[["155","We Have Partaken of Thy Love"],null,null],[["156","Sing We Now at Parting"],["98","Awit sa Paglisan"],["94","Kita Manag-awit sa Pagpanamilit"]],[["157","Thy Spirit, Lord, Has Stirred Our Souls"],null,null],[["158","Before Thee, Lord, I Bow My Head"],["92","Sa Harap N’yo, Panginoon"],["92","Kanimo, Dios, Moyukbo Ko"]],[["159","Now the Day Is Over"],["94","Paglipas ng Araw"],["93","Misalop Nang Adlaw"]],[["160","Softly Now the Light of Day"],["93","Ang Araw ay Lumalamlam"],null],[["161","The Lord Be with Us"],null,null],[["162","Lord, We Come before Thee Now"],null,null],[["163","Lord, Dismiss Us with Thy Blessing"],["95","Biyaya Sana’y Igawad"],["95","Ginoo Pabiyaa Mi Uban sa Panalangin Mo"]],[["164","Great God, to Thee My Evening Song"],null,null],[["165","Abide with Me; ’Tis Eventide"],["96","Manatili sa ’King Tabi"],["96","Uban Nako; Gabii na"]],[["166","Abide with Me!"],["97","Manatili sa Piling Ko"],["97","Ubani Ako!"]],[["167","Come, Let Us Sing an Evening Hymn"],null,null],[["168","As the Shadows Fall"],null,null],[["169","As Now We Take the Sacrament"],["99","Habang Aming Tinatanggap"],["98","Karon sa Atong Pag-ambit sa Sakramento"]],[["170","God, Our Father, Hear Us Pray"],["101","Ama Namin, Kami’y Dinggin"],["99","Amahan, Kami Dungga"]],[["171","With Humble Heart"],["100","Aba ang Puso"],["100","Mapainubsanong mga Kasingkasing"]],[["172","In Humility, Our Savior"],["102","Aba Naming Kahilingan"],["102","Sa Pagpaubos, Among Manluluwas"]],[["173","While of These Emblems We Partake"],null,null],[["174","While of These Emblems We Partake"],["103","Habang Ating Tinatanggap"],["104","Sa Pag-ambit sa Sakramento"]],[["175","O God, the Eternal Father"],["104","Amang Walang Hanggan"],["105","O Dios, ang Amahan nga Walay Katapusan"]],[["176","’Tis Sweet to Sing the Matchless Love"],["105","Awit ang Papuri sa Pag-ibig"],["101","Pagkatam-is nga Kantahon sa Gugma Niyang Walay Sama"]],[["177","’Tis Sweet to Sing the Matchless Love"],null,null],[["178","O Lord of Hosts"],null,null],[["179","Again, Our Dear Redeeming Lord"],null,null],[["180","Father in Heaven, We Do Believe"],["106","Ama, Kami’y Nananalig"],["103","Amahan sa Langit, Kami Mituo"]],[["181","Jesus of Nazareth, Savior and King"],["107","Jesus ng Nazaret, Aming Hari"],["106","Jesus sa Nazaret, Hari ug Dios"]],[["182","We’ll Sing All Hail to Jesus’ Name"],["108","Tayo’y Magpuri Kay Jesus"],["107","Atong Isinggit ang Awit sa Ngalan ni Jesus"]],[["183","In Remembrance of Thy Suffering"],null,null],[["184","Upon the Cross of Calvary"],["114","Doon sa Krus sa Kalbaryo"],["113","Didto sa Krus sa Kalbaryo"]],[["185","Reverently and Meekly Now"],["109","Mapitagan at Aba"],["108","Pagmatinahuron Na"]],[["186","Again We Meet around the Board"],null,null],[["187","God Loved Us, So He Sent His Son"],["110","Dahil Tayo’y Mahal ng Diyos"],["109","Kita sa Dios Gihigugma, Anak Niya Gipadala"]],[["188","Thy Will, O Lord, Be Done"],["111","Ama, Kayo ang Susundin"],["110","Ginoo Ikaw Matuman"]],[["189","O Thou, Before the World Began"],null,null],[["190","In Memory of the Crucified"],["112","Bilang Paggunita kay Cristo"],["111","Paghinumdom sa Gilansang"]],[["191","Behold the Great Redeemer Die"],["113","Masdan N’yo ang Anak ng Diyos"],["112","Ang Manunubos Sud-onga"]],[["192","He Died! The Great Redeemer Died"],null,null],[["193","I Stand All Amazed"],["115","Ako ay Namangha"],["114","Ako Nagpabilin nga Natingala"]],[["194","There Is a Green Hill Far Away"],["117","May Luntiang Burol"],["115","Adunay Usa ka Labong nga Bungtod sa Layo"]],[["195","How Great the Wisdom and the Love"],["116","Dakilang Karunungan at Pagibig"],["116","Unsa Kadako sa Kaalam ug sa Gugma"]],[["196","Jesus, Once of Humble Birth"],["118","Jesus, Hamak nang Isilang"],["117","Jesus, Kanhi Kabus"]],[["197","O Savior, Thou Who Wearest a Crown"],null,null],[["198","That Easter Morn"],null,null],[["199","He Is Risen!"],["119","S’ya’y Nabuhay"],["118","Siya Nabanhaw!"]],[["200","Christ the Lord Is Risen Today"],["120","Si Cristo Ngayo’y Nabuhay"],["119","Kristo Nabanhaw Karon"]],[["201","Joy to the World"],["121","O Magsaya"],["120","Kalipay sa Kalibutan"]],[["202","Oh, Come, All Ye Faithful"],["122","Halina, Magdiwang"],["121","Dali, Kamong Maunungon"]],[["203","Angels We Have Heard on High"],["124","Anghel Aming Narinig"],["122","Mga Anghel Nadungog"]],[["204","Silent Night"],["125","Kay Tahimik ng Paligid"],["123","Mahilum nga Gabii"]],[["205","Once in Royal David’s City"],null,null],[["206","Away in a Manger"],["123","Doon sa Sabsaban"],["124","Didto sa Pasungan"]],[["207","It Came upon the Midnight Clear"],["126","Hatinggabi nang Dumating"],["125","Miabut Nianang Hayag nga Tungang Gabii"]],[["208","O Little Town of Bethlehem"],["127","Munting Bayan ng Betlehem"],["126","Gamay nga Lungsod sa Bethlehem"]],[["209","Hark! The Herald Angels Sing"],["128","Dinggin! Awit ng Anghel"],["128","Ang Anghel Paminawa!"]],[["210","With Wondering Awe"],null,null],[["211","While Shepherds Watched Their Flocks"],null,null],[["212","Far, Far Away on Judea’s Plains"],["130","Sa Kapatagan, sa May Judea"],["127","Sa Layo nga Patag sa Judea"]],[["213","The First Noel"],["131","Ang Unang Noel"],["130","Unang Noel"]],[["214","I Heard the Bells on Christmas Day"],["129","Mga Kampana’y Narinig sa Araw ng Pasko"],["129","Nabati Ko ang Kampana"]],[["215","Ring Out, Wild Bells"],null,null],[["216","We Are Sowing"],["132","Mga Binhi’y Ating Ipinupunla"],["131","Nagpugas Kita"]],[["217","Come, Let Us Anew"],null,null],[["218","We Give Thee But Thine Own"],["146","Bawat Handog Namin"],["143","Ihatag Kanimo"]],[["219","Because I Have Been Given Much"],["133","Dahil Biyaya sa Akin ay Kayrami"],["132","Kay Gihatagan Ko og Daghan"]],[["220","Lord, I Would Follow Thee"],["164","Panginoon, Kayo’y Laging Susundin"],["133","Sundon Ko Ikaw Ginoo"]],[["221","Dear to the Heart of the Shepherd"],["134","Nasa Puso ng Pastol"],["134","Gimahal sa Magbalantay"]],[["222","Hear Thou Our Hymn, O Lord"],null,null],[["223","Have I Done Any Good?"],["135","Ako Ba’y May Kabutihang Nagawa?"],["135","Nakabuhat Ba Ako og Maayo Karon?"]],[["224","I Have Work Enough to Do"],["136","Ako’y May Gawain Pa"],["136","May Buhaton pa Akong Daghan"]],[["225","We Are Marching On to Glory"],["142","Pasulong Tayo sa Luwalhati"],["137","Padulong Kami sa Himaya"]],[["226","Improve the Shining Moments"],["137","Buhay ay Pagbutihin"],["138","Palambuon ang mga Nindot nga Higayon"]],[["227","There Is Sunshine in My Soul Today"],["141","May Liwanag sa ’King Kaluluwa"],["139","Kalag Ko may Kasanag Karon"]],[["228","You Can Make the Pathway Bright"],["138","Kaya Mong Paningningin"],["140","Makabanwag Ka sa Dalan"]],[["229","Today, While the Sun Shines"],["139","Ngayon ay Kumilos"],["141","Karon, Nga Hayag Pa"]],[["230","Scatter Sunshine"],["140","Liwanag ay Ibahagi Mo"],["142","Ang Kahayag Nimo Isabwag"]],[["231","Father, Cheer Our Souls Tonight"],null,null],[["232","Let Us Oft Speak Kind Words"],["143","Tayo Nang Mag-usap Nang Marahan"],["144","Maayong Pulong Atong Gamiton"]],[["233","Nay, Speak No Ill"],null,null],[["234","Jesus, Mighty King in Zion"],null,null],[["235","Should You Feel Inclined to Censure"],null,null],[["236","Lord, Accept into Thy Kingdom"],null,null],[["237","Do What Is Right"],["144","Gawin ang Tama"],["145","Buhata Unsa ang Matarung"]],[["238","Behold Thy Sons and Daughters, Lord"],null,null],[["239","Choose the Right"],["145","Piliin ang Tama"],["146","Pilia ang Matarung"]],[["240","Know This, That Every Soul Is Free"],null,["147","Hibaloi, Nga ang Kalag May Kagawasan"]],[["241","Count Your Blessings"],["147","Mga Pagpapala ay Bilangin"],["148","Ipha ang Inyong Panalangin"]],[["242","Praise God, from Whom All Blessings Flow"],["155","Ating Purihin ang Ama"],["149","Daygon ang Dios, Tuburan sa mga Grasya"]],[["243","Let Us All Press On"],["148","Magpatuloy Tayo"],["150","Magpadayon Tang Tanan"]],[["244","Come Along, Come Along"],null,null],[["245","This House We Dedicate to Thee"],null,null],[["246","Onward, Christian Soldiers"],["149","O Mga Sundalong Sakop ni Cristo"],["151","Sulong, mga Kristohanong Kasundaluhan"]],[["247","We Love Thy House, O God"],null,null],[["248","Up, Awake, Ye Defenders of Zion"],["150","Mga Tagapagtanggol ng Sion, Bangon!"],["152","Pagmata, Tigbalantay sa Zion"]],[["249","Called to Serve"],["151","Tinawag Upang sa Diyos Maglingkod"],["153","Gitawag sa Pagserbisyo"]],[["250","We Are All Enlisted"],["152","Tayo ay Kasapi"],["154","Gitawag Kitang Tanan"]],[["251","Behold! A Royal Army"],["153","Masdan! Hukbong Kaygiting"],["155","Tan-awa ang Harianon nga Kasundaluhan"]],[["252","Put Your Shoulder to the Wheel"],["154","Lakas Mo ay Idagdag"],["156","Kakugi ang Gamiton"]],[["253","Like Ten Thousand Legions Marching"],null,null],[["254","True to the Faith"],["156","Tapat sa Pananampalataya"],["157","Matinud-anon sa Tinuohan"]],[["255","Carry On"],["157","Adhikain Ninyo’y Ituloy"],["158","Padayon"]],[["256","As Zion’s Youth in Latter Days"],["158","Bilang Mga Kabataang Sion"],["159","Mga Batan-on sa Zion"]],[["257","Rejoice! A Glorious Sound Is Heard"],null,null],[["258","O Thou Rock of Our Salvation"],["160","Saligan ng Kaligtasan"],["160","O Bato sa Among Kaluwasan"]],[["259","Hope of Israel"],["161","Pag-asa ng Israel"],["162","Paglaum sa Israel"]],[["260","Who’s on the Lord’s Side?"],["162","Sino’ng Panig sa Diyos?"],["161","Kinsay Dapig sa Dios?"]],[["261","Thy Servants Are Prepared"],null,null],[["262","Go, Ye Messengers of Glory"],null,null],[["263","Go Forth with Faith"],["163","May Pananampalatayang Sumulong"],["163","Lakaw Uban ang Hugot nga Pagtuo"]],[["264","Hark, All Ye Nations!"],["165","O, Makinig, Lahat ng Bansa!"],["164","Paminaw, Tanang Kanasuran!"]],[["265","Arise, O God, and Shine"],["166","O Diyos, Magliwanag"],["165","Ipakita, O Dios, ug Ipadan-ag"]],[["266","The Time Is Far Spent"],["167","Ang Paglipas ng Panahon"],["166","Duol Na Ang Takna"]],[["267","How Wondrous and Great"],["168","Dakila’t Sadyang Kahanga-hanga"],["167","Katingalahan ang Buhat Mo Dios"]],[["268","Come, All Whose Souls Are Lighted"],null,null],[["269","Jehovah, Lord of Heaven and Earth"],["170","Jehova na Panginoon ng Langit at Lupa"],["179","Jehova, ang Ginoo sa Langit ug Yuta"]],[["270","I’ll Go Where You Want Me to Go"],["171","Tutungo Ako Saanman"],["168","Moadto Ako Bisan Asa sa Pagbuot Mo"]],[["271","Oh, Holy Words of Truth and Love"],["169","Wikang Banal ng Pag-ibig at Katotohanan"],["169","O, Balaang Pulong sa Kamatuoran ug Gugma"]],[["272","Oh Say, What Is Truth?"],["173","Sabihin, Ano ang Katotohanan"],["170","Sulti, Unsa ang Kamatuoran?"]],[["273","Truth Reflects upon Our Senses"],["172","Ang Katotohanan Sa Atin"],["171","Modan-ag ang Kamatuoran"]],[["274","The Iron Rod"],["174","Ang Bakal na Gabay"],["172","Puthaw nga Gunitanan"]],[["275","Men Are That They Might Have Joy"],null,["173","Ang Tawo Gimugna Aron may Kalipay"]],[["276","Come Away to the Sunday School"],["175","Tayo na sa Panlinggong Paaralan"],["174","Pagdali Manambong Ta sa Sunday School"]],[["277","As I Search the Holy Scriptures"],["176","Habang Aking Binabasa"],["175","Sa Ako nga Pagsiksik sa Balaang Kasulatan"]],[["278","Thanks for the Sabbath School"],null,null],[["279","Thy Holy Word"],null,null],[["280","Welcome, Welcome, Sabbath Morning"],["177","Salubungin, Araw ng Pangilin"],["176","Hangupon Ta ang Kabuntagon sa Igpapahulay"]],[["281","Help Me Teach with Inspiration"],["159","Tulungan Akong Magturo"],["177","Giyahi Ko sa Pagtudlo"]],[["282","We Meet Again in Sabbath School"],null,null],[["283","The Glorious Gospel Light Has Shone"],null,null],[["284","If You Could Hie to Kolob"],null,null],[["285","God Moves in a Mysterious Way"],null,null],[["286","Oh, What Songs of the Heart"],["178","O, Awit ng Puso"],["178","O, Unsa ang Awit sa Kasingkasing"]],[["287","Rise, Ye Saints, and Temples Enter"],["179","Magbangon, mga Banal, at ang Templo ay Tunguhin"],null],[["288","How Beautiful Thy Temples, Lord"],["180","O Kayganda ng Templo N’yo, Panginoon"],["180","Kaanindot sa Templo Mo Ginoo"]],[["289","Holy Temples on Mount Zion"],null,null],[["290","Rejoice, Ye Saints of Latter Days"],null,null],[["291","Turn Your Hearts"],["181","Mga Puso N’yo’y Ibaling"],["181","Ablihi ang Inyong Kasingkasing"]],[["292","O My Father"],["182","Aking Ama"],["182","O Amahan Ko"]],[["293","Each Life That Touches Ours for Good"],["185","Bawat Buhay na Dumantay"],["183","Matag Tawo nga Motandog Kanamo sa Kamaayo"]],[["294","Love at Home"],["183","Pag-ibig sa Tahanan"],["184","Gugma sa Panimalay"]],[["295","O Love That Glorifies the Son"],["184","Pag-ibig na Luwalhati ni Cristo"],["185","Gugma nga Naghimaya sa Anak"]],[["296","Our Father, by Whose Name"],null,null],[["297","From Homes of Saints Glad Songs Arise"],null,null],[["298","Home Can Be a Heaven on Earth"],["186","Tahana’y Isang Langit"],["186","Panimalay Mahimo nga Langit sa Yuta"]],[["299","Children of Our Heavenly Father"],["187","Ang mga Anak ng Diyos"],["187","Mga Anak sa Amahan"]],[["300","Families Can Be Together Forever"],["188","Mag-anak ay Magsasamang Walang Hanggan"],["188","Mga Pamilya Mahimong Manag-uban sa Hangtud"]],[["301","I Am a Child of God"],["189","Ako ay Anak ng Diyos"],["189","Ako Anak sa Dios"]],[["302","I Know My Father Lives"],["190","Aking Ama’y Buhay"],["190","Ako Nasayud Akong Amahan Buhi"]],[["303","Keep the Commandments"],["191","Mga Kautusan sa Tuwina ay Sundin"],["191","Sundon ang Kasugoan"]],[["304","Teach Me to Walk in the Light"],["192","Turuang Lumakad sa Liwanag"],["192","Tudloi Ko Paglakaw sa Kahayag"]],[["305","The Light Divine"],["193","Ilaw na Banal"],["193","Balaang Kahayag"]],[["306","God’s Daily Care"],["194","Aruga ng Diyos"],["194","Inadlaw nga Pag-amuma sa Dios"]],[["307","In Our Lovely Deseret"],["195","Doon sa Aming Deseret"],["195","Deseret nga Matahum"]],[["308","Love One Another"],["196","Mahalin ang Bawat Isa"],["196","Maghigugmaay"]],[["309","As Sisters in Zion (Women)"],["197","Bilang Magkakapatid sa Sion (Kababaihan)"],["197","Isip Sisters sa Zion (Mga Babaye)"]],[["310","A Key Was Turned in Latter Days (Women)"],null,null],[["311","We Meet Again as Sisters (Women)"],null,null],[["312","We Ever Pray for Thee (Women)"],null,null],[["313","God Is Love (Women)"],null,null],[["314","How Gentle God’s Commands (Women)"],null,null],[["315","Jesus, the Very Thought of Thee (Women)"],null,null],[["316","The Lord Is My Shepherd (Women)"],null,null],[["317","Sweet Is the Work (Women)"],null,null],[["318","Love at Home (Women)"],null,null],[["319","Ye Elders of Israel (Men)"],["198","Mga Elder ng Israel (Kalalakihan)"],["198","Kamong Elder sa Israel (Mga Lalaki)"]],[["320","The Priesthood of Our Lord (Men)"],null,null],[["321","Ye Who Are Called to Labor (Men)"],["199","Kayong mga Tinawag na Maglingkod (Kalalakihan)"],["199","Kamong mga Gitawag sa Pag-alagad (Mga Lalaki)"]],[["322","Come, All Ye Sons of God (Men)"],["200","Mga Anak ng Diyos (Kalalakihan)"],["200","Dali, Tanang Anak sa Dios (Mga Lalaki)"]],[["323","Rise Up, O Men of God (Men’s Choir)"],null,null],[["324","Rise Up, O Men of God (Men)"],null,null],[["325","See the Mighty Priesthood Gathered (Men’s Choir)"],null,null],[["326","Come, Come, Ye Saints (Men’s Choir)"],null,null],[["327","Go, Ye Messengers of Heaven (Men’s Choir)"],null,null],[["328","An Angel from on High (Men’s Choir)"],null,null],[["329","Thy Servants Are Prepared (Men’s Choir)"],null,null],[["330","See, the Mighty Angel Flying (Men’s Choir)"],null,null],[["331","Oh Say, What Is Truth? (Men’s Choir)"],null,null],[["332","Come, O Thou King of Kings (Men’s Choir)"],null,null],[["333","High on the Mountain Top (Men’s Choir)"],null,null],[["334","I Need Thee Every Hour (Men’s Choir)"],null,null],[["335","Brightly Beams Our Father’s Mercy (Men’s Choir)"],null,null],[["336","School Thy Feelings (Men’s Choir)"],null,null],[["337","O Home Beloved (Men’s Choir)"],null,null],[["338","America the Beautiful"],null,null],[["339","My Country, ’Tis of Thee"],null,null],[["340","The Star-Spangled Banner"],null,null],[["341","God Save the King"],null,null],[["1001","Come, Thou Fount of Every Blessing"],["1001","O Bukal ng Pagpapala"],["1001","Tinubdan sa Matag Grasya"]],[["1002","When the Savior Comes Again"],["1002","Kapag ang Manunubos ay Bumalik"],["1002","Kon ang Manluluwas Mobalik na"]],[["1003","It Is Well with My Soul"],["1003","Magalak, Kaluluwa"],["1003","Kahupay Niining Dughan"]],[["1004","I Will Walk with Jesus"],["1004","Kasama Ko si Cristo sa Paglalakad"],["1004","Mouban kong Jesus"]],[["1005","His Eye Is on the Sparrow"],["1005","Kanyang Mahal ang Maya"],["1005","Siya Nagbantay sa Langgam"]],[["1006","Think a Sacred Song"],["1006","Awit na Banal"],["1006","Awit Sagrado"]],[["1007","As Bread Is Broken"],["1007","Tuwing ang Tinapay ay Tatanggapin"],["1007","Sa Pan, Kami Naghandom Nimo"]],[["1008","Bread of Life, Living Water"],["1008","Ang Tinapay at Tubig ng Buhay"],["1008","Si Jesus Ang Tinapay Ug Tubig Nga Buhi"]],[["1009","Gethsemane"],["1009","Getsemani"],["1009","Getsemani"]],[["1010","Amazing Grace"],["1010","O, Kaydakilang Biyaya"],["1010","Grasyang Makapahingangha"]],[["1011","Holding Hands Around the World"],["1011","Mga Batang Kapit-Bisig sa Mundo"],["1011","Mga Bata, Maghiusa ang Tanan"]],[["1012","Anytime, Anywhere"],["1012","Kailanman, Saanman"],["1012","Bisan og Kanus‑a"]],[["1013","God’s Gracious Love"],["1013","Ang Pagmamahal ng Diyos"],["1013","Gugma sa Dios"]],[["1014","My Shepherd Will Supply My Need"],["1014","Aking Pastol ang Tutustos"],["1014","Ang Magbalantay Mohatag"]],[["1015","Oh, the Deep, Deep Love of Jesus"],["1015","O, ang Pag-ibig ni Cristo"],["1015","O, ang Lawom nga Gugma ni Jesus"]],[["1016","Behold the Wounds in Jesus’ Hands"],["1016","Masdan ang mga Sugat ni Jesus"],["1016","Sud-onga ang Palad ni Jesus"]],[["1017","This Is the Christ"],["1017","Siya ang Cristo"],["1017","Si Kristo Ni"]],[["1018","Come, Lord Jesus"],["1018","Pumarito, O Panginoon"],["1018","Anhi na, Jesus"]],[["1019","To Love like Thee"],["1019","Magmahal na Katulad Ninyo"],["1019","Mohigugma Sama Mo"]],[["1020","Softly and Tenderly Jesus Is Calling"],["1020","O, ang Pagtawag ni Cristo’y Kaygiliw"],["1020","Malumo ug Hinay si Jesus Nagtawag"]],[["1021","I Know That My Savior Loves Me"],["1021","Alam Kong Mahal Ako ni Cristo"],["1021","Jesus, Naghigugma Nako"]],[["1022","Faith in Every Footstep"],["1022","Bawat Hakbang May Pananalig"],["1022","Pagtuo Matag Lakang"]],[["1023","Standing on the Promises"],["1023","May Tiwala sa Pangako ni Cristo"],["1023","Nagbarog sa mga Saad"]],[["1024","I Have Faith in the Lord Jesus Christ"],["1024","Kay Jesus Nananalig Ako"],["1024","Nagtuo Ko ni Jesukristo"]],[["1025","Take My Heart and Let It Be Consecrated"],["1025","Puso Ko’y Laan sa Inyo"],["1025","Kasingkasing Ihalad Ko"]],[["1026","Holy Places"],["1026","Lugar na Kaybanal"],["1026","Dapit nga Balaan"]],[["1027","Welcome Home"],["1027","Tahanan Niya’y Laging Bukas"],["1027","Sa Panimalay Dawaton"]],[["1028","This Little Light of Mine"],["1028","Munting Liwanag Ko"],["1028","Gamay Kong Hayag"]],[["1029","I Can’t Count Them All"],["1029","Hindi Ko Makayang Bilangin"],["1029","Di Nako Maihap ang Grasya"]],[["1030","Close as a Quiet Prayer"],["1030","Sa Aking Pagdarasal"],["1030","Hilom nga Pag-ampo"]],[["1031","Come, Hear the Word the Lord Has Spoken"],["1031","Halina at Dinggin si Cristo"],["1031","Pulong sa Dios ang Paminawa"]],[["1032","Look unto Christ"],["1032","Kay Cristo ay Bumaling Ka"],null],[["1033","Oh, How Great Is Our Joy"],["1033","Kaysayang Maglingkod kay Jesus"],null],[["1034","I’m a Pioneer Too"],["1034","Ako’y Pioneer Din"],null],[["1035","As I Keep the Sabbath Day"],["1035","O, sa Sabbath na Ito"],null],[["1036","Read the Book of Mormon and Pray"],["1036","Ang Aklat ni Mormon ay Babasahin"],null],[["1037","I’m Gonna Live So God Can Use Me"],["1037","Sa Kanya’y Maglilingkod"],null],[["1038","The Lord’s My Shepherd"],["1038","Ang Panginoo’y Aking Pastol"],null],[["1039","Because"],["1039","Sapagkat"],null],[["1040","His Voice as the Sound"],["1040","Ang Tinig Niya ay Himig"],null],[["1041","O Lord, Who Gave Thy Life for Me"],["1041","Sa Buhay Ninyong Alay, Jesus"],null],[["1042","Thou Gracious God, Whose Mercy Lends"],["1042","O Mapagpalang Diyos Ama"],null],[["1043","Help Us Remember"],["1043","Tulungan Ninyo Kaming Gumunita"],null],[["1044","How Did the Savior Minister?"],["1044","Paano Ba Tumulong si Jesus?"],null],[["1045","Jesus Is the Way"],["1045","Ang Sabi sa Atin ni Jesus"],null],[["1046","Can You Count the Stars in Heaven?"],["1046","Ang mga Bituin sa Langit, Mabibilang Mo Kaya?"],null],[["1047","He Cares for Me"],["1047","Inaaruga Niya Ako"],null],[["1048","Our Prayer to Thee"],["1048","Ang Aming Panalangin sa Inyo"],null],[["1049","Joseph Prayed in Faith"],["1049","Si Joseph ay Nagdasal"],null],[["1050","Stand by Me"],["1050","Samahan Ninyo Ako"],null],[["1051","This Day Is a Good Day, Lord"],["1051","Ang Araw ay Kayganda, Panginoon"],null],[["1052","Joyfully Bound"],["1052","Kayligaya na Nakabigkis"],null],[["1053","My Covenants"],["1053","Ang Aking mga Tipan"],null],[["1054","When I Am Baptized"],["1054","Kapag Ako’y Nabinyagan"],null],[["1055","The Power of the Holy Ghost"],["1055","Ang Kapangyarihan ng Banal na Espiritu"],null],[["1056","Elijah and the Still, Small Voice"],["1056","Si Elias at ang Marahan at Munting Tinig"],null],[["1057","Jesus Is My Shepherd"],["1057","Si Jesus ang Aking Butihing Pastol"],null],[["1058","My Song in the Night"],["1058","Awit Ko sa Gabi"],null],[["1059","This Is My Father’s World"],["1059","Mundo’y sa Aking Ama"],null],[["1060","Build an Ark"],["1060","Gumawa ng Arka"],null],[["1061","Love Will Bless Our Home"],["1061","May Pagmamahal sa Tahanan"],null],[["1062","Lord, Accept Our Humble Fast"],["1062","O, Ayuno Namin ay Tanggapin Nawa"],null],[["1063","Peace, Peace, Be Still"],null,null],[["1064","Great Is Thy Faithfulness"],null,null],[["1065","Isaiah Said"],null,null],[["1066","Fight the Good Fight"],null,null],[["1067","It’s Joyful to Live the Gospel"],null,null],[["1068","To God Be the Glory"],null,null],[["1069","Speak to Us, Lord"],null,null],[["1070","The Miracle"],null,null],[["1071","What God Calls Us To"],null,null],[["1072","When I Survey the Wondrous Cross"],null,null],[["1073","Be Thou My Vision"],null,null],[["1074","Our Savior Brings Us Joy"],null,null],[["1075","Jesus Is the Strength of Youth"],null,null],[["1076","How I Love the House of God"],null,null],[["1077","God’s Armor"],null,null],[["1078","Seek Peace"],null,null],[["1201","Hail the Day That Sees Him Rise"],["1201","Siya’y Nabuhay, Magbunyi"],["1201","Magmaya Ta Sa Adlaw Sa Iyang Pagkabanhaw"]],[["1202","He Is Born, the Divine Christ Child"],["1202","Isinilang ang Anak ng Diyos"],["1202","Natawo, Batang si Kristo"]],[["1203","What Child Is This?"],["1203","Sino Kaya Itong Sanggol?"],["1203","Kinsa Ning Bataang Natu’g"]],[["1204","Star Bright"],["1204","O Tala"],["1204","Bituong Hayag"]],[["1205","Let Easter Anthems Ring"],["1205","Awit ng Pagkabuhay na Muli"],["1205","Manganta sa Iyang Pagbangon"]],[["1206","Were You There?"],["1206","Naroon Ka Ba?"],["1206","Didto Ka?"]],[["1207","Still, Still, Still"],["1207","Payapang Masdan"],null],[["1208","Go Tell It on the Mountain"],["1208","Inyong Ipamalita"],null],[["1209","Little Baby in a Manger"],["1209","O, Sanggol sa may Sabsaban"],null],[["1210","Long Ago, Within a Garden"],["1210","Sa Hardin"],null],[["1211","O Come, O Come, Emmanuel"],null,null],[["1212","A Quiet Night"],null,null]]`,
  );
  const wa = (e) =>
      e
        .trim()
        .toLowerCase()
        .normalize(`NFD`)
        .replace(/[\u0300-\u036f’']/g, ``),
    Ta = (e) =>
      Array.from(
        new Map(
          e.filter((e) => e?.trim()).map((e) => [wa(e), e.trim()]),
        ).values(),
      ).sort((e, t) => e.localeCompare(t));
  // Normalize the immutable hymn catalogue once; never rebuild hundreds of
  // native views for a broad search. Each results page is bounded and all
  // matches remain reachable, with original cross-language ranking intact.
  const hymnSearchIndex = ma.map((entry) => ({
    entry,
    titles: entry.map((edition) => edition ? wa(edition[1]) : ""),
  }));
  const hymnPageSize = 20;
  function hymnMatches(query, language, localOnly) {
    if (!query) return [];
    const rank = (entry) => entry[language]?.[0] === query ? 0 :
      entry[0]?.[0] === query ? 1 : entry[language] ? 2 : 3;
    return hymnSearchIndex.filter(({entry,titles}) =>
      (!localOnly || entry[language]) && entry.some((edition,index) =>
        edition && (((index === language || index === 0) && edition[0].startsWith(query)) ||
          titles[index].includes(query))))
      .map(({entry})=>entry)
      .sort((a,b)=>rank(a)-rank(b) || Number((a[language]||a[0])[0])-Number((b[language]||b[0])[0]));
  }
  function ga({ i: e, l: t, save: n, t: r }) {
    const selectedLanguage=t;
    t=t===3?0:t;
    const [showBikol,setShowBikol]=Ca.useState(selectedLanguage===3||e.hymnEdition===3);
    const [bikolQuery,setBikolQuery]=Ca.useState("");
    const [bikolPage,setBikolPage]=Ca.useState(0);
    let [i, a] = Ca.useState(``),
      [s, c] = Ca.useState(!1),
      [page, setPage] = Ca.useState(0),
      deferredQuery=Ca.useDeferredValue(i),
      o = wa(deferredQuery).replace(/^#/, ``),
      waiting = i !== deferredQuery,
      l = Ca.useMemo(()=>hymnMatches(o,t,s),[o,t,s]),
      pages = Math.max(1,Math.ceil(l.length/hymnPageSize)),
      currentPage = Math.min(page,pages-1),
      visible = l.slice(currentPage*hymnPageSize,(currentPage+1)*hymnPageSize);
    let d = ma.find((t) =>
        t.some((t, n) => t && t[0] === e.num[n] && t[1] === e.text[n]),
      ),
      f = ee(e, selectedLanguage);
    function p(e) {
      return W.jsx(`span`, {
        className: `editions`,
        children: e.map((e, t) =>
          W.jsxs(
            `span`,
            {
              className: e ? `` : `absent`,
              children: [D[t], ` `, e ? `#` + e[0] : `—`],
            },
            t,
          ),
        ),
      });
    }
    const chosen=bikolEntry(e);
    const results=bikolSearch(bikolQuery);
    const bikolPages=Math.max(1,Math.ceil(results.length/15));
    const pageIndex=Math.min(bikolPage,bikolPages-1);
    const browseTabs=W.jsxs("div",{className:"tabs",children:[
      W.jsx("button",{className:!showBikol?"on":"",onClick:()=>setShowBikol(false),children:"English / Tagalog / Cebuano hymns"}),
      W.jsx("button",{className:showBikol?"on":"",onClick:()=>setShowBikol(true),children:"Browse Bikol hymns"})
    ]});
    const useBikol=chosen&&W.jsx("button",{className:e.hymnEdition===3?"on":"outline",onClick:()=>{e.hymnEdition=3;e.stale=e.script.map(Boolean);n()},children:"Use selected Bikol hymn"});
    if(showBikol)return W.jsxs("div",{className:"lookup",children:[
      browseTabs,
      W.jsx("strong",{children:bikolManifest.title+" · 45 official entries"}),
      W.jsx("a",{className:"link",href:bikolManifest.source,target:"_blank",rel:"noopener noreferrer",children:"Official Bikol hymnal source"}),
      W.jsxs("label",{children:["Search Bikol hymns by number or title",W.jsx("input",{type:"search",value:bikolQuery,onChange:(event)=>{setBikolQuery(event.target.value);setBikolPage(0)}})]}),
      W.jsx("small",{children:"Selected output edition: "+(f.edition||"Not set")}),
      chosen&&W.jsxs("div",{children:[W.jsx("strong",{children:"#"+chosen.number+" · "+chosen.title}),W.jsx("a",{className:"link",href:chosen.source,target:"_blank",rel:"noopener noreferrer",children:"Official selected hymn source"}),useBikol]}),
      W.jsx("button",{className:e.hymnEdition==null?"on":"outline",onClick:()=>{delete e.hymnEdition;e.stale=e.script.map(Boolean);n()},children:"Match program language"}),
      W.jsx("small",{children:"Hymn edition is independent of program language. Existing saved hymn details are not overwritten."}),
      W.jsx("small",{children:"Matches: "+results.length+" · Page "+(pageIndex+1)+"/"+bikolPages}),
      !results.length&&W.jsx("small",{children:"No verified Bikol edition match. Keep the original hymn or choose another."}),
      ...results.slice(pageIndex*15,(pageIndex+1)*15).map(entry=>W.jsxs("div",{children:[
        W.jsxs("button",{className:"hymnResult",onClick:async()=>{if(hasHymn(e)&&chosen?.id!==entry.id&&!(await confirm("Use this Bikol hymn? Existing other-edition details are kept.")))return;selectBikol(e,entry);n()},children:[W.jsx("strong",{children:"#"+entry.number+" "+entry.title}),W.jsx("small",{children:bikolManifest.categoryLabels[entry.category]+" · Bikol"})]}),
        W.jsx("a",{className:"link",href:entry.source,target:"_blank",rel:"noopener noreferrer",children:"Official source"})
      ]},entry.id)),
      W.jsxs("div",{className:"buttons",children:[W.jsx("button",{disabled:pageIndex===0,onClick:()=>setBikolPage(pageIndex-1),children:"Previous page"}),W.jsx("button",{disabled:pageIndex+1>=bikolPages,onClick:()=>setBikolPage(pageIndex+1),children:"Next page"})]})
    ]});
    return W.jsxs(`div`, {
      className: `lookup`,
      children: [
        browseTabs,
        useBikol,
        W.jsxs(`label`, {
          children: [
            r(
              `Search hymns by number or title|Hanapin ang himno sa numero o pamagat|Pangitaa ang himno pinaagi sa numero o titulo`,
            ),
            W.jsx(`input`, {
              type: `search`,
              value: i,
              onChange: (e) => {a(e.target.value);setPage(0);},
            }),
          ],
        }),
        d && p(d),
        W.jsx('small', {children:r('Hymn edition for all outputs|Edisyon ng himno sa lahat ng output|Edisyon sa himno sa tanang output')}),
        W.jsxs('div', {className:'tabs',children:[
          W.jsx('button',{className:e.hymnEdition == null ? 'on' : '',onClick:()=>{delete e.hymnEdition;e.stale=e.script.map(Boolean);n();},children:r('Match program language|Itugma sa wika ng programa|Ipares sa pinulongan sa programa')}),
          ...D.slice(0,3).map((language,edition)=>W.jsx('button',{className:e.hymnEdition===edition?'on':'',onClick:()=>{e.hymnEdition=edition;e.stale=e.script.map(Boolean);n();},children:r('Use|Gamitin ang|Gamita ang')+' '+language},'hymn-edition-'+edition))
        ]}),
        W.jsx('small',{children:r('Selected output edition|Napiling edisyon ng output|Napiling edisyon sa output')+': '+(f.edition||r('Not set|Hindi pa napili|Wala pa mapili'))}),

        f.fallback &&
          W.jsxs(`strong`, {
            children: [
              D[t],
              ` ·`,
              ` `,
              r(
                `No local entry. Showing|Walang lokal na entry. Ipinapakita ang|Walay lokal nga entry. Gipakita ang`,
              ),
              ` `,
              f.fallback,
              ` `,
              f.number && `#` + f.number,
              ` `,
              f.title,
            ],
          }),
        (o || d) &&
          W.jsx(`small`, {
            children: r(
              `— Not listed in this edition|— Wala sa listahan ng edisyong ito|— Wala sa lista niini nga edisyon`,
            ),
          }),
        o &&
          W.jsxs(`label`, {
            children: [
              W.jsx(`input`, {
                type: `checkbox`,
                checked: s,
                onChange: (e) => {c(e.target.checked);setPage(0);},
              }),
              ` `,
              D[t],
              ` `,
              r(`only|lamang|lamang`),
            ],
          }),
        waiting && W.jsx(`small`, { children:r(`Searching…|Naghahanap…|Nangita…`) }),
        o && !waiting &&
          W.jsxs(`div`, {
            className: `results`,
            children: [
              l.length>0 && W.jsx(`small`, {children: r(`Matches|Mga resulta|Mga resulta`) + ': ' + l.length + ' · ' + r(`Page|Pahina|Panid`) + ' ' + (currentPage+1) + '/' + pages}),
              !l.length &&
                r(
                  `No match. Enter manually below.|Walang resulta. I-type sa ibaba.|Walay resulta. Isulat sa ubos.`,
                ),
              visible.map((i) =>
                W.jsxs(
                  `button`,
                  {
                    className: `hymnResult`,
                    onClick: async () => {
                      (!hasHymn(e) ||
                        (await confirm(
                          r(
                            `Replace hymn details in all languages?|Palitan ang himno sa lahat ng wika?|Ilisan ang himno sa tanang pinulongan?`,
                          ),
                        ))) &&
                        ((e.num = i.map((e) => e?.[0] || ``)),
                        (e.text = i.map((e) => e?.[1] || ``)),
                        (e.hymnEdition = i[t] ? t : i.findIndex(Boolean)),
                        (e.stale = e.script.map(Boolean)),
                        a(``),
                        setPage(0),
                        n());
                    },
                    children: [
                      W.jsxs(`span`, {
                        children: [
                          W.jsxs(`b`, { children: [`#`, (i[t] || i[0])[0]] }),
                          ` `,
                          (i[t] || i[0])[1],
                          ` `,
                          !i[t] && `(English)`,
                        ],
                      }),
                      t !== 0 &&
                        i[t] &&
                        W.jsx(`span`, {
                          className: `originalTitle`,
                          children: i[0][1],
                        }),
                      p(i),
                    ],
                  },
                  i[0][0],
                ),
              ),
              pages>1 && W.jsxs(`div`,{className:`buttons`,children:[
                W.jsx(`button`,{className:`outline`,disabled:currentPage===0,onClick:()=>setPage(Math.max(0,currentPage-1)),children:r(`Previous page|Nakaraang pahina|Miaging panid`)}),
                W.jsx(`button`,{className:`outline`,disabled:currentPage>=pages-1,onClick:()=>setPage(Math.min(pages-1,currentPage+1)),children:r(`Next page|Susunod na pahina|Sunod nga panid`)}),
              ]}),
            ],
          }),
      ],
    });
  }
  function _a({ d: e, t, roles: n, labels: r, save: i, display: a, enter: o }) {
    let [s, c] = Ca.useState(``),
      [l, u] = Ca.useState(``),
      d = e.members || [],
      f = e.list
        .flatMap((e) => [
          ...e.roles.slice(0, 4).map((t, r) => ({ n: t, role: n[r], q: e })),
          ...e.items
            .filter((e) => !e.hidden && ![0, 6, 12, 14, 16].includes(e.k))
            .map((t) => ({ n: t.name, role: r[t.k], q: e })),
        ])
        .filter((e) => e.n?.trim())
        .sort((e, t) => t.q.day.localeCompare(e.q.day)),
      p = Ta([...d, ...f.map((e) => e.n)]),
      m = (e) => d.some((t) => wa(t) === wa(e));
    function h(t) {
      ((e.members = m(t) ? d.filter((e) => wa(e) !== wa(t)) : [...d, t.trim()]),
        i());
    }
    return W.jsxs(`section`, {
      className: `panel directory`,
      children: [
        W.jsx(`h2`, {
          children: t(
            `Member directory|Listahan ng mga miyembro|Lista sa mga miyembro`,
          ),
        }),
        W.jsx(`p`, {
          children: t(
            `Save names for autocomplete. Assignment history comes from your programs, including archived meetings.|I-save ang mga pangalan. Mula sa mga programa ang kasaysayan ng mga tungkulin.|Tipigi ang mga ngalan. Ang kasaysayan gikan sa imong mga programa.`,
          ),
        }),
        W.jsxs(`form`, {
          className: `bar`,
          onSubmit: (e) => {
            (e.preventDefault(),
              s.trim() && !m(s) && (h(s), u(s.trim()), c(``)));
          },
          children: [
            W.jsx(`input`, {
              type: `search`,
              value: s,
              placeholder: t(
                `Search or add a name|Maghanap o magdagdag ng pangalan|Pangitaa o idugang ang ngalan`,
              ),
              onChange: (e) => {
                (c(e.target.value), u(``));
              },
            }),
            W.jsxs(`button`, {
              className: `primary`,
              disabled: !s.trim() || m(s),
              children: [W.jsx(na, {}), t(`Save|I-save|Tipigi`)],
            }),
          ],
        }),
        W.jsxs(`div`, {
          className: `directoryGrid`,
          children: [
            W.jsx(`div`, {
              className: `results`,
              children: p
                .filter((e) => wa(e).includes(wa(s)))
                .map((e) =>
                  W.jsxs(
                    `div`,
                    {
                      className: `bar`,
                      children: [
                        W.jsx(`button`, {
                          "aria-pressed": wa(e) === wa(l),
                          onClick: () => u(e),
                          children: e,
                        }),
                        W.jsx(`button`, {
                          title: t(
                            m(e)
                              ? `Remove from saved names|Alisin sa listahan|Kuhaa sa lista`
                              : `Save name|I-save|Tipigi`,
                          ),
                          onClick: () => h(e),
                          children: m(e) ? W.jsx(Ei, {}) : W.jsx(ni, {}),
                        }),
                      ],
                    },
                    e,
                  ),
                ),
            }),
            W.jsxs(`div`, {
              children: [
                W.jsx(`h3`, {
                  children:
                    l ||
                    t(
                      `Assignment history|Mga naitalagang gawain|Mga buluhaton`,
                    ),
                }),
                W.jsx(`div`, {
                  className: `results`,
                  children: f
                    .filter((e) =>
                      l ? wa(e.n) === wa(l) : wa(e.n).includes(wa(s)),
                    )
                    .map(({ n, q: r, role: i }, s) =>
                      W.jsxs(
                        `button`,
                        {
                          onClick: () => o(r),
                          children: [
                            r.day,
                            ` · `,
                            a(r, e.ui),
                            W.jsx(`br`, {}),
                            n,
                            ` — `,
                            t(i),
                          ],
                        },
                        s,
                      ),
                    ),
                }),
              ],
            }),
          ],
        }),
      ],
    });
  }
  function va({
    d: e,
    t,
    display: n,
    types: r,
    add: i,
    make: a,
    enter: o,
    date: s,
  }) {
    let [c, l] = Ca.useState(s()),
      [u, d] = Ca.useState(0);
    function f(e) {
      let t = new Date(c + `T12:00`);
      return (t.setDate(t.getDate() + e), s(t));
    }
    let p = new Date(c + `T12:00`).getDay(),
      m = Array.from({ length: 7 }, (e, t) => f(t - p)),
      h = (t) =>
        new Date(t + `T12:00`).toLocaleDateString([`en`, `fil`, `ceb`][e.ui], {
          weekday: `short`,
          month: `short`,
          day: `numeric`,
        }),
      g = e.list
        .filter((e) => m.includes(e.day) && !e.archived)
        .sort((e, t) => (e.day + e.time).localeCompare(t.day + t.time));
    return W.jsxs(`section`, {
      className: `panel`,
      children: [
        W.jsxs(`div`, {
          className: `bar week-heading`,
          children: [
            W.jsx(`h2`, {
              children: t(`Week planner|Lingguhang plano|Plano sa semana`),
            }),
            W.jsxs(`div`, {
              className: `buttons week-nav`,
              children: [
                W.jsx(`button`, {
                  "aria-label": `Previous week`,
                  onClick: () => l(f(-7)),
                  children: W.jsx(B, {}),
                }),
                W.jsx(`input`, {
                  type: `date`,
                  value: c,
                  onChange: (e) => e.target.value && l(e.target.value),
                }),
                W.jsx(`button`, {
                  "aria-label": `Next week`,
                  onClick: () => l(f(7)),
                  children: W.jsx(yt, {}),
                }),
              ],
            }),
          ],
        }),
        W.jsx(`div`, {
          className: `week`,
          children: m.map((t) =>
            W.jsxs(
              `button`,
              {
                "aria-pressed": t === c,
                onClick: () => l(t),
                children: [
                  h(t),
                  W.jsx(`b`, {
                    children:
                      ((t) =>
                        e.list
                          .filter((e) => e.day === t && !e.archived)
                          .sort((e, t) => e.time.localeCompare(t.time)))(t)
                        .length || `·`,
                  }),
                ],
              },
              t,
            ),
          ),
        }),
        g.map((t) =>
          W.jsxs(
            `button`,
            {
              className: `event`,
              onClick: () => o(t),
              children: [h(t.day), ` · `, t.time, ` — `, n(t, e.ui)],
            },
            t.id,
          ),
        ),
        W.jsxs(`div`, {
          className: `bar`,
          children: [
            W.jsx(`select`, {
              value: u,
              onChange: (e) => d(+e.target.value),
              children: r.map((e, n) =>
                W.jsx(`option`, { value: n, children: t(e) }, n),
              ),
            }),
            W.jsxs(`button`, {
              className: `primary`,
              onClick: () => i({ ...a(u, e.ward), day: c }),
              children: [W.jsx(ni, {}), h(c)],
            }),
          ],
        }),
      ],
    });
  }
  function ya({ i: e, p: t, l: n, t: r, role: i, meeting: a, day: o }) {
    let [s, c] = Ca.useState(``),
      [l, u] = Ca.useState(!1),
      d = e.name.trim();
    if (!d || e.hidden) return null;
    let f = [o, t.time, t.place, t.ward].filter(Boolean).join(` · `),
      p = {
        3: [
          `offer the opening prayer`,
          `manguna sa pambungad na panalangin`,
          `mohatag sa pangbukas nga pag-ampo`,
        ],
        11: [
          `offer the closing prayer`,
          `manguna sa pangwakas na panalangin`,
          `mohatag sa panapos nga pag-ampo`,
        ],
        7: [`give a talk`, `magbigay ng mensahe`, `mohatag og mensahe`],
        8: [
          `present a musical number`,
          `magtanghal ng bilang pangmusika`,
          `mohatag og pasundayag sa musika`,
        ],
        13: [
          `lead the activity`,
          `mangasiwa sa aktibidad`,
          `mopahigayon sa kalihokan`,
        ],
      }[e.k]?.[n];
    if (!p) return null;
    let m = e.k === 7 && (e.text[n] || e.text.find(Boolean)),
      h = [
        [
          `Hello, ` +
            d +
            `! Would you be willing to ` +
            p +
            ` at our ` +
            a +
            `?`,
          `Kumusta po, ` +
            d +
            `! Maaari po ba kayong ` +
            p +
            ` sa ating ` +
            a +
            `?`,
          `Kumusta, ` +
            d +
            `! Mahimo ba nga kamo ang ` +
            p +
            ` sa atong ` +
            a +
            `?`,
        ][n],
        f,
        m && [`Topic: `, `Paksa: `, `Hilisgutan: `][n] + m,
        Number(e.minutes) > 0 && e.minutes + ` min`,
        [
          `Please let me know if you’re available. Thank you!`,
          `Pakisabi po kung puwede kayo. Salamat po!`,
          `Palihog pahibalo kon mahimo ninyo. Salamat!`,
        ][n],
      ].filter(Boolean).join(`

`);
    return W.jsxs(`div`, {
      className: `invite`,
      children: [
        W.jsxs(`button`, {
          className: `link`,
          onClick: () => {
            (c(s ? `` : h), u(!1));
          },
          children: [
            W.jsx(di, {}),
            r(`Draft invitation|Gumawa ng paanyaya|Paghimo og imbitasyon`),
          ],
        }),
        s &&
          W.jsxs(W.Fragment, {
            children: [
              W.jsx(`textarea`, {
                "aria-label": i,
                value: s,
                onChange: (e) => {
                  (c(e.target.value), u(!1));
                },
              }),
              W.jsxs(`div`, {
                className: `buttons`,
                children: [
                  W.jsxs(`button`, {
                    onClick: async () => {
                      try {
                        (await navigator.clipboard.writeText(s), u(!0));
                      } catch {
                        prompt(r(`Copy|Kopyahin|Kopyaha`), s);
                      }
                    },
                    children: [
                      W.jsx(rn, {}),
                      r(l ? `Copied|Nakopya|Nakopya` : `Copy|Kopyahin|Kopyaha`),
                    ],
                  }),
                  navigator.share &&
                    W.jsx(`button`, {
                      onClick: () =>
                        navigator.share({ text: s }).catch(() => {}),
                      children: r(`Share|Ibahagi|Ipaambit`),
                    }),
                ],
              }),
            ],
          }),
      ],
    });
  }
  function ba({ minutes: e, t }) {
    let [n, r] = Ca.useState(Date.now),
      [i, a] = Ca.useState(Date.now);
    Ca.useEffect(() => {
      let e = setInterval(() => r(Date.now()), 1e3);
      return () => clearInterval(e);
    }, []);
    let o = i + e * 6e4,
      s = o - n,
      c = (e) =>
        new Date(e).toLocaleTimeString([], {
          hour: `2-digit`,
          minute: `2-digit`,
        }),
      l = (e) => new Date(Math.abs(e)).toISOString().slice(11, 19);
    return W.jsxs(`div`, {
      className: `timer`,
      children: [
        W.jsx(`b`, { children: c(n) }),
        ` · `,
        l(n - i),
        W.jsx(`br`, {}),
        t(s >= 0 ? `Remaining|Natitira|Nahibilin` : `Over time|Sobra|Sobra`),
        ` `,
        l(s),
        ` · `,
        t(`End|Tapos|Human`),
        ` `,
        c(o),
        ` `,
        W.jsx(`button`, {
          onClick: () => {
            let e = Date.now();
            (a(e), r(e));
          },
          children: t(`Reset|Ulitin|Usba`),
        }),
      ],
    });
  }
  function xa({ text: e, names: t }) {
    let n = [e];
    for (let e of t.filter(Boolean).sort((e, t) => t.length - e.length))
      if (e.trim())
        for (let t = n.length - 1; t >= 0; t--) {
          if (typeof n[t] != `string`) continue;
          let r = n[t].split(e);
          r.length > 1 &&
            n.splice(
              t,
              1,
              ...r.flatMap((n, r) =>
                r ? [W.jsx(`b`, { children: e }, e + t + `-` + r), n] : [n],
              ),
            );
        }
    return W.jsx(W.Fragment, { children: n });
  }
  const gl = [
    [
      `Brothers and sisters, welcome to our worship service.|Mga kapatid, malugod namin kayong tinatanggap sa ating pagsamba.|Mga igsoon, malipayon kamong giabiabi sa atong pagsimba.`,
      `As we prepare for the sacrament, let us turn our thoughts to the Savior and His sacrifice.|Sa paghahanda sa sakramento, alalahanin natin ang Tagapagligtas at ang Kanyang sakripisyo.|Sa pagpangandam alang sa sakramento, atong hinumdoman ang Manluluwas ug ang Iyang sakripisyo.`,
      `We will now hear our gospel messages.|Pakinggan natin ang mga mensahe tungkol sa ebanghelyo.|Paminawon nato ang mga mensahe bahin sa ebanghelyo.`,
      `Thank you for worshipping with us this Sabbath.|Salamat po sa pagsamba ninyo kasama namin ngayong Sabbath.|Salamat sa inyong pagpakig-uban kanamo sa pagsimba niining Igpapahulay.`,
      `As we leave today, may we remember the Savior in the way we speak to one another and serve our neighbors.|Nawa’y maalala natin ang Tagapagligtas sa ating pananalita at paglilingkod sa kapwa sa linggong ito.|Hinaot nga hinumdoman nato ang Manluluwas sa atong pagpakigsulti ug pag-alagad sa uban karong semanaha.`,
    ],
    [
      `Brothers and sisters, we are grateful to gather on this fast Sunday.|Mga kapatid, salamat sa inyong pagdalo ngayong Linggo ng pag-aayuno.|Mga igsoon, salamat sa inyong pagtambong niining Dominggo sa pagpuasa.`,
      `After the sacrament, there will be time to share brief testimonies of Jesus Christ.|Pagkatapos ng sakramento, magkakaroon tayo ng oras na magbahagi ng maiikling patotoo tungkol kay Jesucristo.|Human sa sakramento, adunay panahon sa pagpaambit og mubo nga mga pagpamatuod bahin kang Jesukristo.`,
      `We now have time for testimonies.|Oras na para sa mga patotoo.|Panahon na sa pagpaambit sa mga pagpamatuod.`,
      `Thank you for the testimonies shared today.|Salamat po sa mga patotoong ibinahagi ngayon.|Salamat sa mga pagpamatuod nga gipaambit karon.`,
      `Thank you to those who shared their testimonies and to everyone who listened. May our faith in Jesus Christ grow as we follow Him this week.|Salamat sa mga nagpatotoo at sa lahat ng nakinig. Nawa’y lumakas ang pananampalataya natin kay Jesucristo sa pagsunod sa Kanya ngayong linggo.|Salamat sa mga mipamatuod ug sa tanan nga naminaw. Hinaot molig-on ang atong pagtuo kang Jesukristo samtang mosunod kita Kaniya karong semanaha.`,
    ],
    [
      `Welcome, friends and families! It is good to be together.|Maligayang pagdating sa mga kaibigan at pamilya! Masaya kaming makasama kayo.|Maayong pag-abot, mga higala ug pamilya! Nalipay kami nga kauban kamo.`,
      `If you see someone you haven’t met, please introduce yourself and invite them to join you.|Kung may hindi pa kayo kakilala, magpakilala at anyayahan silang sumali sa inyo.|Kon may wala pa ninyo mailhi, pagpaila ug dapita sila sa pag-apil kaninyo.`,
      `Let’s get everyone involved. Here’s how we’ll begin.|Sama-sama tayong makilahok. Ganito ang ating gagawin.|Moapil kitang tanan. Mao kini ang atong buhaton.`,
      `Thank you to everyone who helped prepare and everyone who joined in.|Salamat sa lahat ng naghanda at nakilahok.|Salamat sa tanan nga nangandam ug miapil.`,
      `Before we leave, let’s thank those who organized this activity and lend a hand putting things away.|Bago umuwi, pasalamatan natin ang mga naghanda at magtulungan tayong magligpit.|Sa dili pa kita mopauli, pasalamatan nato ang mga nangandam ug magtinabangay kita sa pagpanghipos.`,
    ],
    [
      `Welcome, brothers and sisters. Thank you for setting aside this time for our devotional.|Mga kapatid, salamat sa paglalaan ninyo ng oras para sa ating debosyonal.|Mga igsoon, salamat sa paggahin og panahon alang sa atong debosyonal.`,
      `As we listen, consider a question you have brought with you today.|Habang nakikinig, isipin ang isang tanong na nais ninyong masagot ngayon.|Samtang naminaw, hunahunaa ang usa ka pangutana nga gusto ninyong matubag karon.`,
      `Let us listen for a prompting we can act on.|Pakinggan natin ang mga pahiwatig na maaari nating sundin.|Maminaw kita sa mga pag-aghat nga atong masunod.`,
      `Thank you for joining us in this time of reflection.|Salamat po sa pakikiisa sa ating pagninilay.|Salamat sa inyong pagpakig-uban sa atong pagpamalandong.`,
      `Before you leave, take a moment to write down one thought you want to remember and how you will act on it.|Bago umuwi, isulat ang isang aral na nais ninyong tandaan at kung paano ninyo ito isasabuhay.|Sa dili pa mopauli, isulat ang usa ka pagtulon-an nga gusto ninyong hinumdoman ug kon unsaon ninyo kini paggamit.`,
    ],
    [
      `Welcome, everyone. We are glad you could join us.|Maligayang pagdating sa inyong lahat. Masaya kaming makasama kayo.|Maayong pag-abot sa tanan. Nalipay kami nga nakaapil kamo.`,
      `Thank you for making time to be here and for what each of you brings to our gathering.|Salamat sa oras at sa ambag ng bawat isa sa ating pagtitipon.|Salamat sa inyong panahon ug sa tampo sa matag usa sa atong panagtigom.`,
      `Let’s move to the next part of our program.|Dumako tayo sa susunod na bahagi ng programa.|Mopadayon kita sa sunod nga bahin sa programa.`,
      `Thank you for taking part in our program.|Salamat sa inyong pakikilahok sa programa.|Salamat sa inyong pag-apil sa programa.`,
      `We appreciate everyone who prepared for this gathering and each of you who made time to attend. Have a safe journey home.|Salamat sa lahat ng naghanda at dumalo. Mag-ingat po kayo sa pag-uwi.|Salamat sa tanan nga nangandam ug mitambong. Pag-amping sa inyong pagpauli.`,
    ],
    [
      `We warmly welcome the family and friends gathered for this baptism.|Malugod nating tinatanggap ang mga kapamilya at kaibigang narito para sa binyag.|Malipayon natong giabiabi ang pamilya ug mga higala nga mitambong alang niining bunyag.`,
      `We are here to support those choosing to follow Jesus Christ through baptism.|Narito tayo upang suportahan ang mga nagpasiyang sumunod kay Jesucristo sa pamamagitan ng binyag.|Ania kita aron mosuporta sa mga mipili sa pagsunod kang Jesukristo pinaagi sa bunyag.`,
      `We will now proceed with the baptism.|Dumako na tayo sa binyag.|Mopadayon na kita sa bunyag.`,
      `Thank you for being here on this special day.|Salamat po sa pakikiisa sa espesyal na araw na ito.|Salamat sa inyong pagpakig-uban niining espesyal nga adlaw.`,
      `May the love shown here continue through our friendship and support in the days ahead.|Ipadama pa rin natin ang pagmamahal na ito sa patuloy na pakikipagkaibigan at pagsuporta sa mga susunod na araw.|Hinaot magpadayon ang atong pagpakita sa gugma pinaagi sa panaghigalaay ug pagsuporta sa umaabot nga mga adlaw.`,
    ],
    [
      `Welcome, youth and leaders! We’re glad each of you is here.|Maligayang pagdating, mga kabataan at lider! Masaya kaming narito kayong lahat.|Maayong pag-abot, mga kabatan-onan ug mga lider! Nalipay kami nga ania kamong tanan.`,
      `Let’s make sure everyone has a chance to try something new and be part of the group.|Bigyan natin ang bawat isa ng pagkakataong sumubok ng bago at makilahok sa grupo.|Hatagan nato ang tanan og higayon sa pagsulay og bag-ong butang ug pag-apil sa grupo.`,
      `Let’s get started. Look around and make sure no one is left out.|Magsimula na tayo. Tingnan kung may kailangan pang isali.|Magsugod na kita. Siguroha nga walay mabiyaan.`,
      `Thanks for joining in and cheering each other on!|Salamat sa pagsali at paghikayat sa isa’t isa!|Salamat sa pag-apil ug pagdasig sa usag usa!`,
      `Think of one person who helped you today. Before you go, tell them what it meant to you.|Isipin kung sino ang tumulong sa inyo ngayon. Bago umuwi, sabihin sa kanya kung gaano ninyo ito pinahahalagahan.|Hunahunaa kon kinsa ang mitabang ninyo karon. Sa dili pa mopauli, sultihi siya kon unsa kini kaimportante kaninyo.`,
    ],
    [
      `Sisters, welcome to Relief Society. It is a joy to be together.|Mga kapatid, maligayang pagdating sa Relief Society. Natutuwa kaming makasama kayo.|Mga sister, maayong pag-abot sa Relief Society. Nalipay kami nga nagkauban kita.`,
      `As we learn from one another, think of a sister who might welcome a visit or a listening ear.|Habang natututo tayo sa isa’t isa, isipin kung sinong kapatid ang maaaring matuwang madalaw o mapakinggan.|Samtang nagkat-on kita gikan sa usag usa, hunahunaa ang usa ka sister nga malipay kon duawon o paminawon.`,
      `Sisters, let’s learn together. Please feel free to share your experience.|Mga kapatid, sama-sama tayong matuto. Maaari ninyong ibahagi ang inyong karanasan.|Mga sister, magkat-on kita. Mahimo ninyong ipaambit ang inyong kasinatian.`,
      `Thank you, sisters, for the time and care you give one another.|Mga kapatid, salamat sa oras at malasakit ninyo sa isa’t isa.|Mga sister, salamat sa inyong panahon ug pag-amuma sa usag usa.`,
      `Thank you, sisters. This week, let’s reach out to someone who came to mind today, even with a simple message asking how she is.|Salamat, mga kapatid. Sa linggong ito, kumustahin natin ang isang kapatid na naalala natin ngayon, kahit sa simpleng mensahe lang.|Salamat, mga sister. Karong semanaha, atong kumustahon ang usa ka sister nga atong nahinumdoman karon, bisan sa usa lang ka mensahe.`,
    ],
    [
      `Welcome, brethren. Thank you for gathering as an elders quorum.|Mga kapatid, salamat sa pagtitipon natin bilang elders quorum.|Mga igsoon, salamat sa atong pagtigom isip korum sa mga elder.`,
      `Let’s consider how we can work together to meet the needs of the families we serve.|Pag-isipan natin kung paano tayo magtutulungan para matugunan ang pangangailangan ng mga pamilyang pinaglilingkuran natin.|Hunahunaa kon unsaon nato pagtinabangay aron matubag ang mga panginahanglan sa mga pamilya nga atong gialagaran.`,
      `Brethren, let’s turn our attention to the work we can do together.|Mga kapatid, pagtuunan natin ng pansin ang magagawa nating magkakasama.|Mga igsoon, atong tutokan ang buluhaton nga mahimo nato nga magkahiusa.`,
      `Thank you, brethren, for your willingness to serve.|Salamat, mga kapatid, sa inyong kahandaang maglingkod.|Salamat, mga igsoon, sa inyong kaandam sa pag-alagad.`,
      `Let’s each choose one way to help a family this week and make time to follow through.|Pumili tayo ng isang paraan para makatulong sa isang pamilya ngayong linggo at maglaan ng oras para magawa ito.|Mopili kita og usa ka paagi sa pagtabang sa usa ka pamilya karong semanaha ug mogahin og panahon sa pagbuhat niini.`,
    ],
    [
      `Hello, children! Welcome to Primary. We’re so happy to see you!|Kumusta, mga bata! Maligayang pagdating sa Primary. Masaya kaming makita kayo!|Kumusta, mga bata! Maayong pag-abot sa Primary. Nalipay kami nga nakita kamo!`,
      `Can you think of something kind Jesus did? Today we’ll think about how we can be kind too.|May naaalala ba kayong kabutihang ginawa ni Jesus? Isipin natin kung paano rin tayo magiging mabait.|Makahinumdom ba mo og maayo nga gibuhat ni Jesus? Hunahunaon nato kon unsaon usab nato pagpakita og kaayo.`,
      `Are you ready? Let’s listen and then we’ll try it together!|Handa na ba kayo? Makinig muna tayo, tapos sabay-sabay nating subukan!|Andam na ba mo? Maminaw una kita, dayon dungan natong sulayan!`,
      `Thank you, children! Remember that Jesus loves you.|Salamat, mga bata! Tandaan ninyo, mahal kayo ni Jesus.|Salamat, mga bata! Hinumdomi nga gihigugma kamo ni Jesus.`,
      `When you get home, tell someone what you learned. What is one kind thing you can do for them today?|Pag-uwi ninyo, ikuwento ang natutuhan ninyo. Ano kayang mabuting bagay ang magagawa ninyo para sa kanila ngayon?|Inig-uli ninyo, isulti ang inyong nakat-onan. Unsa kaha ang maayo nga inyong mabuhat alang nila karon?`,
    ],
    [
      `Welcome to our fireside. We’re grateful for this time to listen and learn together.|Maligayang pagdating sa ating fireside. Salamat sa pagkakataong makinig at matuto nang magkakasama.|Maayong pag-abot sa atong fireside. Mapasalamaton kita sa panahon sa pagpaminaw ug pagkat-on nga magkauban.`,
      `Consider how the message you hear might help with a decision you are facing.|Isipin kung paano makatutulong ang mensaheng maririnig ninyo sa isang desisyong kailangan ninyong gawin.|Hunahunaa kon sa unsang paagi makatabang ang mensahe sa usa ka desisyon nga inyong himoon.`,
      `We’re pleased to introduce our guest speaker.|Ikinalulugod naming ipakilala ang ating panauhing tagapagsalita.|Nalipay kami nga ipaila ang atong bisitang mamumulong.`,
      `Thank you for joining our fireside and listening so thoughtfully.|Salamat sa pagdalo sa ating fireside at sa inyong pakikinig.|Salamat sa pagtambong sa atong fireside ug sa inyong pagpaminaw.`,
      `Thank you for being with us. Consider sharing a thought from this fireside with someone who could use encouragement.|Salamat sa inyong pagdalo. Maaari ninyong ibahagi ang isang natutuhan sa fireside sa taong nangangailangan ng lakas ng loob.|Salamat sa pagtambong. Ipaambit ang usa ka pagtulon-an gikan sa fireside sa usa ka tawo nga nanginahanglan og pagdasig.`,
    ],
  ];
  function vl(e, t, n, r, i, a = !1) {
    if(n===3)return bikolScript(e,t,i);
    let o = (...e) => e[n],
      [s, c, l, u, d] = (function (e, t) {
        return (gl[e] || gl[4]).map((e) => e.split(`|`)[t]);
      })(e.k, n),
      f = e.style === `brief`,
      p = [];
    for (let e of t) {
      let t = p.at(-1);
      !a &&
      t &&
      ((t.k === 2 && e.k === 3) || (t.k === 10 && e.k === 11)) &&
      !t.pair &&
      !t.script.some(Boolean) &&
      !e.script.some(Boolean) &&
      e.name.trim() &&
      [...t.num, ...t.text].some(Boolean)
        ? ((t.pair = e),
          (t.notes = [t.notes, e.notes].filter(Boolean).join(`
`)))
        : p.push({ ...e });
    }
    let m = p.map((t, m) => {
      let h = t.k,
        g =
          t.name.trim() ||
          (a && [3, 7, 11].includes(h)
            ? o(`[Name]`, `[Pangalan]`, `[Ngalan]`)
            : ``),
        _ = [2, 5, 10].includes(h) ? ee(t, n) : null,
        v = _ ? _.title : (t.text[n] || t.text.find(Boolean) || ``).trim(),
        y = (
          _?.number ||
          (a && _ && !v ? o(`[number]`, `[bilang]`, `[numero]`) : ``)
        ).replace(/^#\s*/, ``),
        b = [g, v].filter(Boolean).join(` — `),
        x = i[h] + (t.pair ? ` + ` + i[t.pair.k] : ``),
        S = ``,
        C = t.script[n],
        w = (...e) =>
          e.filter(Boolean).join(`

`),
        T = (e, t, n) =>
          (n
            ? o(`After the hymn, `, `Pagkatapos ng himno, `, `Human sa himno, `)
            : ``) +
          o(
            e + ` will offer the ` + (t ? `closing` : `opening`) + ` prayer.`,
            (n ? `si ` : `Si `) +
              e +
              ` ang mangunguna sa ating ` +
              (t ? `pangwakas` : `pambungad`) +
              ` na panalangin.`,
            (n ? `si ` : `Si `) +
              e +
              ` ang mohatag sa ` +
              (t ? `panapos` : `pangbukas`) +
              ` nga pag-ampo.`,
          );
      if (!C.trim())
        switch (h) {
          case 0: {
            let [t, n, i, a, l] = e.roles,
              u = e.time ? Number(e.time.slice(0, 2)) : null,
              d =
                u === null
                  ? o(`Welcome`, `Magandang araw po`, `Maayong adlaw`)
                  : u < 12
                    ? o(`Good morning`, `Magandang umaga po`, `Maayong buntag`)
                    : u < 18
                      ? o(
                          `Good afternoon`,
                          `Magandang hapon po`,
                          `Maayong hapon`,
                        )
                      : o(`Good evening`, `Magandang gabi po`, `Maayong gabii`),
              p =
                e.title ||
                (e.k === 0
                  ? o(
                      `sacrament meeting`,
                      `sacrament meeting`,
                      `panagtigom alang sa sakramento`,
                    )
                  : e.k === 1
                    ? o(
                        `fast and testimony meeting`,
                        `pulong sa pag-aayuno at pagpapatotoo`,
                        `panagtigom sa pagpuasa ug pagpamatuod`,
                      )
                    : r),
              m = e.ward ? o(` of the `, ` ng `, ` sa `) + e.ward : ``;
            C = w(
              e.k === 0
                ? d +
                    o(
                      `, brothers and sisters. Welcome to the `,
                      `, mga kapatid. Malugod namin kayong tinatanggap sa `,
                      `, mga igsoon. Malipayon kamong giabiabi sa `,
                    ) +
                    p +
                    m +
                    `.`
                : [e.k === 9 || u === null ? `` : d + `!`, s]
                    .filter(Boolean)
                    .join(` `),
              e.k !== 0 &&
                e.title &&
                o(
                  `Today’s program is “`,
                  `Ang programa natin ngayon ay “`,
                  `Ang atong programa karon mao ang “`,
                ) +
                  e.title +
                  `”.`,
              e.k !== 0 &&
                e.ward &&
                o(`On behalf of `, `Sa ngalan ng `, `Sa ngalan sa `) +
                  e.ward +
                  o(
                    `, thank you for being here.`,
                    `, salamat sa inyong pagdalo.`,
                    `, salamat sa inyong pagtambong.`,
                  ),
              !f && c,
              [
                t &&
                  t !== n &&
                  o(
                    `Presiding today is ` + t + `.`,
                    `Si ` + t + ` ang namumuno sa ating pulong.`,
                    `Si ` + t + ` ang nagdumala sa atong panagtigom.`,
                  ),
                t &&
                  t === n &&
                  o(
                    `I am ` + n + `, and I will preside and conduct today.`,
                    `Ako po si ` +
                      n +
                      `. Ako ang mamumuno at mangangasiwa sa pulong.`,
                    `Ako si ` +
                      n +
                      `. Ako ang modumala ug mopahigayon sa atong panagtigom.`,
                  ),
                n &&
                  t !== n &&
                  o(
                    `I am ` + n + `, and I will be conducting.`,
                    `Ako po si ` + n + ` at ako ang mangangasiwa sa pulong.`,
                    `Ako si ` +
                      n +
                      ` ug ako ang mopahigayon sa atong panagtigom.`,
                  ),
              ]
                .filter(Boolean)
                .join(` `),
              l &&
                l !== t &&
                o(
                  `We are pleased to have ` + l + ` with us.`,
                  `Ikinagagalak nating makasama si ` + l + `.`,
                  `Nalipay kita nga kauban nato si ` + l + `.`,
                ),
              [
                i &&
                  o(
                    i + ` will lead us in singing.`,
                    `Si ` + i + ` ang magkukumpas sa ating pag-awit.`,
                    `Si ` + i + ` ang mokumpas sa atong pag-awit.`,
                  ),
                a &&
                  o(
                    `Our accompanist is ` + a + `.`,
                    `Si ` + a + ` ang ating tagasaliw.`,
                    `Si ` + a + ` ang motukar alang kanato.`,
                  ),
              ]
                .filter(Boolean)
                .join(` `),
              g &&
                !e.roles.some(
                  (e) => e.trim().toLowerCase() === g.toLowerCase(),
                ) &&
                o(
                  `We extend a special welcome to ` + g + `.`,
                  `Malugod din nating batiin ang ating mga panauhin — ` +
                    g +
                    `.`,
                  `Atong abi-abihon usab ang atong mga bisita — ` + g + `.`,
                ),
              v,
            );
            break;
          }
          case 1:
            C = w(
              g
                ? o(
                    g + ` will now share our announcements.`,
                    `Ibabahagi ni ` + g + ` ang ating mga anunsyo.`,
                    `Si ` + g + ` ang mopahibalo sa atong mga pahibalo.`,
                  )
                : p[m - 1]?.k !== 1 &&
                    o(
                      `Please note the following announcement.`,
                      `Narito ang isang mahalagang paalala.`,
                      `Palihog timan-i kini nga pahibalo.`,
                    ),
              v,
            );
            break;
          case 2:
          case 5:
          case 10: {
            if (!y && !v) {
              S = o(
                `Confirm the hymn before announcing it.`,
                `Tiyakin muna ang himno.`,
                `Siguroha una ang himno.`,
              );
              break;
            }
            _.editionIndex===3&&(S="Bikol edition · Official hymn #"+_.number);
            _.fallback &&
              (S =
                o(
                  `Confirm the hymn edition. Using `,
                  `Tiyakin ang edisyon. Gagamitin ang `,
                  `Susiha ang edisyon. Gigamit ang `,
                ) +
                _.fallback +
                `.`);
            let e = [
              y && o(`hymn number `, `himno bilang `, `himno numero `) + y,
              v && `“` + v + `”`,
            ]
              .filter(Boolean)
              .join(`, `);
            C = w(
              (h === 2
                ? o(
                    `We will begin by singing `,
                    `Bilang pambungad, awitin natin ang `,
                    `Isip pagsugod, atong kantahon ang `,
                  )
                : h === 5
                  ? o(
                      `As we prepare to partake of the sacrament, let us sing `,
                      `Bilang paghahanda sa pagtanggap ng sakramento, awitin natin ang `,
                      `Sa pagpangandam sa pag-ambit sa sakramento, atong kantahon ang `,
                    )
                  : o(
                      `We will close by singing `,
                      `Bilang pagtatapos, awitin natin ang `,
                      `Isip panapos, atong kantahon ang `,
                    )) +
                e +
                `.`,
              t.pair && T(t.pair.name, h === 10, !0),
              t.pair && (t.pair.text[n] || t.pair.text.find(Boolean)),
            );
            break;
          }
          case 3:
          case 11:
          case 7: {
            if (!g) {
              ((S = o(
                `Confirm the assignment before announcing it.`,
                `Tiyakin muna kung sino ang naatasan.`,
                `Siguroha una kon kinsa ang gisangonan.`,
              )),
                (C = v));
              break;
            }
            if (h !== 7) {
              let e = h === 3,
                t = e
                  ? o(
                      `To begin, we invite ` +
                        g +
                        ` to offer the opening prayer.`,
                      `Bilang panimula, inaanyayahan natin si ` +
                        g +
                        ` na manguna sa ating pambungad na panalangin.`,
                      `Isip pagsugod, atong gidapit si ` +
                        g +
                        ` sa paghatag sa pangbukas nga pag-ampo.`,
                    )
                  : o(
                      `To close our meeting, we invite ` +
                        g +
                        ` to offer the closing prayer.`,
                      `Bilang pagtatapos, inaanyayahan natin si ` +
                        g +
                        ` na manguna sa ating pangwakas na panalangin.`,
                      `Isip panapos, atong gidapit si ` +
                        g +
                        ` sa paghatag sa panapos nga pag-ampo.`,
                    );
              C = w(f ? T(g, !e, !1) : t, v);
              break;
            }
            let e = !p.slice(0, m).some((e) => e.k === 7),
              t = !p.slice(m + 1).some((e) => e.k === 7);
            C =
              (e && t
                ? o(
                    `We will now hear from `,
                    `Pakinggan natin si `,
                    `Atong paminawon si `,
                  )
                : e
                  ? o(
                      `Our first speaker is `,
                      `Ang una nating tagapagsalita ay si `,
                      `Ang atong unang mamumulong mao si `,
                    )
                  : t
                    ? o(
                        `Our concluding speaker is `,
                        `Ang huli nating tagapagsalita ay si `,
                        `Ang atong kataposang mamumulong mao si `,
                      )
                    : o(
                        `Our next speaker is `,
                        `Ang susunod na magsasalita ay si `,
                        `Ang sunod nga mamumulong mao si `,
                      )) +
              g +
              (v
                ? o(
                    `, who will speak on “`,
                    ` na magsasalita tungkol sa “`,
                    ` nga mamulong bahin sa “`,
                  ) +
                  v +
                  `”`
                : ``) +
              `.`;
            break;
          }
          case 4:
            C = w(
              o(
                `We have ward business to present.`,
                `May mga usapin tayong ilalahad sa ward.`,
                `Aduna kitay mga buluhaton sa ward nga ipresentar.`,
              ),
              g &&
                o(
                  `We will turn the time over to ` + g + `.`,
                  `Ibibigay natin ang oras kay ` + g + `.`,
                  `Atong ihatag ang panahon kang ` + g + `.`,
                ),
              v,
            );
            break;
          case 6:
            ((S = o(
              `Pause while the sacrament is administered. Resume when it is complete.`,
              `Maghintay hanggang matapos ang pangangasiwa ng sakramento.`,
              `Hulata nga mahuman ang pagpangalagad sa sakramento.`,
            )),
              (C = b));
            break;
          case 8:
            C =
              o(
                `We will now enjoy a musical selection`,
                `Makikinig tayo ngayon sa isang bilang pangmusika`,
                `Maminaw kita karon sa usa ka pasundayag sa musika`,
              ) +
              (v ? `, “` + v + `”` : ``) +
              (g ? o(` by `, ` mula kay `, ` gikan kang `) + g : ``) +
              `.`;
            break;
          case 9:
            C = g
              ? w(
                  o(
                    `We invite ` + g + ` to give the closing remarks.`,
                    `Inaanyayahan natin si ` +
                      g +
                      ` na magbigay ng pangwakas na mensahe.`,
                    `Atong gidapit si ` +
                      g +
                      ` sa paghatag sa panapos nga mensahe.`,
                  ),
                  v,
                )
              : v || (f ? u : d);
            break;
          case 12:
            ((S = o(
              `Bear your own brief testimony first.`,
              `Ibahagi muna ang inyong maikling patotoo.`,
              `Ipaambit una ang imong mubo nga pagpamatuod.`,
            )),
              (C = w(
                o(
                  `We invite you to share a brief testimony of Jesus Christ and His gospel.`,
                  `Inaanyayahan namin kayong magbahagi ng maikling patotoo tungkol kay Jesucristo at sa Kanyang ebanghelyo.`,
                  `Gidapit kamo sa pagpaambit og mubo nga pagpamatuod bahin kang Jesukristo ug sa Iyang ebanghelyo.`,
                ),
                b,
              )));
            break;
          case 13:
            C = w(
              g
                ? o(
                    g + ` will now lead our activity.`,
                    `Si ` + g + ` ang mangangasiwa sa ating aktibidad.`,
                    `Si ` + g + ` ang mopahigayon sa atong kalihokan.`,
                  )
                : (p[m - 1]?.k === 13 || ![2, 6, 7, 8, 9].includes(e.k)) &&
                    o(
                      `Let’s begin our next activity.`,
                      `Simulan na natin ang susunod na gawain.`,
                      `Atong sugdan ang sunod nga kalihokan.`,
                    ),
              v,
            );
            break;
          case 14:
          case 16:
            ((S = o(
              `Follow the presiding leader’s direction.`,
              `Sundin ang tagubilin ng namumunong lider.`,
              `Sunda ang giya sa nagdumalang lider.`,
            )),
              (C = w(
                h === 14
                  ? o(
                      g
                        ? `We will now proceed with the baptism of ` + g + `.`
                        : `We will now proceed with the baptism.`,
                      g
                        ? `Dumako na tayo sa binyag ni ` + g + `.`
                        : `Dumako na tayo sa binyag.`,
                      g
                        ? `Mopadayon kita sa bunyag ni ` + g + `.`
                        : `Mopadayon kita sa bunyag.`,
                    )
                  : o(
                      `We will now proceed with the ordinance` +
                        (g ? ` for ` + g : ``) +
                        `.`,
                      `Dumako tayo sa ordenansa` +
                        (g ? ` para kay ` + g : ``) +
                        `.`,
                      `Mopadayon kita sa ordinansa` +
                        (g ? ` alang kang ` + g : ``) +
                        `.`,
                    ),
                v,
              )));
            break;
          case 15:
            C = w(
              g
                ? o(
                    `For the next part of our program, we turn the time over to ` +
                      g +
                      `.`,
                    `Para sa susunod na bahagi ng programa, ibibigay natin ang oras kay ` +
                      g +
                      `.`,
                    `Alang sa sunod nga bahin sa programa, atong ihatag ang panahon kang ` +
                      g +
                      `.`,
                  )
                : o(
                    `Let us move to the next part of our program.`,
                    `Dumako tayo sa susunod na bahagi ng programa.`,
                    `Mopadayon kita sa sunod nga bahin sa programa.`,
                  ),
              v,
            );
            break;
          default:
            C = b;
        }
      let E = p[m - 1];
      if (
        !f &&
        !t.script[n].trim() &&
        E?.k === 7 &&
        E.name.trim() &&
        [7, 8, 9, 10].includes(h) &&
        (h !== 7 ||
          !e.combineTalks ||
          E.script.some(Boolean) ||
          t.script.some(Boolean) ||
          !g)
      ) {
        let e = E.name.trim();
        C = w(
          o(
            `Thank you, ` + e + `, for that message.`,
            `Maraming salamat po, ` + e + `, sa inyong mensahe.`,
            `Daghang salamat, ` + e + `, sa inyong mensahe.`,
          ),
          C,
        );
      }
      !t.script[n] &&
        h === 7 &&
        g &&
        p[m - 1]?.k === 8 &&
        (C = w(
          o(
            `Thank you for that musical selection.`,
            `Salamat sa magandang bilang pangmusika.`,
            `Salamat sa nindot nga pasundayag sa musika.`,
          ),
          C,
        ));
      let D = {
        0: 7,
        1: 12,
        2: 13,
        3: 7,
        4: 13,
        6: 13,
        7: 13,
        8: 13,
        9: 13,
        10: 7,
      }[e.k];
      return (
        t.script[n].trim() ||
          h !== D ||
          p.slice(0, m).some((e) => e.k === h) ||
          (f && h !== 13 && h !== 14) ||
          (h === 7 && !g) ||
          (C = w(l, C)),
        { ...t, label: x, cue: S, text: C }
      );
    });
    if (a || !e.combineTalks) return m;
    let h = [];
    for (let e of m) {
      let t = h.at(-1),
        n = (e) => e?.k === 7 && e.name.trim() && !e.script.some(Boolean);
      n(t) && n(e)
        ? ((t.text += ` ` + e.text),
          (t.label = o(`Speakers`, `Mga tagapagsalita`, `Mga mamumulong`)),
          (t.more = [...(t.more || []), e.name]),
          (t.notes = [t.notes, e.notes].filter(Boolean).join(`
`)))
        : h.push(e);
    }
    return h;
  }
  return (function () {
    var r = [`English`, `Tagalog`, `Cebuano`, `Bikol (Bicolano)`],
      i = [`en`, `tl`, `ceb`, `bik`],
      a = (e, t) => t===3?bikolText(e?.split(`|`)[0]||""):e?.split(`|`)[t] ?? e?.split(`|`)[0] ?? ``,
      o = [
        `Sacrament Meeting|Sacrament Meeting|Sacrament Meeting`,
        `Fast & Testimony|Pag-aayuno at Patotoo|Pagpuasa ug Pagpamatuod`,
        `Ward Activity|Aktibidad ng Ward|Kalihokan sa Ward`,
        `Devotional|Debosyonal|Debosyonal`,
        `Custom Program|Sariling Programa|Kaugalingong Programa`,
        `Baptismal Service|Binyag|Bunyag`,
        `Youth Activity|Aktibidad ng Kabataan|Kalihokan sa Kabatan-onan`,
        `Relief Society`,
        `Elders Quorum`,
        `Primary`,
        `Fireside`,
      ],
      s = [St, ot, aa, Ci, pn, ca, bi, tr, aa, Sn, yn],
      c = [
        `Welcome|Pagbati|Pag-abiabi`,
        `Announcements|Mga anunsyo|Mga pahibalo`,
        `Opening hymn|Pambungad na himno|Pangbukas nga himno`,
        `Opening prayer|Pambungad na panalangin|Pangbukas nga pag-ampo`,
        `Ward business|Mga usapin ng ward|Mga buluhaton sa ward`,
        `Sacrament hymn|Himno ng sakramento|Himno sa sakramento`,
        `Administration of the sacrament|Pangangasiwa ng sakramento|Pagpangalagad sa sakramento`,
        `Speaker|Tagapagsalita|Mamumulong`,
        `Musical number|Bilang pangmusika|Pasundayag sa musika`,
        `Closing remarks|Pangwakas na mensahe|Panapos nga mensahe`,
        `Closing hymn|Pangwakas na himno|Panapos nga himno`,
        `Closing prayer|Pangwakas na panalangin|Panapos nga pag-ampo`,
        `Testimonies|Mga patotoo|Mga pagpamatuod`,
        `Activity|Aktibidad|Kalihokan`,
        `Baptism|Binyag|Bunyag`,
        `Custom item|Sariling bahagi|Kaugalingong bahin`,
        `Ordinance|Ordenansa|Ordinansa`,
      ],
      l = [
        `Presiding|Namumuno|Nagpresidir`,
        `Conducting|Nangangasiwa|Nagpasiugda`,
        `Music leader|Tagakumpas|Tigkumpas`,
        `Accompanist|Tagasaliw|Tigtukar`,
        `Visiting leaders|Bisita na mga lider|Bisitang mga lider`,
      ],
      m = () => crypto.randomUUID(),
      g = (e = new Date()) =>
        new Date(+e - e.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
    function y() {
      let e = new Date();
      return (e.setDate(e.getDate() + ((7 - e.getDay()) % 7)), g(e));
    }
    var b = (e) => ({
      k: e,
      id: m(),
      name: ``,
      text: [``, ``, ``],
      script: [``, ``, ``],
      num: [``, ``, ``],
      notes: ``,
      minutes: ``,
      public: ![0, 1, 4, 9, 15, 16].includes(e),
      hidden: !1,
      stale: [!1, !1, !1],
    });
    function x(e, t = ``) {
      return {
        id: m(),
        k: e,
        ward: t,
        stake: ``,
        place: ``,
        title: ``,
        day: e < 2 ? y() : g(),
        time: `09:00`,
        roles: l.map(() => ``),
        items: (e === 0
          ? [0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 9, 10, 11]
          : e === 1
            ? [0, 1, 2, 3, 4, 5, 6, 12, 9, 10, 11]
            : e === 4
              ? [0, 9]
              : e === 5
                ? [0, 2, 3, 7, 14, 9, 10, 11]
                : [0, 3, e === 3 || e === 10 ? 7 : 13, 9, 11]
        ).map(b),
        archived: !1,
        combineTalks: !0,
      };
    }
    var C = (e) => [2, 5, 10].includes(e),
      w = (e) => [3, 7, 11].includes(e);
    function T(e) {
      return (
        !e.hidden &&
        ((w(e.k) && !e.name.trim()) ||
          (C(e.k) && !hasHymn(e)) ||
          ([13, 15].includes(e.k) && !e.text.some(Boolean)))
      );
    }
    var D = (e, t) => e.title || a(o[e.k], t);
    function O(e, t) {
      if (C(e.k)) {
        let { number: n, title: r, fallback: i, edition, editionIndex, explicit } = ee(e, t);
        return [i || (editionIndex===3 || (explicit && editionIndex !== t) ? edition : ''), n && `#` + n, r].filter(Boolean).join(` · `);
      }
      return [e.name, e.text[t] || e.text.find(Boolean)]
        .filter(Boolean)
        .join(` · `);
    }
    function PlannerAdvisory({ children }) {
      let d = e.useRef(null),
        [show, setShow] = e.useState(() => {
          try {
            return (
              sessionStorage.getItem(`ward-planner-advisory-v1`) !== `accepted`
            );
          } catch {
            return true;
          }
        });
      e.useEffect(() => {
        if (show && d.current && !d.current.open) d.current.showModal();
      }, [show]);
      function dismiss() {
        try {
          sessionStorage.setItem(`ward-planner-advisory-v1`, `accepted`);
        } catch {}
        d.current?.close();
        setShow(!1);
      }
      return n.jsxs(n.Fragment, {
        children: [
          children,
          show &&
            n.jsxs(`dialog`, {
              ref: d,
              className: `planner-advisory`,
              "aria-labelledby": `planner-advisory-title`,
              onCancel: (e) => {
                e.preventDefault();
                dismiss();
              },
              children: [
                n.jsx(`img`, {
                  src: `/icon.svg`,
                  width: 44,
                  height: 44,
                  alt: ``,
                }),
                n.jsx(`h2`, {
                  id: `planner-advisory-title`,
                  children: `Independent and unofficial app`,
                }),
                n.jsx(`p`, {
                  children: `Ward Program Planner is an independent, unofficial planning tool. It is not affiliated with, endorsed by, or an official app of The Church of Jesus Christ of Latter-day Saints.`,
                }),
                n.jsx(`button`, {
                  className: `primary`,
                  autoFocus: !0,
                  onClick: dismiss,
                  children: `Got it`,
                }),
              ],
            }),
        ],
      });
    }
    function ne({ data: t }) {
      let [u, p] = e.useState(``),
        [h, _] = e.useState(!1),
        [, w] = e.useState(0),
        [E, ee] = e.useState(`home`),
        [te, ne] = e.useState(``),
        [re, ie] = e.useState(0),
        [ae, oe] = e.useState(``),
        [se, ce] = e.useState(0),
        [le, ue] = e.useState(0),
        [de, fe] = e.useState(28),
        [pe, me] = e.useState(!1),
        [A, he] = e.useState(t.ui),
        [j, M] = e.useState(`A4`),
        [ge, N] = e.useState(!1),
        [_e, ve] = e.useState(!1);
      function P() {
        (w((e) => e + 1),
          S.table(`state`)
            .put(structuredClone(t))
            .catch(() => ve(!0)));
      }
      (e.useEffect(() => {
        document.documentElement.lang = i[t.ui];
      }, [t.ui]),
        e.useEffect(() => {
          if (E !== `live`) return;
          let e,
            t = !1;
          return (
            navigator.wakeLock
              ?.request(`screen`)
              .then((n) => {
                ((e = n), t && n.release());
              })
              .catch(() => {}),
            () => {
              ((t = !0),
                e?.release(),
                document.fullscreenElement && document.exitFullscreen());
            }
          );
        }, [E]));
      runtime.back(() => {
        if (nn) V(void 0);
        else if (h) _(!1);
        else if (ae) oe("");
        else if (E === "home") return false;
        else nt(E === "live" || E === "preview" ? "edit" : "home");
        return true;
      });
      let F = (e) => a(e, t.ui),
        I = t.list.find((e) => e.id === te),
        L = E === `live`,
        ye = E === `preview`,
        R = se === 2,
        be = Number.isInteger(I?.programLanguage)&&r[I.programLanguage]?I.programLanguage:R ? t.print : t.read,
        Se = (e) => a(e, be),
        Ce = [
          `Dashboard|Dashboard|Dashboard`,
          `Programs|Mga Programa|Mga Programa`,
          `Templates|Mga Template|Mga Template`,
          `Settings|Mga Setting|Mga Setting`,
        ],
        Te = [`home`, `list`, `templates`, `settings`],
        Ee = [
          `Edit|Baguhin|Usba`,
          `Duplicate|Kopyahin|Kopyaha`,
          `Archive|Itago|Itago`,
          `Delete|Burahin|Papasa`,
        ],
        tt = [`Script|Iskrip|Iskrip`, `Agenda`, `Handout|Polyeto|Handout`];
      function nt(e) {
        (_(!1), ee(e), oe(``), runtime.navigate(e));
      }
      function it(e, n = `edit`) {
        (ne(e.id), he(Number.isInteger(e.programLanguage)&&r[e.programLanguage]?e.programLanguage:t.ui), ce(0), ue(0), nt(n));
      }
      function at(e) {
        (ie(0), t.list.unshift(e), P(), it(e));
      }
      function ot(e) {
        at({
          ...structuredClone(e),
          id: m(),
          day: e.k < 2 ? y() : g(),
          archived: !1,
          attendance: null,
        });
      }
      function st(e, t, r, i = `text`, a = () => {}) {
        let o = {
          value: e[t] ?? (t === `duration` ? `60` : ``),
          onChange: (n) => {
            ((e[t] = n.target.value), a(), P());
          },
        };
        return n.jsxs(`label`, {
          children: [
            F(r),
            i === `area`
              ? n.jsx(`textarea`, { ...o })
              : n.jsx(`input`, {
                  list: t === `name` || e === I?.roles ? `members` : void 0,
                  type: i,
                  min: i === `number` ? 0 : void 0,
                  ...o,
                }),
          ],
        });
      }
      function attendanceValue(p) {
        return Number.isSafeInteger(p.attendance) &&
          p.attendance >= 0 &&
          p.attendance <= 999999
          ? p.attendance
          : null;
      }
      function attendanceOutput(p, lang) {
        const value = attendanceValue(p);
        return value === null
          ? ""
          : a("Attendance|Dumalo|Mitambong", lang) + ": " + value;
      }
      function attendanceField(p) {
        return n.jsxs(`label`, {
          className: `attendance-field`,
          children: [
            F(
              `Attendance (actual headcount)|Dumalo (aktuwal na bilang)|Mitambong (aktuwal nga ihap)`,
            ),
            n.jsx(`input`, {
              type: `text`,
              inputMode: `numeric`,
              pattern: `[0-9]*`,
              maxLength: 6,
              placeholder: F(`Not recorded|Hindi pa naitala|Wala pa matala`),
              value: attendanceValue(p) ?? ``,
              onChange: (e) => {
                let v = e.target.value;
                if (!/^[0-9]{0,6}$/.test(v)) {
                  e.target.setCustomValidity(
                    F(
                      `Enter a whole non-negative number.|Maglagay ng buong numerong hindi negatibo.|Isulat ang dili negatibong tibuok numero.`,
                    ),
                  );
                  e.target.reportValidity();
                  return;
                }
                e.target.setCustomValidity(``);
                p.attendance = v === `` ? null : Number(v);
                P();
              },
            }),
            n.jsx(`small`, {
              className: `fieldHelp`,
              children: F(
                `Leave blank until counted. Zero is a recorded count. Saved privately on this device.|Iwang blangko hangga't hindi nabibilang. Ang zero ay naitalang bilang. Lokal at pribado ang imbakan.|Biyai nga blangko hangtod maihap. Ang zero usa ka natala nga ihap. Pribado sa device.`,
              ),
            }),
          ],
        });
      }
      function ct(e, i) {
        return n.jsxs(`label`, {
          className: `select`,
          children: [
            F(i),
            n.jsx(`select`, {
              value: I&&["edit","preview","live"].includes(E)&&e!=="ui"&&Number.isInteger(I.programLanguage)?I.programLanguage:t[e],
              onChange: (n) => {
                const value=+n.target.value;
                if(I&&["edit","preview","live"].includes(E)&&e!=="ui"&&(Number.isInteger(I.programLanguage)||value===3))I.programLanguage=value;
                else t[e]=value;P();
              },
              children: (e==="ui"?r.slice(0,3):r).map((e, t) =>
                n.jsx(`option`, { value: t, children: e }, e),
              ),
            }),
          ],
        });
      }
      let ut = `Language|Wika|Pinulongan`,
        dt = `New program|Bagong programa|Bag-ong programa`,
        pt = `Conduct|Pangasiwaan|Pagdumala`,
        z = `Back|Bumalik|Balik`;
      function mt(e = !1) {
        return n.jsx(`div`, {
          className: `cards`,
          children: o.slice(0, e ? o.length : 5).map((e, r) => {
            let i = s[r];
            return n.jsxs(
              `button`,
              {
                onClick: () => at(x(r, t.ward)),
                children: [
                  n.jsx(`i`, {
                    className: `tone` + (r % 5),
                    children: n.jsx(i, { size: 25 }),
                  }),
                  n.jsx(`span`, { children: F(e) }),
                  n.jsx(yt, { size: 16 }),
                ],
              },
              r,
            );
          }),
        });
      }
      let ht = t.list
        .filter((e) =>
          re === 2
            ? e.archived
            : !e.archived &&
              (re === 0 ? e.day >= g() || !e.day : e.day < g() && e.day),
        )
        .sort((e, t) => e.day.localeCompare(t.day) * (re === 1 ? -1 : 1));
      function gt(e, t) {
        return e.day
          ? new Date(e.day + `T12:00`).toLocaleDateString(i[t], {
              weekday: `long`,
              month: `long`,
              day: `numeric`,
              year: `numeric`,
            })
          : `—`;
      }
      let B = Te.indexOf(E),
        _t = E === `edit`,
        vt =
          I?.items.filter(
            (e) =>
              !e.hidden &&
              (!R || e.public) &&
              (![1, 4, 8, 15, 16].includes(e.k) ||
                O(e, be) ||
                (!R && (e.script.some(Boolean) || e.notes))),
          ) || [],
        bt = I && !se ? vl(I, vt, be, D(I, be), c.map(Se)) : [],
        xt = _t
          ? new Map(
              vl(
                I,
                I.items.filter(
                  (e) =>
                    !e.hidden &&
                    (![1, 4, 8, 15, 16].includes(e.k) ||
                      O(e, A) ||
                      e.script[A]),
                ),
                A,
                D(I, A),
                c.map((e) => a(e, A)),
                !0,
              ).map((e) => [e.id, e]),
            )
          : new Map();
      function St(e) {
        return st(
          e,
          `name`,
          d[e.k],
          `text`,
          () => (e.stale = e.script.map(Boolean)),
        );
      }
      function Ct(e) {
        return st(
          e.text,
          A,
          C(e.k)
            ? `Hymn title|Pamagat ng himno|Titulo sa himno`
            : f[e.k] ||
                `Additional remarks|Dagdag na mensahe|Dugang nga mensahe`,
          `area`,
          () =>
            (e.stale = e.text.map((t, n) => !!e.script[n] || (n !== A && !!t))),
        );
      }
      let wt = (e) =>
          e.stale[be] || (C(e.k) && Number.isInteger(e.hymnEdition) && e.hymnEdition>=0 && e.hymnEdition<D.length ? !!resolveHymnEdition(e,be).fallback : [e.text, e.num].some((e) => !e[be] && e.some(Boolean))),
        Et = `Review translation|Suriin ang salin|Susiha ang hubad`,
        en = n.jsxs(`div`, {
          className: `bar controls`,
          children: [
            n.jsx(`div`, {
              className: `tabs`,
              children: tt
                .slice(0, L ? 2 : 3)
                .map((e, t) =>
                  n.jsx(
                    `button`,
                    {
                      className: se === t ? `on` : ``,
                      onClick: () => ce(t),
                      children: F(e),
                    },
                    t,
                  ),
                ),
            }),
            ct(R ? `print` : `read`, ``),
          ],
        }),
        [nn, V] = e.useState(),
        an = F(`Share|Ibahagi|Ipaambit`);
      function on() {
        return n.jsxs(`article`, {
          lang: i[be],
          program: I,
          className: ge ? `half` : ``,
          children: [
            n.jsx(v, { program: I }),
            n.jsxs(`center`, {
              children: [
                n.jsxs(`small`, { children: [I.ward, ` `, I.stake] }),
                n.jsx(`h2`, { children: D(I, be) }),
                gt(I, be),
                ` · `,
                I.time,
                ` `,
                I.place,
                be===3&&n.jsx("small",{children:"Bikol wording draft · native-speaker review needed"}),
                attendanceOutput(I, be) &&
                  n.jsx(`div`, {
                    className: `attendance-output`,
                    children: attendanceOutput(I, be),
                  }),
              ],
            }),
            se !== 0 &&
              l.map(
                (e, t) =>
                  I.roles[t] &&
                  n.jsxs(`p`, { children: [Se(e), ` — `, I.roles[t]] }, e),
              ),
            se
              ? vt.map((e) =>
                  n.jsxs(
                    `section`,
                    {
                      children: [
                        n.jsx(`b`, { children: Se(c[e.k]) }),
                        n.jsx(`div`, { children: O(e, be) }),
                        !R && n.jsx(`em`, { children: e.notes }),
                      ],
                    },
                    e.id,
                  ),
                )
              : bt.map((e) =>
                  n.jsxs(
                    `section`,
                    {
                      children: [
                        n.jsx(`b`, { children: e.label }),
                        e.cue &&
                          n.jsx(`em`, { className: `cue`, children: e.cue }),
                        n.jsx(`div`, { children: e.text }),
                        n.jsx(`em`, { children: e.notes }),
                      ],
                    },
                    e.id,
                  ),
                ),
          ],
        });
      }
      return n.jsxs(`div`, {
        onClick: () => ae && oe(``),
        children: [
          _e &&
            n.jsx(`strong`, {
              role: `alert`,
              children: F(
                `Storage failed. Export a backup.|Hindi nai-save. Mag-backup.|Wala matipig. Pag-backup.`,
              ),
            }),
          nn &&
            n.jsx(dl, {
              t: F,
              langs: r,
              initial: Number.isInteger(nn.programLanguage)?nn.programLanguage:t.print,
              makeDoc: function (e, t) {
                let n = nn,
                  r = (e) => a(e, t),
                  i = D(n, t),
                  o = [
                    n.ward,
                    n.stake,
                    gt(n, t),
                    n.time,
                    n.place,
                    attendanceOutput(n, t),
                    t===3?"Bikol wording draft · native-speaker review needed":"",
                  ]
                    .filter(Boolean)
                    .join(` · `),
                  s = n.items.filter(
                    (n) =>
                      !n.hidden &&
                      (e || n.public) &&
                      (![1, 4, 8, 15, 16].includes(n.k) ||
                        O(n, t) ||
                        (e && n.script[t])),
                  );
                return {
                  paperStyle: runtime.styleOf(n),
                  title: i,
                  meta: o,
                  script: e,
                  l: t,
                  rows: e
                    ? vl(n, s, t, i, c.map(r)).map((e) => [
                        e.label,
                        [e.cue, e.text].filter(Boolean).join(`
`),
                      ])
                    : [
                        ...l.flatMap((e, t) =>
                          n.roles[t] ? [[r(e), n.roles[t]]] : [],
                        ),
                        ...s.map((e) => [r(c[e.k]), O(e, t)]),
                      ],
                };
              },
              close: () => V(void 0),
            }),
          n.jsx(`datalist`, {
            id: `members`,
            children: t.members?.map((e) => n.jsx(`option`, { value: e }, e)),
          }),
          !L &&
            n.jsx(`header`, {
              children: n.jsxs(`div`, {
                className: `wrap bar`,
                children: [
                  n.jsxs(`button`, {
                    className: `brand`,
                    onClick: () => nt(`home`),
                    children: [
                      n.jsx(`img`, { width: `44`, src: `/icon.svg` }),
                      `Ward Planner`,
                    ],
                  }),
                  n.jsx(`nav`, {
                    children: [ir, gn, sr].map((e, t) =>
                      n.jsxs(
                        `button`,
                        {
                          className: B === t ? `on` : ``,
                          onClick: () => nt(Te[t]),
                          children: [n.jsx(e, {}), F(Ce[t])],
                        },
                        t,
                      ),
                    ),
                  }),
                  n.jsxs(`div`, {
                    className: `tools`,
                    children: [
                      n.jsx(k, {
                        value: t.ui,
                        label: F(ut),
                        onSelect: (e) => {
                          ((t.ui = e), P());
                        },
                      }),
                      n.jsx(`button`, {
                        "aria-label": F(Ce[3]),
                        onClick: () => nt(`settings`),
                        children: n.jsx(mi, { size: 21 }),
                      }),
                    ],
                  }),
                ],
              }),
            }),
          n.jsxs(`main`, {
            className: `wrap`,
            children: [
              E === `home`
                ? n.jsxs(`div`, {
                    className: `hero`,
                    children: [
                      n.jsxs(`small`, {
                        children: [n.jsx(lt, {}), gt({ day: g() }, t.ui)],
                      }),
                      n.jsx(`h1`, {
                        children: F(
                          `Ward Program Planner|Tagaplano ng Programa|Tigplano sa Programa`,
                        ),
                      }),
                      n.jsx(`div`, {
                        children: F(
                          `Prepare and conduct your meetings and activities.|Ihanda at pangasiwaan ang mga pulong at aktibidad.|Andama ug dumalaha ang mga miting ug kalihokan.`,
                        ),
                      }),
                      n.jsxs(`button`, {
                        className: `primary`,
                        onClick: () => nt(`templates`),
                        children: [n.jsx(ni, {}), F(dt)],
                      }),
                    ],
                  })
                : B >= 0 &&
                  n.jsxs(`div`, {
                    className: `bar`,
                    children: [
                      n.jsx(`h1`, { children: F(Ce[B]) }),
                      B === 1 &&
                        n.jsxs(`button`, {
                          className: `primary`,
                          onClick: () => nt(`templates`),
                          children: [n.jsx(ni, {}), F(dt)],
                        }),
                    ],
                  }),
              B === 0 &&
                n.jsxs(n.Fragment, {
                  children: [
                    n.jsxs(`div`, {
                      className: `bar heading`,
                      children: [
                        n.jsx(`h2`, {
                          children: F(
                            `Quick start|Mabilis na simula|Daling pagsugod`,
                          ),
                        }),
                        n.jsxs(`button`, {
                          className: `link`,
                          onClick: () => nt(`templates`),
                          children: [
                            F(
                              `View all templates|Lahat ng template|Tanang template`,
                            ),
                            n.jsx(yt, {}),
                          ],
                        }),
                      ],
                    }),
                    mt(),
                  ],
                }),
              B === 2 &&
                n.jsxs(n.Fragment, {
                  children: [
                    mt(!0),
                    t.templates.map((e, r) =>
                      n.jsxs(
                        `div`,
                        {
                          className: `panel bar`,
                          children: [
                            n.jsx(`button`, {
                              onClick: () => ot(e),
                              children: e.title,
                            }),
                            n.jsx(`button`, {
                              onClick: async () => {
                                (await confirm(F(Ee[3]) + `?`)) &&
                                  (t.templates.splice(r, 1), P());
                              },
                              children: n.jsx(Ei, {}),
                            }),
                          ],
                        },
                        r,
                      ),
                    ),
                  ],
                }),
              (B === 0 || B === 1) &&
                n.jsxs(n.Fragment, {
                  children: [
                    n.jsxs(`div`, {
                      className: `bar heading program-list-toolbar`,
                      children: [
                        n.jsx(`h2`, {
                          children: F(
                            `My programs|Mga programa ko|Akong mga programa`,
                          ),
                        }),
                        n.jsxs(`div`, {
                          className: `buttons`,
                          children: [
                            n.jsxs(`button`, {
                              className: `outline`,
                              "aria-pressed": u === `week`,
                              onClick: () => p(u === `week` ? `` : `week`),
                              children: [
                                n.jsx(lt, {}),
                                F(`Calendar|Kalendaryo|Kalendaryo`),
                              ],
                            }),
                            n.jsxs(`button`, {
                              className: `outline`,
                              "aria-pressed": u === `members`,
                              onClick: () =>
                                p(u === `members` ? `` : `members`),
                              children: [
                                n.jsx(aa, {}),
                                F(`Members|Mga miyembro|Mga miyembro`),
                              ],
                            }),
                          ],
                        }),
                      ],
                    }),
                    u === `week` &&
                      n.jsx(va, {
                        d: t,
                        t: F,
                        display: D,
                        types: o,
                        add: at,
                        make: x,
                        enter: it,
                        date: g,
                      }),
                    u === `members` &&
                      n.jsx(_a, {
                        d: t,
                        t: F,
                        roles: l,
                        labels: c,
                        save: P,
                        display: D,
                        enter: it,
                      }),
                    n.jsx(`div`, {
                      className: `bar listTabs`,
                      children: n.jsx(`div`, {
                        className: `tabs`,
                        children: [
                          `Upcoming|Paparating|Umaabot`,
                          `Past|Nakalipas|Milabay`,
                          `Archived|Nakatago|Gitago`,
                        ].map((e, t) =>
                          n.jsx(
                            `button`,
                            {
                              className: re === t ? `on` : ``,
                              onClick: () => ie(t),
                              children: F(e),
                            },
                            t,
                          ),
                        ),
                      }),
                    }),
                    ht.length > 0 &&
                      n.jsxs(`div`, {
                        className: `panel attendance-overview`,
                        children: [
                          n.jsx(`strong`, {
                            children: F(
                              `Attendance summary|Buod ng dumalo|Sumada sa mitambong`,
                            ),
                          }),
                          n.jsxs(`div`, {
                            children: [
                              n.jsx(`span`, {
                                children:
                                  F(
                                    `Total attendances|Kabuuang pagdalo|Kinatibuk-ang pagtambong`,
                                  ) +
                                  `: ` +
                                  ht.reduce(
                                    (sum, p) => sum + (attendanceValue(p) ?? 0),
                                    0,
                                  ),
                              }),
                              n.jsx(`span`, {
                                children:
                                  ht.filter((p) => attendanceValue(p) !== null)
                                    .length +
                                  `/` +
                                  ht.length +
                                  ` ` +
                                  F(
                                    `programs recorded|programang naitala|programang natala`,
                                  ),
                              }),
                            ],
                          }),
                        ],
                      }),
                    ht.length === 0 &&
                      n.jsx(`div`, {
                        className: `panel`,
                        children: F(
                          `No programs here yet.|Wala pang programa rito.|Wala pay programa dinhi.`,
                        ),
                      }),
                    ht.map((e) => {
                      let r = new Date(e.day + `T12:00`),
                        a = e.items.filter(T).length;
                      return n.jsxs(
                        `div`,
                        {
                          className: `entry`,
                          children: [
                            n.jsxs(`div`, {
                              className: `day`,
                              children: [
                                n.jsx(`small`, {
                                  children:
                                    e.day &&
                                    r.toLocaleString(i[t.ui], {
                                      month: `short`,
                                    }),
                                }),
                                e.day ? r.getDate() : `—`,
                              ],
                            }),
                            n.jsxs(`div`, {
                              className: `desc`,
                              children: [
                                n.jsxs(`button`, {
                                  onClick: () => it(e),
                                  children: [
                                    D(e, t.ui),
                                    n.jsx(`small`, {
                                      className: a ? `draft` : `ready`,
                                      children: F(
                                        a
                                          ? `Draft|Burador|Draft`
                                          : `Ready|Handa|Andam`,
                                      ),
                                    }),
                                  ],
                                }),
                                n.jsxs(`div`, {
                                  children: [
                                    n.jsx(lt, {}),
                                    e.day &&
                                      r.toLocaleString(i[t.ui], {
                                        weekday: `long`,
                                      }),
                                    n.jsx(Tt, {}),
                                    e.time,
                                    ` `,
                                    e.ward && ` · ` + e.ward,
                                  ],
                                }),
                                n.jsx(`small`, {
                                  className: `attendance-status`,
                                  children:
                                    attendanceValue(e) === null
                                      ? F(
                                          `Attendance: not recorded|Dumalo: hindi pa naitala|Mitambong: wala pa matala`,
                                        )
                                      : F(`Attendance|Dumalo|Mitambong`) +
                                        `: ` +
                                        attendanceValue(e),
                                }),
                              ],
                            }),
                            n.jsxs(`div`, {
                              className: `buttons`,
                              children: [
                                n.jsx(`button`, {
                                  className: `outline`,
                                  "aria-label": an,
                                  title: an,
                                  onClick: () => V(e),
                                  children: n.jsx(_i, {}),
                                }),
                                n.jsxs(`button`, {
                                  className: `outline`,
                                  onClick: () => it(e),
                                  children: [n.jsx(Cr, {}), F(Ee[0])],
                                }),
                                n.jsxs(`button`, {
                                  className: `primary`,
                                  onClick: () => it(e, `live`),
                                  children: [n.jsx(mr, {}), F(pt)],
                                }),
                                n.jsx(`button`, {
                                  "aria-label": `Menu`,
                                  onClick: (t) => {
                                    (t.stopPropagation(),
                                      oe(ae === e.id ? `` : e.id));
                                  },
                                  children: n.jsx(un, {}),
                                }),
                              ],
                            }),
                            ae === e.id &&
                              n.jsx(`div`, {
                                className: `menu`,
                                children: [rn, xe, Ei].map((r, i) =>
                                  n.jsxs(
                                    `button`,
                                    {
                                      onClick: async () => {
                                        if (!i) return ot(e);
                                        (i === 1
                                          ? (e.archived = !e.archived)
                                          : (await confirm(F(Ee[3]) + `?`)) &&
                                            (t.list = t.list.filter(
                                              (t) => t !== e,
                                            )),
                                          P());
                                      },
                                      children: [
                                        n.jsx(r, {}),
                                        F(
                                          i === 1 && e.archived
                                            ? `Restore|Ibalik|Ibalik`
                                            : Ee[i + 1],
                                        ),
                                      ],
                                    },
                                    i,
                                  ),
                                ),
                              }),
                          ],
                        },
                        e.id,
                      );
                    }),
                  ],
                }),
              B === 3 &&
                n.jsxs(`div`, {
                  className: `panel settings`,
                  children: [
                    st(t, `ward`, `Ward / Branch`),
                    ct(`ui`, ut),
                    ct(`read`, tt[0]),
                    ct(`print`, tt[2]),
                    n.jsx(`p`, {
                      children: F(
                        `Programs stay on this device. Clearing app data erases them. Keep backups private.|Nasa app lamang ang mga programa. Mabubura kapag nilinis ang data. Ingatan ang backup.|Dinhi lang sa app ang programa. Mapapas kon limpyohan ang data. Ampingi ang backup.`,
                      ),
                    }),
                    n.jsx(`a`, {
                      download: `ward-backup.json`,
                      href:
                        `data:application/json;charset=utf-8,` +
                        encodeURIComponent(JSON.stringify(t)),
                      children: F(
                        `Download backup|I-download ang backup|I-download ang backup`,
                      ),
                    }),
                    n.jsxs(`label`, {
                      children: [
                        F(`Restore backup|Ibalik ang backup|Ibalik ang backup`),
                        n.jsx(`input`, {
                          type: `file`,
                          accept: `.json`,
                          onChange: async (e) => {
                            try {
                              let t = JSON.parse(
                                await e.target.files[0].text(),
                              );
                              if (
                                t.id !== 1 ||
                                !(r.slice(0,3)[t.ui]&&[t.read,t.print].every(e=>r[e])) ||
                                (t.members !== void 0 &&
                                  (!Array.isArray(t.members) ||
                                    !t.members.every(
                                      (e) => typeof e == `string`,
                                    ))) ||
                                ![...t.list, ...t.templates].every(
                                  (e) =>
                                    o[e.k] &&
                                    Array.isArray(e.roles) &&
                                    e.items.every(
                                      (e) =>
                                        c[e.k] &&
                                        [
                                          e.script,
                                          e.num,
                                          e.text,
                                          e.stale,
                                        ].every(Array.isArray),
                                    ),
                                )
                              )
                                throw Error();
                              (await confirm(
                                F(
                                  `Replace all programs?|Palitan ang lahat?|Ilisan ang tanan?`,
                                ),
                              )) &&
                                (await S.table(`state`).put(t),
                                location.reload());
                            } catch {
                              alert(
                                F(
                                  `Invalid backup|Maling backup|Sayop nga backup`,
                                ),
                              );
                            }
                          },
                        }),
                      ],
                    }),
                  ],
                }),
              (_t || ye) &&
                n.jsxs(`div`, {
                  className: `bar heading controls program-toolbar`,
                  children: [
                    n.jsxs(`button`, {
                      onClick: () => nt(ye ? `edit` : `home`),
                      children: [n.jsx(et, {}), F(z)],
                    }),
                    n.jsxs(`div`, {
                      className: `buttons`,
                      children: [
                        n.jsxs(`button`, {
                          className: `outline`,
                          onClick: () => V(I),
                          children: [n.jsx(_i, {}), an],
                        }),
                        _t
                          ? n.jsxs(`button`, {
                              className: `outline`,
                              onClick: () => {
                                (ce(2), nt(`preview`));
                              },
                              children: [
                                n.jsx(ai, {}),
                                F(
                                  `Preview & print|Tingnan at i-print|Tan-awa ug i-print`,
                                ),
                              ],
                            })
                          : n.jsxs(`button`, {
                              className: `outline`,
                              onClick: () => runtime.print(on(), j, ge),
                              children: [
                                n.jsx(ai, {}),
                                F(`Print / PDF|I-print / PDF|I-print / PDF`),
                              ],
                            }),
                        n.jsxs(`button`, {
                          className: `primary`,
                          onClick: () => {
                            (ce(0), ue(0), nt(`live`));
                          },
                          children: [n.jsx(mr, {}), F(pt)],
                        }),
                      ],
                    }),
                  ],
                }),
              _t &&
                n.jsxs(`div`, {
                  className: `columns`,
                  children: [
                    n.jsxs(`div`, {
                      children: [
                        n.jsx(`h2`, { children: D(I, t.ui) }),
                        n.jsxs(`div`, {
                          className: `panel grid`,
                          children: [
                            n.jsxs("label",{children:["Program language",n.jsx("select",{"aria-label":"Program language",value:Number.isInteger(I.programLanguage)?I.programLanguage:-1,onChange:(event)=>{const chosen=+event.target.value;if(chosen===-1){delete I.programLanguage;he(t.ui)}else{I.programLanguage=chosen;he(chosen)}P()},children:[n.jsx("option",{value:-1,children:"Use app defaults"}),...r.map((name,index)=>n.jsx("option",{value:index,children:name},name))]})]}),
                            I.programLanguage===3&&n.jsx("small",{className:"fieldHelp",children:"Bikol program wording — draft, native-speaker review needed. "+bikolDraft.strings.draftReviewNotice}),
                            st(I, `title`, `Title|Pamagat|Titulo`),
                            st(I, `ward`, `Ward / Branch`),
                            st(I, `stake`, `Stake / District`),
                            st(I, `place`, `Location|Lugar|Dapit`),
                            st(I, `day`, `Date|Petsa|Petsa`, `date`),
                            st(I, `time`, `Time|Oras|Oras`, `time`),
                            st(
                              I,
                              `duration`,
                              `Meeting length (min)|Tagal (min)|Gidugayon (min)`,
                              `number`,
                            ),
                            attendanceField(I),
                            n.jsxs(`label`, {
                              children: [
                                F(
                                  `Script style|Estilo ng iskrip|Estilo sa iskrip`,
                                ),
                                n.jsxs(`select`, {
                                  value: I.style || `full`,
                                  onChange: (e) => {
                                    ((I.style = e.target.value), P());
                                  },
                                  children: [
                                    n.jsx(`option`, {
                                      value: `full`,
                                      children: F(
                                        `Reflective|May pagninilay|May pagpamalandong`,
                                      ),
                                    }),
                                    n.jsx(`option`, {
                                      value: `brief`,
                                      children: F(`Brief|Maikli|Mubo`),
                                    }),
                                  ],
                                }),
                              ],
                            }),
                            n.jsxs(`label`, {
                              children: [
                                n.jsx(`input`, {
                                  type: `checkbox`,
                                  checked: !!I.combineTalks,
                                  onChange: () => {
                                    ((I.combineTalks = !I.combineTalks), P());
                                  },
                                }),
                                F(
                                  `Introduce consecutive speakers together|Sabay na ipakilala ang magkakasunod na tagapagsalita|Dungan nga ipaila ang sunodsunod nga mamumulong`,
                                ),
                              ],
                            }),
                            l.map((e, t) =>
                              n.jsx(
                                `div`,
                                {
                                  children: st(I.roles, t, e, void 0, () =>
                                    I.items
                                      .filter((e) => e.k === 0)
                                      .forEach(
                                        (e) =>
                                          (e.stale = e.script.map(Boolean)),
                                      ),
                                  ),
                                },
                                e,
                              ),
                            ),
                          ],
                        }),
                        n.jsxs(`div`, {
                          className: `bar`,
                          children: [
                            n.jsx(`h2`, {
                              children: F(
                                `Program order|Daloy ng programa|Han-ay sa programa`,
                              ),
                            }),
                            n.jsxs(`span`, {
                              children: [
                                I.items.filter(T).length,
                                ` `,
                                F(`incomplete|kulang|kulang`),
                                ` ·`,
                                ` `,
                                I.items.reduce(
                                  (e, t) =>
                                    t.hidden ? e : e + Number(t.minutes),
                                  0,
                                ),
                                ` `,
                                `min`,
                              ],
                            }),
                          ],
                        }),
                        I.items.map((e, t) =>
                          n.jsxs(
                            `details`,
                            {
                              className: `programItem`,
                              itemId: e.id,
                              children: [
                                n.jsxs(`summary`, {
                                  children: [
                                    n.jsxs(`span`, {
                                      children: [
                                        t + 1,
                                        `. `,
                                        F(c[e.k]),
                                        ` `,
                                        e.hidden ? ` (–)` : T(e) ? ` •` : ``,
                                      ],
                                    }),
                                    n.jsx(`span`, { children: O(e, A) }),
                                  ],
                                }),
                                n.jsxs(`div`, {
                                  className: `pad`,
                                  children: [
                                    n.jsxs(`div`, {
                                      className: `buttons`,
                                      children: [
                                        [-1, 1].map((r) =>
                                          n.jsx(
                                            `button`,
                                            {
                                              disabled: !I.items[t + r],
                                              onClick: () => {
                                                (I.items.splice(t, 1),
                                                  I.items.splice(t + r, 0, e),
                                                  P());
                                              },
                                              children:
                                                r === 1
                                                  ? n.jsx(we, {})
                                                  : n.jsx(rt, {}),
                                            },
                                            r,
                                          ),
                                        ),
                                        n.jsx(`button`, {
                                          onClick: async () => {
                                            (await confirm(F(Ee[3]) + `?`)) &&
                                              (I.items.splice(t, 1), P());
                                          },
                                          children: n.jsx(Ei, {}),
                                        }),
                                      ],
                                    }),
                                    e.k === 0 &&
                                      n.jsx(`p`, {
                                        className: `fieldHelp`,
                                        children: F(
                                          `The conductor gives the welcome. List guests or families here. Enter visiting leaders above.|Ang nangangasiwa ang babati. Ilagay dito ang mga panauhin o pamilya. Ilagay sa itaas ang mga bisitang lider.|Ang tigpahigayon ang moabiabi. Isulat dinhi ang mga bisita o pamilya. Isulat sa ibabaw ang mga bisitang lider.`,
                                        ),
                                      }),
                                    d[e.k] && ![1, 9].includes(e.k) && St(e),
                                    e.k === 7 &&
                                      st(
                                        e,
                                        `minutes`,
                                        `Speaking time (minutes)|Oras ng mensahe (minuto)|Oras sa mensahe (minuto)`,
                                        `number`,
                                      ),
                                    n.jsx(`div`, {
                                      className: `tabs`,
                                      children: r.map((e, t) =>
                                        n.jsx(
                                          `button`,
                                          {
                                            className: A === t ? `on` : ``,
                                            onClick: () => he(t),
                                            children: e,
                                          },
                                          e,
                                        ),
                                      ),
                                    }),
                                    C(e.k)
                                      ? n.jsx(
                                          ga,
                                          { i: e, l: A, save: P, t: F },
                                          A,
                                        )
                                      : n.jsx(
                                          ya,
                                          {
                                            i: e,
                                            p: I,
                                            l: A===3?0:A,
                                            t: F,
                                            role: a(c[e.k], A),
                                            meeting: D(I, A),
                                            day: gt(I, A),
                                          },
                                          JSON.stringify([
                                            e.name,
                                            e.text,
                                            e.minutes,
                                            A,
                                            I.time,
                                            I.day,
                                            I.title,
                                            I.place,
                                            I.ward,
                                          ]),
                                        ),
                                    C(e.k) && A!==3 &&
                                      st(
                                        e.num,
                                        A,
                                        `Hymn number|Bilang ng himno|Numero sa himno`,
                                        void 0,
                                        () => (e.stale = e.script.map(Boolean)),
                                      ),
                                    ((C(e.k)&&A!==3) ||
                                      [1, 4, 7, 8, 13, 15, 16].includes(e.k)) &&
                                      Ct(e),
                                    (function (e) {
                                      if (e.hidden) return null;
                                      let t =
                                          xt.get(e.id) ??
                                          vl(
                                            I,
                                            [e],
                                            A,
                                            D(I, A),
                                            c.map((e) => a(e, A)),
                                            !0,
                                          )[0],
                                        r = !!e.script[A]?.trim();
                                      return n.jsxs(`div`, {
                                        className: `itemScript`,
                                        children: [
                                          n.jsxs(`b`, {
                                            children: [
                                              n.jsx(mr, {}),
                                              F(
                                                r
                                                  ? `Your script|Iskrip mo|Imong iskrip`
                                                  : `Conductor’s line|Linya ng nangangasiwa|Isulti sa tigpahigayon`,
                                              ),
                                            ],
                                          }),
                                          t.cue &&
                                            n.jsx(`em`, { children: t.cue }),
                                          t.text &&
                                            n.jsx(`p`, {
                                              lang: i[A],
                                              children: t.text,
                                            }),
                                          r
                                            ? n.jsx(`button`, {
                                                onClick: async () => {
                                                  (await confirm(
                                                    F(
                                                      `Restore automatic wording?|Ibalik ang awtomatikong iskrip?|Ibalik ang awtomatikong iskrip?`,
                                                    ),
                                                  )) &&
                                                    ((e.script[A] = ``),
                                                    (e.stale[A] = !1),
                                                    P());
                                                },
                                                children: F(
                                                  `Restore automatic script|Ibalik ang awtomatikong iskrip|Ibalik ang awtomatikong iskrip`,
                                                ),
                                              })
                                            : t.text &&
                                              !T(e) &&
                                              n.jsxs(`button`, {
                                                onClick: (n) => {
                                                  ((e.script[A] = t.text),
                                                    (e.stale[A] = !1),
                                                    P(),
                                                    runtime.editScript(e.id));
                                                },
                                                children: [
                                                  n.jsx(Cr, {}),
                                                  F(
                                                    `Edit this line|I-edit ang linyang ito|Usba kini nga linya`,
                                                  ),
                                                ],
                                              }),
                                          !r &&
                                            [3, 11].includes(e.k) &&
                                            n.jsx(`small`, {
                                              children: F(
                                                `When paired with a hymn, the prayer is announced before singing.|Kapag kasunod ng himno, ipapakilala ang magdarasal bago umawit.|Kon mosunod sa himno, ipaila ang mag-ampo sa dili pa mokanta.`,
                                              ),
                                            }),
                                        ],
                                      });
                                    })(e),
                                    n.jsxs(`details`, {
                                      className: `advanced`,
                                      children: [
                                        n.jsx(`summary`, {
                                          children: F(
                                            `Advanced options|Karagdagang opsyon|Dugang nga mga kapilian`,
                                          ),
                                        }),
                                        n.jsxs(`div`, {
                                          children: [
                                            [1, 9].includes(e.k) && St(e),
                                            !d[e.k] &&
                                              e.name &&
                                              st(
                                                e,
                                                `name`,
                                                `Previously saved name|Dating pangalan|Gitipig nga ngalan`,
                                              ),
                                            [0, 6, 9, 12, 14].includes(e.k) &&
                                              Ct(e),
                                            [3, 11].includes(e.k) &&
                                              e.text.some(Boolean) &&
                                              Ct(e),
                                            e.k !== 7 &&
                                              (![3, 11].includes(e.k) ||
                                                e.minutes) &&
                                              st(
                                                e,
                                                `minutes`,
                                                `Estimated minutes (optional)|Tinatayang minuto (opsyonal)|Gibanabanang minuto (opsyonal)`,
                                                `number`,
                                              ),
                                            n.jsx(`div`, {
                                              className: `scriptInput`,
                                              children: st(
                                                e.script,
                                                A,
                                                `Custom script|Sariling iskrip|Kaugalingong iskrip`,
                                                `area`,
                                                () => (e.stale[A] = !1),
                                              ),
                                            }),
                                            e.stale[A] &&
                                              n.jsxs(`button`, {
                                                onClick: () => {
                                                  ((e.stale[A] = !1), P());
                                                },
                                                children: [
                                                  n.jsx(ft, {}),
                                                  F(
                                                    `Reviewed|Nasuri na|Nasusi na`,
                                                  ),
                                                ],
                                              }),
                                            st(
                                              e,
                                              `notes`,
                                              `Private notes|Pribadong tala|Pribadong nota`,
                                              `area`,
                                            ),
                                          ],
                                        }),
                                      ],
                                    }),
                                    [`public`, `hidden`].map((t, r) =>
                                      n.jsxs(
                                        `label`,
                                        {
                                          children: [
                                            n.jsx(`input`, {
                                              type: `checkbox`,
                                              checked: e[t],
                                              onChange: () => {
                                                ((e[t] = !e[t]), P());
                                              },
                                            }),
                                            F(
                                              r
                                                ? `Hide item|Itago|Tagoa`
                                                : `Include in handout|Isama sa polyeto|Iapil sa handout`,
                                            ),
                                          ],
                                        },
                                        t,
                                      ),
                                    ),
                                  ],
                                }),
                              ],
                            },
                            e.id,
                          ),
                        ),
                        n.jsxs(`select`, {
                          value: ``,
                          onChange: (e) => {
                            let t = b(+e.target.value),
                              n = I.items.findIndex((e) => e.k === 9);
                            (I.k === 4 && n >= 0 && ![9, 10, 11].includes(t.k)
                              ? I.items.splice(n, 0, t)
                              : I.items.push(t),
                              P());
                          },
                          children: [
                            n.jsxs(`option`, {
                              disabled: !0,
                              value: ``,
                              children: [`+ `, F(`Add item|Magdagdag|Idugang`)],
                            }),
                            c.map((e, t) =>
                              n.jsx(`option`, { value: t, children: F(e) }, e),
                            ),
                          ],
                        }),
                        n.jsx(`button`, {
                          className: `outline`,
                          onClick: async () => {
                            let e = await prompt(
                              F(
                                `Template name|Pangalan ng template|Ngalan sa template`,
                              ),
                            );
                            e &&
                              (t.templates.push({
                                ...structuredClone(I),
                                title: e,
                                attendance: null,
                              }),
                              P(),
                              nt(`templates`));
                          },
                          children: F(
                            `Save as template|I-save bilang template|Tipigi isip template`,
                          ),
                        }),
                      ],
                    }),
                    n.jsxs(`aside`, {
                      children: [
                        en,
                        vt.some(wt) && n.jsx(`strong`, { children: F(Et) }),
                        on(),
                      ],
                    }),
                  ],
                }),
              ye &&
                n.jsxs(`div`, {
                  className: `preview`,
                  children: [
                    en,
                    n.jsxs(`div`, {
                      className: `controls bar`,
                      children: [
                        n.jsxs(`select`, {
                          value: j,
                          onChange: (e) => M(e.target.value),
                          children: [
                            n.jsx(`option`, { children: `A4` }),
                            n.jsx(`option`, { children: `Letter` }),
                          ],
                        }),
                        n.jsxs(`label`, {
                          children: [
                            n.jsx(`input`, {
                              type: `checkbox`,
                              checked: ge,
                              onChange: () => N(!ge),
                            }),
                            `½ `,
                            F(`page|pahina|panid`),
                          ],
                        }),
                        vt.some(wt) && n.jsx(`strong`, { children: F(Et) }),
                      ],
                    }),
                    n.jsx(runtime.Design, { program: I, save: P, t: F }),
                    n.jsx(`style`, {
                      children:
                        `@page{size:` +
                        j +
                        (ge ? ` landscape` : ` portrait`) +
                        `;margin:10mm}`,
                    }),
                    on(),
                  ],
                }),
              L &&
                n.jsxs(`div`, {
                  className: `live ` + (pe ? `night` : ``),
                  children: [
                    n.jsxs(`div`, {
                      className: `bar`,
                      children: [
                        n.jsxs(`button`, {
                          onClick: () => nt(`edit`),
                          children: [n.jsx(et, {}), F(Ee[0])],
                        }),
                        n.jsx(ba, {
                          minutes:
                            Number(I.duration) > 0 && Number(I.duration) < 1440
                              ? Number(I.duration)
                              : 60,
                          t: F,
                        }),
                        n.jsxs(`div`, {
                          className: `buttons`,
                          children: [
                            n.jsx(`button`, {
                              onClick: () => fe(Math.max(18, de - 3)),
                              children: `A−`,
                            }),
                            n.jsx(`button`, {
                              onClick: () => fe(Math.min(54, de + 3)),
                              children: `A+`,
                            }),
                            n.jsx(`button`, {
                              onClick: () => me(!pe),
                              children: n.jsx(_r, {}),
                            }),
                            n.jsx(`button`, {
                              onClick: () =>
                                document.fullscreenElement
                                  ? document.exitFullscreen()
                                  : document.documentElement.requestFullscreen?.(),
                              children: n.jsx(dr, {}),
                            }),
                          ],
                        }),
                      ],
                    }),
                    en,
                    !se &&
                      bt.length > 0 &&
                      !h &&
                      n.jsx(`button`, {
                        className: `outline`,
                        onClick: () => _(!0),
                        children: F(`Teleprompter|Teleprompter|Teleprompter`),
                      }),
                    se === 1
                      ? on()
                      : h && bt.length
                        ? n.jsx(Sa, {
                            blocks: bt,
                            pos: le,
                            move: ue,
                            t: F,
                            size: de,
                            roles: I.roles,
                            exit: () => _(!1),
                          })
                        : bt.length
                          ? n.jsxs(`div`, {
                              className: `reading`,
                              lang: i[be],
                              children: [
                                n.jsxs(`small`, {
                                  children: [le + 1, ` / `, bt.length],
                                }),
                                n.jsx(`h2`, { children: bt[le].label }),
                                bt[le].cue &&
                                  n.jsx(`em`, {
                                    className: `cue`,
                                    children: bt[le].cue,
                                  }),
                                n.jsx(`p`, {
                                  style: { fontSize: de },
                                  children: bt[le].text,
                                }),
                                n.jsx(`em`, { children: bt[le].notes }),
                                n.jsxs(`div`, {
                                  className: `bar`,
                                  children: [
                                    n.jsxs(`button`, {
                                      disabled: !le,
                                      onClick: () => ue(le - 1),
                                      children: [n.jsx(et, {}), F(z)],
                                    }),
                                    n.jsxs(`button`, {
                                      className: `primary`,
                                      onClick: () => {
                                        (le === bt.length - 1
                                          ? nt(`home`)
                                          : ue(le + 1),
                                          runtime.top());
                                      },
                                      children: [
                                        bt[le + 1]
                                          ? bt[le + 1].label
                                          : F(`Finish|Tapos|Human`),
                                        n.jsx(yt, {}),
                                      ],
                                    }),
                                  ],
                                }),
                              ],
                            })
                          : F(`Add items first|Magdagdag muna|Idugang una`),
                  ],
                }),
            ],
          }),
          !L &&
            n.jsxs(`footer`, {
              children: [
                n.jsx(tn, {}),
                n.jsxs(`div`, {
                  className: `planner-footer-contact`,
                  children: [
                    n.jsx(`div`, {
                      children: F(
                        `Stored on this device · Unofficial planning tool|Lokal na imbakan · Di-opisyal na kasangkapan|Gitipigan dinhi · Dili opisyal nga himan`,
                      ),
                    }),
                    n.jsx(`strong`, {
                      children: `Vibecoded by Angelo Caringal`,
                    }),
                    n.jsxs(`div`, {
                      children: [
                        `For issues, problems, or suggestions, please email `,
                        n.jsx(`a`, {
                          href: `mailto:angelobcaringal@gmail.com`,
                          children: `angelobcaringal@gmail.com`,
                        }),
                      ],
                    }),
                    n.jsx(`a`, {
                      href: `https://github.com/sir-eloyou/ward-program-planner`,
                      target: `_blank`,
                      rel: `noopener noreferrer`,
                      children: `GitHub project repository`,
                    }),
                    n.jsxs(`section`, {
                      id: `android-download`,
                      "aria-label": `Android preview`,
                      children: [
                        n.jsx(`a`, {
                          className: `apk-download`,
                          href: `https://github.com/sir-eloyou/ward-program-planner/releases/download/v0.1.1-preview.2/app-arm64-v8a-release.apk`,
                          children: `Download Android app (Preview)`,
                        }),
                        n.jsxs(`div`, {
                          children: [
                            `ARM64 APK · 19.6 MB · `,
                            n.jsx(`a`, {
                              href: `https://github.com/sir-eloyou/ward-program-planner/releases/tag/v0.1.1-preview.2`,
                              children: `Other devices`,
                            }),
                          ],
                        }),
                        n.jsx(`div`, {
                          children: `Test preview only. Unavailable on Google Play.`,
                        }),
                        n.jsx(`div`, {
                          children: `Back up your records before updating. If the update fails, keep the existing app installed.`,
                        }),
                      ],
                    }),
                  ],
                }),
              ],
            }),
        ],
      });
    }
    return {
      Planner: ne,
      Advisory: PlannerAdvisory,
      create: x,
      types: o,
      labels: c,
      script: vl,
      item: b,
      hymns: ma,
      bikolManifest,bikolDraft,bikolSearch,selectBikol,bikolEntry,bikolText,bikolScript,
      hymnMatches,
      hymnPageSize,
      hymnOutput: ee,
      itemOutput: O,
      initial: () => ({
        id: 1,
        ui: 0,
        read: 0,
        print: 0,
        ward: "",
        members: [],
        list: [x(0)],
        templates: [],
      }),
    };
  })();
};
