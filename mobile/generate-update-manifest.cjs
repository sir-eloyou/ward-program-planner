// Generate the release manifest from the exact already-built and verified APK.
// The release workflow must upload this file alongside the exact APK/AAB/SHA256SUMS.
const fs=require("node:fs"),path=require("node:path"),{createHash}=require("node:crypto");
const u=require("./update-check.cjs"),notes=require("./update-notes.json");
(async()=>{
 const apk=path.resolve(process.argv[2]||"../out/"+u.APK_NAME);
 const out=path.resolve(process.argv[3]||path.join(path.dirname(apk),u.MANIFEST_NAME));
 if(path.basename(apk)!==u.APK_NAME)throw Error("Unexpected APK filename");
 const config=require("./app.json").expo;
 if(config.android.package!==u.PACKAGE||config.android.versionCode!==u.CURRENT.versionCode||config.version!==u.CURRENT.versionName)throw Error("Native app version/package mismatch");
 const localNotes=u.validInstalledNotes(notes,u.CURRENT);if(!localNotes)throw Error("Bundled installed release notes are missing/invalid for this version");
 const stat=fs.statSync(apk);if(!stat.isFile()||stat.size<=0||stat.size>512*1024*1024)throw Error("APK size outside approved bounds");
 const digest=createHash("sha256");for await(const chunk of fs.createReadStream(apk))digest.update(chunk);
 const manifest={schemaVersion:1,repository:u.REPO,package:u.PACKAGE,signerSha256:u.SIGNER,versionName:u.CURRENT.versionName,versionCode:u.CURRENT.versionCode,tag:u.CURRENT.tag,releaseUrl:u.releaseUrl(u.CURRENT.tag),notes:localNotes,apk:{fileName:u.APK_NAME,size:stat.size,sha256:digest.digest("hex"),url:u.urlFor(u.CURRENT.tag,u.APK_NAME)}};
 const previous={versionCode:0,tag:"v0.0.0-rn-preview.1"};
 // Current Android preview version codes are always positive; synthetic prior
 // version uses code 1 for pure validation. This generator does not publish.
 if(!u.validManifest(manifest,{...previous,versionCode:1}))throw Error("Generated update manifest failed strict validation");
 const text=JSON.stringify(manifest,null,2).replace(/[^\x00-\x7f]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";
 if(Buffer.byteLength(text)>4096)throw Error("Update manifest exceeds size limit");
 fs.writeFileSync(out,text);
 console.log("Generated verified release metadata:",out,manifest.versionName,manifest.versionCode,manifest.apk.sha256,manifest.apk.size);
})().catch(e=>{console.error(e.message);process.exitCode=1});
