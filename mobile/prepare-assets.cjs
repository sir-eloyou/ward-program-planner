const fs=require("node:fs"), crypto=require("node:crypto"), assert=require("node:assert/strict");
const image=fs.readFileSync("church-symbol.png");
assert.equal(crypto.createHash("sha256").update(image).digest("hex"),"f0d29b29c060f0fa8fbe509428a955652e6bdd4350588fe486b4bf9986c10e58","Original approved logo checksum changed");
assert.deepEqual(image.subarray(0,8),Buffer.from([137,80,78,71,13,10,26,10]));
// Android release-mode assets can resolve to drawable resource names such as
// 'churchsymbol', not FS-readable URLs. Generate this static module at build
// time so PDF/print uses the original exact bytes offline on any Android ABI.
fs.writeFileSync("print-logo.js","// Generated from the checksum-verified logo.\nmodule.exports = "+JSON.stringify(image.toString("base64"))+";\n");
console.log("Verified offline print logo",image.length,"bytes");
