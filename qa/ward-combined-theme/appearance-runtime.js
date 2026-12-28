/* Device-local appearance preference; independent of saved programs/backups. */
(function(){
 const key="ward-appearance-v1", modes=["light","dark","system"];
 const media=window.matchMedia("(prefers-color-scheme: dark)");
 let pref="system";
 try{const stored=localStorage.getItem(key);if(modes.includes(stored))pref=stored}catch{}
 const resolved=()=>pref==="system"?(media.matches?"dark":"light"):pref;
 function apply(){const mode=resolved();document.documentElement.dataset.wardTheme=mode;document.documentElement.dataset.wardThemePreference=pref;window.dispatchEvent(new CustomEvent("wardappearancechange",{detail:{preference:pref,resolved:mode}}))}
 function set(next){if(!modes.includes(next))return;pref=next;try{localStorage.setItem(key,pref)}catch{}apply()}
 function mediaChanged(){if(pref==="system")apply()}
 if(media.addEventListener)media.addEventListener("change",mediaChanged);else if(media.addListener)media.addListener(mediaChanged);
 window.addEventListener("storage",e=>{if(e.key===key||e.key===null){pref=modes.includes(e.newValue)?e.newValue:"system";apply()}});
 window.wardAppearance=Object.freeze({get:()=>pref,resolved,set});
 apply();
})();