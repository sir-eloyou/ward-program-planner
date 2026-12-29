"use strict";
// Metadata only. URLs come from the official language-specific table of contents,
// matched against the user's existing catalogue by hymn number and title.
const data=require("./hymn-links.json"),bikol=require("./bikol-hymn-manifest.json");
const langs=["eng","tgl","ceb"],origin="https://www.churchofjesuschrist.org/study/";
const token=s=>String(s||"").normalize("NFC").trim().toLowerCase().replace(/\s+/g," ");
function exactUrl(lang,entry){
 const path=entry&&data.bookCodes[entry[0]];
 return path&&/^[a-z0-9-]+$/.test(entry[1])?origin+path+"/"+entry[1]+"?lang="+lang:null;
}
function regularHref(index,number,title,catalogue){
 const lang=langs[index],n=String(number||"");
 if(!lang||!/^\d{1,4}$/.test(n)||!title||!Array.isArray(catalogue))return null;
 const m=catalogue.find(row=>row[index]?.[0]===n&&token(row[index][1])===token(title));
 return m?exactUrl(lang,data.links[lang]?.[n]):null;
}
const urls=new Set();
for(const lang of langs)for(const entry of Object.values(data.links[lang]))urls.add(exactUrl(lang,entry));
for(const entry of bikol.entries)if(/^https:\/\/www\.churchofjesuschrist\.org\/study\/manual\/hymns-and-childrens-songs\/[a-z0-9-]+\?lang=bik$/.test(entry.source))urls.add(entry.source);
const isOfficial=url=>typeof url==="string"&&urls.has(url);
module.exports={regularHref,isOfficial};
