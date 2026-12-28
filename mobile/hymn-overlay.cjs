// Pure geometry, using measured screen-space rectangles and keyboard top.
// Keep result bounds inside the visible root; never intercept a system bar.
module.exports=function placement(root,anchor,keyboardTop){
 const {x:rx,y:ry,width:rw,height:rh}=root;
 const {x,y,width:w,height:h}=anchor;
 if(![rx,ry,rw,rh,x,y,w,h].every(Number.isFinite)||rw<=0||rh<=0||w<=0||h<=0)return null;
 const bottom=Math.min(ry+rh,Number.isFinite(keyboardTop)?keyboardTop:ry+rh);
 if(y<ry||y+h>bottom||x<rx||x+w>rx+rw)return null;
 const below=Math.max(0,bottom-y-h-5),above=Math.max(0,y-ry-5);
 const up=below<220&&above>below;
 const height=Math.min(240,up?above:below);
 if(height<64)return null;
 return {left:x-rx,top:(up?y-height-5:y+h+5)-ry,width:w,height,above:up};
};
