// The native verifier's fixed rejection messages map to safe support codes.
// Never display arbitrary exception text, URLs, local paths or device data.
const codes=Object.freeze({
 "Unexpected installed package":"I1","Installed signing certificate is unexpected":"I1",
 "Unexpected update identity":"I2","Missing update tag":"I2","Invalid release tag":"I2","Missing version":"I2","Missing APK":"I2","Missing download URL":"I2","Not the approved APK URL":"I2","Invalid APK size or digest":"I2",
 "Invalid version":"I3","Invalid installed version":"I3","Version mismatch":"I3","Invalid version code":"I3","Update must be newer than installed app":"I3",
 "Unapproved download redirect":"I4","HTTPS is required":"I4","Too many download redirects":"I4",
 "Unexpected APK length":"I5","Unexpected download encoding":"I5","APK exceeded verified size":"I5","APK checksum or length mismatch":"I5","APK checksum mismatch":"I5",
 "APK package could not be verified":"I6","APK package, version or signer mismatch":"I6",
 "APK length or location mismatch":"I7","No verified APK is staged":"I7"
});
function reason(error){if(error?.code!=="E_INTEGRITY")return null;return codes[String(error.message||"")]||"I0";}
module.exports={reason};
