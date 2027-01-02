const fs=require("node:fs"),path=require("node:path");
const {withDangerousMod,withMainApplication}=require("@expo/config-plugins");
module.exports=function withWardDocumentSaver(config){
 const pkg=config.android?.package;
 if(pkg!=="com.angelocaringal.wardplanner.nativepreview")throw Error("Unexpected Ward package");
 config=withMainApplication(config,c=>{
  if(c.modResults.language!=="kt")throw Error("Expected Kotlin MainApplication");
  let code=c.modResults.contents;
  if(!code.includes("add(WardDocumentSaverPackage())")){
   const token=/PackageList\(this\)\.packages\.apply\s*\{/;
   if(!token.test(code))throw Error("Could not register document saver");
   code=code.replace(token,m=>m+"\n              add(WardDocumentSaverPackage())");
  }
  c.modResults.contents=code;return c;
 });
 return withDangerousMod(config,["android",async c=>{
  const dir=path.join(c.modRequest.platformProjectRoot,"app","src","main","java",...pkg.split("."));
  fs.mkdirSync(dir,{recursive:true});
  const source=fs.readFileSync(path.join(__dirname,"..","native","WardDocumentSaver.kt"),"utf8").replace("__PACKAGE__",pkg);
  fs.writeFileSync(path.join(dir,"WardDocumentSaver.kt"),source);
  return c;
 }]);
};
