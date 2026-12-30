// Existing numeric IDs 0–2 and default remain unchanged. New choices are
// appended. These static face aliases are generated from verified OFL sources.
const labels=Object.freeze(["Classic Serif","Modern Sans","Editorial","Elegant Garamond","Classic Baskerville","Geometric Montserrat"]);
const types=[
 {title:"Lora",outer:"SourceSemibold",meta:"Source",metaBold:"SourceSemibold",body:"Source",bodyBold:"SourceBold"},
 {title:"SourceBold",outer:"Source",meta:"Source",metaBold:"SourceSemibold",body:"Source",bodyBold:"SourceBold"},
 {title:"Lora",outer:"Lora",meta:"Source",metaBold:"SourceSemibold",body:"Source",bodyBold:"SourceBold"},
 {title:"WardElegantSemibold",outer:"WardElegantMedium",meta:"Source",metaBold:"SourceSemibold",body:"Source",bodyBold:"SourceBold"},
 {title:"WardReadableBold",outer:"WardReadableRegular",meta:"WardReadableRegular",metaBold:"WardReadableBold",body:"WardReadableRegular",bodyBold:"WardReadableBold"},
 {title:"WardGeometricBold",outer:"WardGeometricMedium",meta:"WardGeometricRegular",metaBold:"WardGeometricBold",body:"WardGeometricRegular",bodyBold:"WardGeometricBold"},
];
const extraFaces={
 WardElegantMedium:{family:"WardElegant",weight:500},WardElegantSemibold:{family:"WardElegant",weight:600},
 WardReadableRegular:{family:"WardReadable",weight:400},WardReadableBold:{family:"WardReadable",weight:700},
 WardGeometricRegular:{family:"WardGeometric",weight:400},WardGeometricMedium:{family:"WardGeometric",weight:500},WardGeometricBold:{family:"WardGeometric",weight:700}
};
const fileName=alias=>"extra-"+alias.toLowerCase()+".ttf";
const typeface=id=>types[id]||types[0];
const extraFor=id=>id>=3&&id<=5?Object.keys(extraFaces).filter(n=>Object.values(typeface(id)).includes(n)):[];
function resolveBold(style){
 const weight=style.fontWeight==="bold"?700:Number(style.fontWeight||400),face=Object.values(types).find(t=>t.body===style.fontFamily&&t.body!=="Source");
 return face?{...style,fontFamily:weight>=700?face.bodyBold:face.body,fontWeight:"normal"}:style;
}
const printExtraCss=[
 'header.paper-type-3 .paper-church-line{font-family:WardElegant;font-weight:500}header.paper-type-3 .paper-church-line.line-2,header.paper-type-3 .paper-unit,header.paper-type-3 .paper-title{font-family:WardElegant;font-weight:600}article.paper-type-3 .paper-body{font-family:WardSans}article.paper-type-3 .paper-body b{font-family:WardBold;font-weight:normal}',
 'header.paper-type-4 .paper-church-line,header.paper-type-4 .paper-stake,header.paper-type-4 .paper-meta{font-family:WardReadable;font-weight:400}header.paper-type-4 .paper-church-line.line-2,header.paper-type-4 .paper-unit,header.paper-type-4 .paper-title{font-family:WardReadable;font-weight:700}article.paper-type-4 .paper-body{font-family:WardReadable;font-weight:400}article.paper-type-4 .paper-body b{font-family:WardReadable;font-weight:700}',
 'header.paper-type-5 .paper-church-line{font-family:WardGeometric;font-weight:500}header.paper-type-5 .paper-church-line.line-2,header.paper-type-5 .paper-unit,header.paper-type-5 .paper-title{font-family:WardGeometric;font-weight:700}header.paper-type-5 .paper-stake,header.paper-type-5 .paper-meta,article.paper-type-5 .paper-body{font-family:WardGeometric;font-weight:400}article.paper-type-5 .paper-body b{font-family:WardGeometric;font-weight:700}'
].join("");
module.exports={labels,typeface,extraFaces,fileName,extraFor,resolveBold,printExtraCss};
