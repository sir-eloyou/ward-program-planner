// Pure, deterministic hourglass drawn from the existing wall-clock countdown.
// No timer or animation loop here. Reduced motion / inactive app stops grains.
function hourglassSvg({remainingMs,durationMs,elapsedMs,motion,night}){
  const clamp=n=>Math.max(0,Math.min(1,n));
  const fraction=Number.isFinite(remainingMs)&&Number.isFinite(durationMs)&&durationMs>0?clamp(remainingMs/durationMs):0;
  const expired=remainingMs<=0;
  const tone=expired?(night?"#f4bd91":"#934a28"):(night?"#e9c588":"#9b6c2e");
  const topHeight=(17*fraction).toFixed(2),topY=(24-17*fraction).toFixed(2);
  const bottomHeight=(17*(1-fraction)).toFixed(2),bottomY=(45-17*(1-fraction)).toFixed(2);
  const tick=Math.max(0,Math.floor(Number(elapsedMs)||0)/1000);
  const phase=Math.floor(tick)%4, grainY=24+phase*2;
  const grain=motion&&!expired?'<circle cx="18" cy="'+grainY+'" r="1.15" fill="'+tone+'"/><circle cx="18" cy="'+(24+((phase+2)%4)*2)+'" r=".65" opacity=".55" fill="'+tone+'"/>':"";
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 50" fill="none"><defs><clipPath id="top"><path d="M7 5h22c0 8-5 14-11 19C12 19 7 13 7 5Z"/></clipPath><clipPath id="bottom"><path d="M7 45h22c0-8-5-14-11-19C12 31 7 37 7 45Z"/></clipPath></defs><g stroke="'+tone+'" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 3h28M4 47h28"/><path d="M7 5c0 8 5 14 11 20S29 37 29 45M29 5c0 8-5 14-11 20S7 37 7 45"/></g><rect x="7" y="'+topY+'" width="22" height="'+topHeight+'" fill="'+tone+'" opacity=".7" clip-path="url(#top)"/><rect x="7" y="'+bottomY+'" width="22" height="'+bottomHeight+'" fill="'+tone+'" opacity=".8" clip-path="url(#bottom)"/>'+grain+'</svg>';
}
module.exports={hourglassSvg};
