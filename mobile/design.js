// Trust only indexes into this fixed set. No imported SVG or arbitrary URLs.
const frames = [
  "Original leaves",
  "Classic single",
  "Classic double",
  "Corner diamonds",
  "Olive branch",
  "Ornamental",
  "Minimal",
  "Heritage steps", "Chapel arch", "Gold ribbon", "Living water", "Woven corners",
];
const marks = [
  "Original symbol",
  "Open book",
  "Olive sprig",
  "Morning light",
  "Lily",
  "North star",
  "No symbol",
  "Chapel outline", "Candle", "Wheat sprig", "Music note", "Peace dove",
];
const headers=["Original layout","Reverent Classic","Modern Ward","Quiet Editorial","Compact Program","Program First"];
const typographyOptions=["Classic Serif","Modern Sans","Editorial"];
const columnOptions=["Auto","One column","Two columns"];
const newPaperStyle=()=>({frame:7,mark:1,header:1,columns:0,typography:0});
const churchName="The Church of Jesus Christ of Latter-day Saints";
const churchLines=type=>type===2?["The Church of","Jesus Christ","of Latter-day Saints"]:["THE CHURCH OF","JESUS CHRIST","OF LATTER-DAY SAINTS"];
function choice(i, set, fallback=0) {
  return Number.isInteger(i) && i >= 0 && i < set.length ? i : fallback;
}
function styleOf(program = {}) {
  const p = program.paperStyle || {};
  return { frame: choice(p.frame, frames), mark: choice(p.mark, marks),header:choice(p.header,headers),columns:choice(p.columns,columnOptions,1),typography:choice(p.typography,typographyOptions) };
}
function svg(size, content) {
  // react-native-svg has inconsistent inherited paint on some Android closed
  // paths. Keep the same artwork but make paint explicit on every primitive.
  content=content.replace(/<(path|circle|ellipse|line|rect|polyline|polygon)\b([^>]*?)(\/?)>/g,(_,tag,attrs,end)=>{
    for(const [key,value] of [["fill","none"],["stroke","#294e63"],["stroke-width","2"],["stroke-linecap","round"],["stroke-linejoin","round"]]){
      if(!new RegExp("(?:^|\\s)"+key+"\\s*=").test(attrs))attrs+=' '+key+'="'+value+'"';
    }
    return "<"+tag+attrs+end+">";
  });
  return (
    '<svg xmlns="http://www.w3.org/2000/svg" width="' +
    size +
    '" height="' +
    size +
    '" viewBox="0 0 ' +
    size +
    " " +
    size +
    '" fill="none" stroke="#294e63" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
    content +
    "</svg>"
  );
}
const foil = "#b58a46";
const ring = (x, y, r) =>
  '<circle cx="' +
  x +
  '" cy="' +
  y +
  '" r="' +
  r +
  '" fill="' +
  foil +
  '" stroke="none"/>';
const beam = (x, y, deg, inner, outer) =>
  '<path transform="rotate(' +
  deg +
  " " +
  x +
  " " +
  y +
  ')" d="M' +
  x +
  " " +
  (y - inner) +
  "V" +
  (y - outer) +
  '" stroke="' +
  foil +
  '"/>';
const corners = [
  null,
  null,
  null,
  svg(
    82,
    '<path d="M4 54V4H54M11 41V11H41M14 24L24 14L34 24L24 34Z"/>' +
      ring(24, 24, 4),
  ),
  svg(
    82,
    '<path d="M7 70Q4 5 70 7" stroke="#9b773a"/><path fill="#476c5a" stroke="none" d="M8 59Q18 42 29 46Q25 57 8 59M14 37Q-1 26 4 13Q16 18 14 37M32 16Q15 14 19 3Q33 4 32 16M44 12Q52 12 50 30Q39 27 44 12M55 8Q68 9 70 20Q58 22 55 8"/>' +
      ring(27, 29, 4),
  ),
  svg(
    82,
    '<path d="M6 70V30C6 8 33 8 33 23S10 29 19 20M70 6H30C8 6 8 33 23 33S29 10 20 19" stroke="#956a2c"/>' +
      ring(40, 12, 3) +
      ring(12, 40, 3),
  ),
  null,
];
// New frame and symbol IDs append after the seven persisted original choices.
corners.push(
 svg(82,'<path d="M4 55V31H13V13H31V4H55M19 40V21H40" stroke-width="2"/><path d="M13 56V35M35 13H56" stroke="#b58a46"/>'),
 svg(82,'<path d="M5 57V30Q5 5 30 5H57M12 49V30Q12 12 30 12H49" stroke="#b58a46"/>'),
 null,null,
 svg(82,'<path d="M5 26L26 5M5 38L38 5M5 50L50 5" stroke="#b58a46"/><path d="M9 44L44 9"/>')
);
const petals = Array.from(
  { length: 6 },
  (_, i) =>
    '<path transform="rotate(' +
    i * 60 +
    ' 40 40)" d="M40 40Q21 25 40 8Q59 25 40 40Z"/>',
).join("");
const logos = [
  null,
  svg(
    80,
    '<path d="M40 24Q25 14 7 17V59Q25 56 40 65Q55 56 73 59V17Q55 14 40 24V65M15 27L32 31M15 36L32 40M48 31L65 27M48 40L65 36"/>' +
      ring(40, 14, 4),
  ),
  svg(
    80,
    '<path d="M12 68Q28 29 65 11"/><path fill="#486d5b" stroke="none" d="M20 53Q5 47 12 25Q26 37 20 53M29 41Q44 32 59 45Q43 51 29 41M37 30Q24 14 34 5Q43 11 37 30M48 23Q62 16 74 25Q61 36 48 23"/>' +
      ring(28, 56, 4),
  ),
  svg(
    80,
    '<path d="M6 52H74M17 61H63M27 69H53"/><path stroke="#b58a46" d="M19 52A21 21 0 0 1 61 52"/>' +
      Array.from({ length: 7 }, (_, i) =>
        beam(40, 52, i * 25 - 75, 26, 35),
      ).join(""),
  ),
  svg(80, petals + ring(40, 40, 6)),
  svg(
    80,
    '<path d="M40 4L46 34L76 40L46 46L40 76L34 46L4 40L34 34L40 4"/>' +
      ring(40, 40, 4) +
      [45, 135, 225, 315].map((i) => beam(40, 40, i, 15, 26)).join(""),
  ),
  null,
];
logos.push(
 svg(80,'<path d="M12 65V36L27 24V16L40 4L53 16V24L68 36V65H12M22 65V38L40 24L58 38V65M34 65V49Q40 37 46 49V65"/><path d="M40 9V20M6 71H74" stroke="#b58a46"/>'),
 svg(80,'<path d="M30 34H50V67H30V34M18 67H62"/><path d="M40 8Q60 22 40 31Q20 22 40 8ZM40 31V37M11 72H69" stroke="#b58a46"/>'),
 svg(80,'<path d="M18 74L61 11" stroke="#b58a46"/><path d="M29 57L16 43L19 35L35 43M38 45L59 43L65 30L48 30M43 33L34 20L38 12L49 25M54 20H67L73 10L61 11"/>'),
 svg(80,'<path d="M34 56V18L61 10V48M34 26L61 18M12 69H69" stroke="#b58a46"/><ellipse cx="25" cy="56" rx="9" ry="6"/><ellipse cx="52" cy="48" rx="9" ry="6"/>'),
 svg(80,'<path d="M8 42L24 47L40 36L23 12L41 17L57 33L66 30L75 36L65 45L62 54L47 61L31 60L16 69L23 54L8 42"/><path d="M64 46L74 52L78 46" stroke="#b58a46"/>')
);
function rowWeight(text) {const str=String(text||"");return Math.max(1,1+Math.ceil(str.length/65)+Math.min(100,str.split("\n").length-1));}
function useTwoColumns(style,rows,{half=false,script=false}={}){
 if(half||script||style.columns===1)return false;
 return style.columns===2||rows.length>=13||rows.reduce((sum,row)=>sum+rowWeight(row),0)>=39;
}
function splitRows(rows,weight=rowWeight){
 if(rows.length<2)return [rows,[]];
 let target=rows.reduce((sum,row)=>sum+weight(row),0)/2, running=0, best=1, delta=Infinity;
 for(let i=1;i<rows.length;i++){running+=weight(rows[i-1]);let diff=Math.abs(target-running);if(diff<delta){delta=diff;best=i;}}
 return [rows.slice(0,best),rows.slice(best)];
}
module.exports={frames,marks,headers,columnOptions,typographyOptions,churchName,churchLines,newPaperStyle,styleOf,corners,logos,rowWeight,useTwoColumns,splitRows};
