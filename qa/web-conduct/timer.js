function ba({minutes:e,t}){let[n,r]=Ca.useState(Date.now),[i,a]=Ca.useState(Date.now);Ca.useEffect(()=>{let e=setInterval(()=>r(Date.now()),1e3);return()=>clearInterval(e)},[]);let o=i+e*6e4,s=o-n,c=e=>new Date(e).toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"}),l=e=>new Date(Math.abs(e)).toISOString().slice(11,19);
const progress=Math.max(0,Math.min(1,(n-i)/(e*6e4)));
const hourglass=W.jsxs("svg",{className:"conductHourglass",viewBox:"0 0 48 72","aria-hidden":true,focusable:"false",children:[
 W.jsxs("defs",{children:[W.jsx("clipPath",{id:"ward-conduct-top-sand",children:W.jsx("path",{d:"M8 8H40C39 21 30 29 24 36C18 29 9 21 8 8Z"})}),W.jsx("clipPath",{id:"ward-conduct-bottom-sand",children:W.jsx("path",{d:"M24 36C30 43 39 51 40 64H8C9 51 18 43 24 36Z"})})]}),
 W.jsx("rect",{className:"conductSandTop",x:6,y:8+28*progress,width:36,height:28*(1-progress),clipPath:"url(#ward-conduct-top-sand)"}),
 W.jsx("rect",{className:"conductSandBottom",x:6,y:64-28*progress,width:36,height:28*progress,clipPath:"url(#ward-conduct-bottom-sand)"}),
 W.jsx("path",{className:"conductSandStream"+(s>0?" running":""),d:"M24 36V64"}),
 W.jsx("path",{className:"conductHourglassOutline",d:"M5 5H43M8 8C9 21 18 29 24 36C30 43 39 51 40 64M40 8C39 21 30 29 24 36C18 43 9 51 8 64M5 67H43"})
]});
const resetIcon=W.jsx("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:1.8,strokeLinecap:"round",strokeLinejoin:"round","aria-hidden":true,focusable:"false",children:W.jsx("path",{d:"M3 12a9 9 0 1 1 3 6.7M3 12V4m0 8h8"})});
return W.jsxs("div",{className:"timer conductTimer","data-timer-phase":s>=0?"remaining":"overtime",children:[
 W.jsxs("div",{className:"conductClock",role:"group","aria-label":"Current time and elapsed time",children:[W.jsx("b",{className:"conductClockTime",children:c(n)}),W.jsx("span",{className:"conductClockDot","aria-hidden":true,children:" · "}),W.jsx("span",{className:"conductElapsed",children:l(n-i)})]}),
 W.jsxs("button",{type:"button",className:"conductReset",onClick:()=>{let e=Date.now();a(e),r(e)},children:[resetIcon,t("Reset|Ulitin|Usba")]}),
 W.jsxs("div",{className:"conductRemaining",children:[hourglass,W.jsxs("div",{className:"conductRemainingValues",role:"timer","aria-live":"off",children:[W.jsx("div",{className:"conductRemainingLabel",children:t(s>=0?"Remaining|Natitira|Nahibilin":"Over time|Sobra|Sobra")}),W.jsx("div",{className:"conductCountdown",children:l(s)}),W.jsxs("div",{className:"conductEnd",children:[t("End|Tapos|Human")," ",c(o)]})]})]})
]})}