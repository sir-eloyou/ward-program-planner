// Single-file system Save As. Never request a writable Downloads tree.
async function saveDocument({native,uri,name,mime,onFailure}){
 if(!native||typeof native.save!=="function"){onFailure();return "fallback";}
 try{return await native.save(uri,name,mime)?"saved":"cancelled";}
 catch(error){if(error?.code==="E_BUSY")return "busy";onFailure();return "fallback";}
}
module.exports={saveDocument};
