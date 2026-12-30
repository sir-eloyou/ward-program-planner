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
assert.equal(crypto.createHash("sha256").update(ridge).digest("hex"),"91c09e6b2ea1988732261e191cab2bc96290736d77b023078231248eb1582535","Approved complete canopy derivative changed");
assert.equal(ridge.length,265682);
console.log("Verified painted ridge transparent full-width artwork",ridge.length,"bytes");

// Embed the exact bundled open-source paper typography into native print HTML.
const {extraFaces,fileName}=require("./paper-typefaces.cjs");
const manifest=require("./extra-paper-font-manifest.json");
const paperFonts={WardLora:"lora.ttf",WardSans:"source-sans-regular.ttf",WardSemi:"source-sans-semibold.ttf",WardBold:"source-sans-bold.ttf",...Object.fromEntries(Object.keys(extraFaces).map(name=>[name,fileName(name)]))};
const printFonts=Object.fromEntries(Object.entries(paperFonts).map(([family,file])=>{const data=fs.readFileSync(file);assert(data.length>1000);if(extraFaces[family])assert.equal(crypto.createHash("sha256").update(data).digest("hex"),manifest[family].sha256);return [family,data.toString("base64")]}));
fs.writeFileSync("print-fonts.js","// Generated from the verified bundled open-source paper fonts.\nmodule.exports = "+JSON.stringify(printFonts)+";\n");
