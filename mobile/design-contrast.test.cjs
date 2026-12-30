"use strict";
const assert=require("node:assert/strict"),{palette}=require("./design-contrast.cjs"),{contrast}=require("./appearance.cjs");
for(const night of [false,true]){
 const p=palette(night);const normal=[[p.text,p.summary],[p.muted,p.summary],[p.text,p.control],[p.selectedText,p.selected],[p.text,p.control],[p.tabSelectedText,p.tabSelected],[p.muted,night?"#1f3145":"#ffffff"],[p.link,night?"#1f3145":"#ffffff"],[p.paperInk,p.paper],[p.text,p.pressed],[p.selectedText,p.selectedPressed],[p.tabSelectedText,p.tabPressed],[p.solidText,p.solid],[p.solidText,p.solidPressed],[p.disabledText,p.disabled]];
 for(const [fg,bg] of normal)assert(contrast(fg,bg)>=4.5,JSON.stringify({night,fg,bg,ratio:contrast(fg,bg)}));
 for(const [fg,bg] of [[p.paperGold,p.paper],[p.paperBorder,p.paper],[p.controlBorder,p.control],[p.selectedBorder,p.selected]])assert(contrast(fg,bg)>=3,JSON.stringify({night,fg,bg,ratio:contrast(fg,bg)}));
 console.log(night?"Dark picker":"Light picker","all readable WCAG contrast pairs");
}
