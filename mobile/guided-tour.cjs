// Temporary native tour configuration. It never stores a program or member.
const steps = Object.freeze([
  {route:"home",target:"new",title:["Create a program","Gumawa ng programa","Paghimo og programa","Maghimo nin programa"],body:["Start with New program on your dashboard.","Pindutin ang Bagong programa sa Dashboard.","Pilia ang Bag-ong programa sa Dashboard.","Pilia an Bagong programa sa Dashboard."]},
  {route:"templates",target:"template",title:["Choose a template","Pumili ng template","Pagpili og template","Magpili nin template"],body:["Choose a meeting type. The example uses a sacrament meeting.","Pumili ng uri ng pulong. Sacrament meeting ang halimbawa.","Pilia ang klase sa miting. Sacrament meeting ang pananglitan.","Pilia an klase nin pulong. Sacrament meeting an halimbawa."]},
  {route:"edit",target:"assignment",title:["Edit assignments","Ayusin ang mga tungkulin","Usba ang mga buluhaton","Ayuson an mga katungdanan"],body:["Enter the meeting details and assign people. These are example fields, not your real records.","Ilagay ang detalye at mga tungkulin. Mga halimbawa lamang ito.","Isulat ang detalye ug mga buluhaton. Pananglitan lamang kini.","Ilaog an detalye asin mga katungdanan. Halimbawa sana ini."]},
  {route:"preview",target:"share",title:["Preview and share","Tingnan at ibahagi","Tan-awa ug ipaambit","Hilingon asin ibahagi"],body:["Choose a preview, then Share or Print / PDF. The tour never sends or prints anything.","Pumili ng preview, saka Ibahagi o I-print / PDF. Walang ipapadala o ipi-print sa tour.","Pilia ang preview, dayon Ipaambit o Print / PDF. Walay ipadala sa tour.","Pilia an preview, tapos Ibahagi o Print / PDF. Mayo nin ipapadara sa tour."]},
  {route:"live",target:"timer",title:["Conduct the meeting","Pangasiwaan ang pulong","Dumala sa miting","Pangasiwaan an pulong"],body:["Follow the script and watch the countdown. Reset restarts the timer. This is only a practice timer.","Sundan ang iskrip at countdown. Nagsisimula muli ang timer sa Reset. Praktis lamang ito.","Sunda ang iskrip ug countdown. Ang Reset mobalik sa sinugdanan. Praktis lamang.","Sunda an iskrip asin countdown. An Reset mag-uumpisa giraray. Praktis sana ini."]},
  {route:"edit",target:"attendance",title:["Record attendance","Itala ang dumalo","Irekord ang mitambong","Irekord an nag-atender"],body:["Enter the actual headcount after the meeting. Leave it blank until counted; zero is a recorded count.","Ilagay ang aktuwal na bilang pagkatapos ng pulong. Iwang blangko hanggang mabilang; naitalang bilang ang zero.","Isulat ang ihap human sa miting. Biyai nga blangko hangtod maihap; rekord ang zero.","Ilaog an bilang pagkatapos kan pulong. Bayaan na blangko sagkod mabilang; rekord an zero."]},
]);
const copy = (values, locale) => values[locale] || values[0];
const routeFor = i => steps[i]?.route || "home";
const next = i => Math.min(steps.length, i+1);
const back = i => Math.max(0,i-1);
function example(initial,locale) {
  const data=initial();
  data.ui=data.read=data.print=locale||0;
  data.ward="Practice example";
  data.members=[];
  data.list[0].ward="Practice example";
  data.list[0].title="Practice meeting";
  data.list[0].attendance=null;
  return data;
}
// Independent native animation policy. A missing, failed or enabled reduced-
// motion preference shows the complete screen without transitions.
function animateWelcome(animated,accessibility,mark,content) {
  let active=true,animation,staticMode=false;
  const immediate=()=>{staticMode=true;animation?.stop();mark.setValue(1);content.setValue(1);};
  const animate=()=>{
    if(!active||staticMode)return;
    animation=animated.sequence([
      animated.timing(mark,{toValue:1,duration:260,useNativeDriver:true}),
      animated.timing(content,{toValue:1,duration:220,useNativeDriver:true}),
    ]);
    animation.start();
  };
  const sub=accessibility?.addEventListener?.("reduceMotionChanged",reduced=>{if(active&&reduced)immediate()});
  try {
    if(accessibility?.isReduceMotionEnabled)Promise.resolve(accessibility.isReduceMotionEnabled()).then(reduced=>{if(active){if(reduced)immediate();else animate();}}).catch(()=>{if(active)immediate()});
    else immediate();
  }catch{immediate();}
  return()=>{active=false;animation?.stop();sub?.remove?.();};
}
module.exports={steps,copy,routeFor,next,back,example,animateWelcome};
