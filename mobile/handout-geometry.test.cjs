const assert=require("node:assert/strict"),g=require("./handout-geometry.cjs");
for(const page of [{width:340,height:900},{width:600,height:800},{width:600,height:250}])for(const canvas of [{width:320,height:550},{width:700,height:380},{width:800,height:1024}]){
 const scale=g.fit(page,canvas);assert(scale>0&&page.width*scale<=canvas.width+1e-6&&page.height*scale<=canvas.height+1e-6);
 assert.deepEqual(g.clampPose({zoom:1,x:900,y:-900},page,canvas),{zoom:1,x:0,y:0});
 const z=g.clampPose({zoom:999,x:1e5,y:-1e5},page,canvas);assert.equal(z.zoom,4);
 assert(z.x<=Math.max(0,(page.width*scale*4-canvas.width)/2)&&-z.y<=Math.max(0,(page.height*scale*4-canvas.height)/2));
}
assert(g.doubleTap({time:0,point:{x:1,y:1}},{time:250,point:{x:4,y:3}}));
assert(!g.doubleTap({time:0,point:{x:1,y:1}},{time:500,point:{x:4,y:3}}));
assert(!g.doubleTap({time:0,point:{x:1,y:1}},{time:250,point:{x:60,y:3}}));
console.log("PASS full-handout fit/ratio without crop, bounded zoom and pan, large/tall/landscape geometry, double tap");
