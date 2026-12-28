const fs=require("node:fs"), crypto=require("node:crypto"), assert=require("node:assert/strict");
const image=fs.readFileSync("church-symbol.png");
assert.equal(crypto.createHash("sha256").update(image).digest("hex"),"f0d29b29c060f0fa8fbe509428a955652e6bdd4350588fe486b4bf9986c10e58","Original approved logo checksum changed");
assert.deepEqual(image.subarray(0,8),Buffer.from([137,80,78,71,13,10,26,10]));
// Android release-mode assets can resolve to drawable resource names such as
// 'churchsymbol', not FS-readable URLs. Generate this static module at build
// time so PDF/print uses the original exact bytes offline on any Android ABI.
fs.writeFileSync("print-logo.js","// Generated from the checksum-verified logo.\nmodule.exports = "+JSON.stringify(image.toString("base64"))+";\n");
console.log("Verified offline print logo",image.length,"bytes");

// Source art is unchanged; the approved full-width transparent derivative is pinned.
assert.equal(crypto.createHash("sha256").update(fs.readFileSync("valley.webp")).digest("hex"),"85987229695fa8daac2889a0e9a4048067c7eb4c247faa260353681f696c7633","Original chapel illustration changed");
const ridge=fs.readFileSync("valley-ridge.webp");
assert.equal(crypto.createHash("sha256").update(ridge).digest("hex"),"9de12df29efdaababd722d4b012400d9ee02ab3f7c56ea6e1318d5555ea889b7","Approved painted ridge derivative changed");
assert.equal(ridge.length,267052);
console.log("Verified painted ridge transparent full-width artwork",ridge.length,"bytes");
