"use strict";
// Scoped picker palette: controls follow the current theme; thumbnail paper
// stays white in both themes. No global theme remapping within this subtree.
const paper={paper:"#ffffff",paperInk:"#173651",paperGold:"#91691f",paperBorder:"#65798a"};
const light=Object.freeze({...paper, summary:"#e7eff2",control:"#ffffff",text:"#173651",muted:"#435d71",controlBorder:"#7a90a2",selected:"#dceee8",selectedText:"#174f49",selectedBorder:"#286d74",tabSelected:"#195176",tabSelectedText:"#ffffff",pressed:"#dcecf3",selectedPressed:"#c8e4db",tabPressed:"#163e5a",solid:"#173f60",solidText:"#ffffff",solidPressed:"#102f4b",disabled:"#e1e8ed",disabledText:"#526373",link:"#195176"});
const dark=Object.freeze({...paper, summary:"#263e52",control:"#253a4e",text:"#eff4fb",muted:"#c0d2e1",controlBorder:"#85a0b6",selected:"#254c48",selectedText:"#d2fff1",selectedBorder:"#83c6b7",tabSelected:"#325f82",tabSelectedText:"#ffffff",pressed:"#304d63",selectedPressed:"#305b55",tabPressed:"#254865",solid:"#275f85",solidText:"#ffffff",solidPressed:"#1e4e6d",disabled:"#304355",disabledText:"#c0d2e1",link:"#b8dcff"});
module.exports={palette:night=>night?dark:light};
