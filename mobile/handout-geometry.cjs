"use strict";
const MAX_ZOOM=4;
function fit(page,canvas){if(!page||!canvas||![page.width,page.height,canvas.width,canvas.height].every(v=>Number.isFinite(v)&&v>0))return 0;return Math.min(canvas.width/page.width,canvas.height/page.height);}
const limit=(v,min,max)=>Math.min(max,Math.max(min,Number.isFinite(v)?v:0));
function clampPose(p,page,canvas){
 const zoom=limit(p.zoom,1,MAX_ZOOM),factor=fit(page,canvas);
 if(!factor)return {zoom:1,x:0,y:0};
 const x=Math.max(0,(page.width*factor*zoom-canvas.width)/2),y=Math.max(0,(page.height*factor*zoom-canvas.height)/2);
 return {zoom,x:x===0?0:limit(p.x,-x,x),y:y===0?0:limit(p.y,-y,y)};
}
function point(t){const x=t?.pageX??t?.locationX,y=t?.pageY??t?.locationY;return Number.isFinite(x)&&Number.isFinite(y)?{x,y}:null;}
function distance(a,b){return a&&b?Math.hypot(a.x-b.x,a.y-b.y):Infinity;}
const mid=(a,b)=>({x:(a.x+b.x)/2,y:(a.y+b.y)/2});
function doubleTap(a,b){return !!a&&!!b&&b.time>=a.time&&b.time-a.time<=330&&distance(a.point,b.point)<=26;}
module.exports={MAX_ZOOM,fit,clampPose,point,distance,mid,doubleTap};
