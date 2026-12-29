const assert=require('node:assert/strict'),{tabletScale,dp}=require('./responsive-scale.cjs');
for(const [width,height,fontScale] of [[320,740,1],[390,844,1],[844,390,1],[390,844,1.4]])assert.equal(tabletScale({width,height,fontScale}),1);
for(const [width,height,fontScale] of [[768,1024,1],[1024,768,1],[768,1024,1.3],[1366,900,1]]){let s=tabletScale({width,height,fontScale});assert(s>1&&s<=1.20);assert(dp(48,s)>=53);assert(dp(60,s)>=66);}
assert(tabletScale({width:1024,height:768})>=tabletScale({width:768,height:1024}));
console.log('PASS bounded 8-inch tablet portrait/landscape and accessibility scaling; phone geometry unchanged');
