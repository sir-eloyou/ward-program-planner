// Narrow/short viewports keep their existing touch geometry. A tablet gets a
// bounded boost, not proportional blow-up; system font scale caps the boost
// to preserve readable labels and the 7-column calendar.
function tabletScale({width=390,height=844,fontScale=1}={}){
 if(width<700||height<560)return 1;
 const boost=Math.min(1.20,1.14+Math.max(0,width-768)/4200);
 return fontScale>1.25?Math.min(1.10,boost):boost;
}
const dp=(value,scale)=>Math.round(value*scale);
module.exports={tabletScale,dp};
