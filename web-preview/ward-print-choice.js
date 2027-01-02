// An explicit PDF path also works when window.print() is unavailable in a mobile webview.
window.wardPrintChoice=function(generate,print,labels){
 const existing=document.getElementById("ward-print-choice");if(existing)existing.remove();
 const d=document.createElement("dialog");d.id="ward-print-choice";d.setAttribute("aria-labelledby","ward-print-title");
 const el=(tag,text)=>{const n=document.createElement(tag);if(text)n.textContent=text;return n};
 const title=el("h2",labels[0]);title.id="ward-print-title";d.append(title);
 const note=el("p",labels[1]);d.append(note);
 const actions=el("div");actions.className="ward-print-actions";d.append(actions);
 const download=el("a",labels[2]);download.className="primary";download.hidden=true;
 const open=el("a",labels[3]);open.target="_blank";open.rel="noopener";open.hidden=true;
 const native=el("button",labels[4]);native.type="button";native.onclick=()=>{d.close();print()};
 const close=el("button",labels[5]);close.type="button";close.onclick=()=>d.close();
 actions.append(download,open,native,close);
 const status=el("p",labels[6]);status.setAttribute("role","status");d.append(status);
 let url,active=true;
 d.addEventListener("close",()=>{active=false;if(url)URL.revokeObjectURL(url);d.remove()},{once:true});
 document.body.append(d);d.showModal();
 Promise.resolve().then(generate).then(file=>{
  if(!active)return;url=URL.createObjectURL(file);download.href=url;download.download=file.name||"program.pdf";open.href=url;
  download.hidden=false;open.hidden=false;status.textContent="";
 }).catch(()=>{if(active)status.textContent=labels[7]});
};
window.wardPrintLabels=function(translate){
 return [
  "Print or save PDF|I-print o i-save ang PDF|I-print o i-save ang PDF|I-print o i-save an PDF",
  "If the print dialog does not open, download the PDF and print it from your PDF viewer. Half-sheet PDFs contain one copy per page.|Kung hindi bumukas ang print dialog, i-download ang PDF at i-print sa PDF viewer. Isang kopya bawat pahina ang half-sheet PDF.|Kon dili moabli ang print dialog, i-download ang PDF ug i-print sa PDF viewer. Usa ka kopya matag panid ang half-sheet PDF.|Kun dai bumukas an print dialog, i-download an PDF.",
  "Download PDF|I-download ang PDF|I-download ang PDF|I-download an PDF",
  "Open PDF|Buksan ang PDF|Ablihi ang PDF|Buksan an PDF",
  "Browser print|Print sa browser|Print sa browser|Print sa browser",
  "Close|Isara|Sirad-i|Isara",
  "Preparing PDF…|Inihahanda ang PDF…|Giandam ang PDF…|Inihihimodan an PDF…",
  "PDF could not be prepared. Try browser print or retry.|Hindi maihanda ang PDF. Subukan ang browser print o ulitin.|Dili maandam ang PDF. Sulayi ang browser print o usba.|Dai maihanda an PDF."
 ].map(translate);
};
