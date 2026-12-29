package __PACKAGE__

import android.content.Intent
import android.content.ComponentName
import android.content.pm.ApplicationInfo
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.StatFs
import android.os.SystemClock
import android.provider.Settings
import androidx.core.content.FileProvider
import com.facebook.react.ReactPackage
import com.facebook.react.bridge.Arguments
import com.facebook.react.bridge.NativeModule
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod
import com.facebook.react.bridge.ReadableMap
import com.facebook.react.modules.core.DeviceEventManagerModule
import com.facebook.react.uimanager.ViewManager
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.net.URL
import java.security.MessageDigest
import java.util.Locale
import java.util.UUID
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean
import javax.net.ssl.HttpsURLConnection

class WardUpdateFileProvider : FileProvider()
class WardUpdateInstallerPackage : ReactPackage {
    override fun createNativeModules(reactContext: ReactApplicationContext): List<NativeModule> =
        listOf(WardUpdateInstaller(reactContext))
    override fun createViewManagers(reactContext: ReactApplicationContext): List<ViewManager<*, *>> = emptyList()
}

class WardUpdateInstaller(private val context: ReactApplicationContext) : ReactContextBaseJavaModule(context) {
    companion object {
        private const val REPO = "sir-eloyou/ward-program-planner"
        private const val PACKAGE_ID = "com.angelocaringal.wardplanner.nativepreview"
        private const val SIGNER = "fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c"
        private const val APK = "Ward-Planner-React-Native.apk"
        private const val MAX_APK = 512L * 1024L * 1024L
        private const val RESERVE = 24L * 1024L * 1024L
        private const val MAX_MS = 10L * 60L * 1000L
        private val SHA = Regex("^[0-9a-f]{64}$")
        private val TAG = Regex("^v(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})-rn-preview\\.([1-9][0-9]{0,5})$")
        private val VERSION = Regex("^(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})$")
        private val HOSTS = setOf("github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com", "github-releases.githubusercontent.com")
    }
    private data class Offer(val tag: String, val versionName: String, val versionCode: Long, val url: String, val size: Long, val sha: String)
    private data class Staged(val offer: Offer, val file: File)
    private class UpdateFailure(val code: String, message: String) : Exception(message)
    private val executor = Executors.newSingleThreadExecutor()
    private val busy = AtomicBoolean(false)
    private val cancelled = AtomicBoolean(false)
    private val main = Handler(Looper.getMainLooper())
    @Volatile private var connection: HttpsURLConnection? = null
    @Volatile private var staged: Staged? = null
    private val cache: File get() = File(context.cacheDir, "ward-updates")

    override fun getName() = "WardUpdateInstaller"
    @ReactMethod fun addListener(eventName: String) { /* RN NativeEventEmitter contract */ }
    @ReactMethod fun removeListeners(count: Int) { /* RN NativeEventEmitter contract */ }

    private fun reject(code: String, message: String): Nothing = throw UpdateFailure(code, message)
    private fun hex(bytes: ByteArray) = bytes.joinToString("") { "%02x".format(Locale.US, it.toInt() and 255) }
    private fun sha(bytes: ByteArray) = hex(MessageDigest.getInstance("SHA-256").digest(bytes))
    @Suppress("DEPRECATION")
    private fun code(info: PackageInfo): Long = if (Build.VERSION.SDK_INT >= 28) info.longVersionCode else info.versionCode.toLong()
    @Suppress("DEPRECATION")
    private fun signers(info: PackageInfo): List<String> =
        if (Build.VERSION.SDK_INT >= 28) {
            (info.signingInfo?.apkContentsSigners ?: emptyArray()).map { sha(it.toByteArray()) }
        } else {
            (info.signatures ?: emptyArray()).map { sha(it.toByteArray()) }
        }
    @Suppress("DEPRECATION")
    private fun packageFlags(): Int = if (Build.VERSION.SDK_INT >= 28) PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
    @Suppress("DEPRECATION")
    private fun archiveFlags(): Int = if (Build.VERSION.SDK_INT >= 28)
        PackageManager.GET_SIGNING_CERTIFICATES or PackageManager.GET_SIGNATURES
    else PackageManager.GET_SIGNATURES
    @Suppress("DEPRECATION")
    private fun installedInfo(): PackageInfo {
        if (context.packageName != PACKAGE_ID) reject("E_INTEGRITY", "Unexpected installed package")
        val current = context.packageManager.getPackageInfo(PACKAGE_ID, packageFlags())
        android.util.Log.i("WardUpdateDiag", "installed identity=${current.packageName == PACKAGE_ID}, signer=${signers(current) == listOf(SIGNER)}, versionCode=${code(current)}")
        if (signers(current) != listOf(SIGNER)) reject("E_INTEGRITY", "Installed signing certificate is unexpected")
        return current
    }
    private fun versionCompare(a: String, b: String): Int {
        val x = VERSION.matchEntire(a)?.groupValues?.drop(1)?.map { it.toInt() } ?: reject("E_INTEGRITY", "Invalid version")
        val y = VERSION.matchEntire(b)?.groupValues?.drop(1)?.map { it.toInt() } ?: reject("E_INTEGRITY", "Invalid installed version")
        for (i in 0..2) if (x[i] != y[i]) return x[i].compareTo(y[i])
        return 0
    }
    private fun parse(map: ReadableMap): Offer {
        if (map.getString("repository") != REPO || map.getString("package") != PACKAGE_ID ||
            map.getString("signerSha256") != SIGNER) reject("E_INTEGRITY", "Unexpected update identity")
        val tag = map.getString("tag") ?: reject("E_INTEGRITY", "Missing update tag")
        val match = TAG.matchEntire(tag) ?: reject("E_INTEGRITY", "Invalid release tag")
        val version = map.getString("versionName") ?: reject("E_INTEGRITY", "Missing version")
        if (version != match.groupValues.slice(1..3).joinToString(".")) reject("E_INTEGRITY", "Version mismatch")
        val number = map.getDouble("versionCode")
        if (!number.isFinite() || number % 1.0 != 0.0 || number <= 0 || number > 2100000000.0)
            reject("E_INTEGRITY", "Invalid version code")
        val apk = map.getMap("apk") ?: reject("E_INTEGRITY", "Missing APK")
        val url = apk.getString("url") ?: reject("E_INTEGRITY", "Missing download URL")
        if (apk.getString("fileName") != APK || url != "https://github.com/$REPO/releases/download/$tag/$APK")
            reject("E_INTEGRITY", "Not the approved APK URL")
        val size = apk.getDouble("size")
        val digest = apk.getString("sha256") ?: ""
        if (!size.isFinite() || size % 1.0 != 0.0 || size <= 0 || size > MAX_APK.toDouble() || !SHA.matches(digest))
            reject("E_INTEGRITY", "Invalid APK size or digest")
        val offer = Offer(tag, version, number.toLong(), url, size.toLong(), digest)
        validateNewer(offer)
        return offer
    }
    private fun validateNewer(offer: Offer) {
        val current = installedInfo()
        if (offer.versionCode <= code(current) || versionCompare(offer.versionName, current.versionName ?: "") < 0)
            reject("E_INTEGRITY", "Update must be newer than installed app")
    }
    private fun checkCancelled(start: Long) {
        if (cancelled.get()) reject("E_CANCELLED", "Download cancelled")
        if (SystemClock.elapsedRealtime() - start > MAX_MS) reject("E_NETWORK", "Download timed out")
    }
    private fun emit(stage: String, received: Long, total: Long) {
        android.util.Log.i("WardUpdateDiag", "stage=$stage received=$received total=$total")
        try {
            val params = Arguments.createMap().apply {
                putString("stage", stage); putDouble("receivedBytes", received.toDouble()); putDouble("totalBytes", total.toDouble())
            }
            context.getJSModule(DeviceEventManagerModule.RCTDeviceEventEmitter::class.java).emit("WardUpdateProgress", params)
        } catch (_: Exception) { /* Progress feedback is best effort. */ }
    }
    private fun clearCache() {
        cache.mkdirs()
        cache.listFiles()?.filter { it.isFile && (it.name.endsWith(".part") || it.name.endsWith(".apk")) }?.forEach { it.delete() }
    }
    private fun hasEnoughSpace(available: Long, size: Long): Boolean = size in 1L..MAX_APK && available >= size + RESERVE
    private fun ensureSpace(size: Long) {
        if (!cache.exists() && !cache.mkdirs()) reject("E_STORAGE", "Could not create update cache")
        if (!hasEnoughSpace(StatFs(cache.absolutePath).availableBytes,size)) reject("E_STORAGE", "Not enough private cache space")
    }
    private fun approvedUrl(url: URL): Boolean =
        url.protocol == "https" && HOSTS.contains(url.host.lowercase(Locale.US)) && (url.port == -1 || url.port == 443) && url.userInfo == null && url.ref == null
    private fun open(urlString: String, start: Long): HttpsURLConnection {
        var url = URL(urlString)
        repeat(6) {
            checkCancelled(start)
            if (!approvedUrl(url)) reject("E_INTEGRITY", "Unapproved download redirect")
            val conn = url.openConnection() as? HttpsURLConnection ?: reject("E_INTEGRITY", "HTTPS is required")
            connection = conn
            conn.instanceFollowRedirects = false
            conn.connectTimeout = 15000
            conn.readTimeout = 30000
            conn.useCaches = false
            conn.setRequestProperty("Accept", "application/octet-stream")
            conn.setRequestProperty("Accept-Encoding", "identity")
            conn.setRequestProperty("User-Agent", "WardPlanner-Android-Preview/1")
            val status = conn.responseCode
            if (status == 200) return conn
            val location = conn.getHeaderField("Location")
            conn.disconnect(); connection = null
            if (status in listOf(301, 302, 303, 307, 308) && !location.isNullOrBlank()) {
                url = URL(url, location)
            } else {
                reject("E_NETWORK", "Official download unavailable")
            }
        }
        reject("E_INTEGRITY", "Too many download redirects")
    }
    @Suppress("DEPRECATION")
    private fun verifyArchive(file: File, offer: Offer, rehash: Boolean = false) {
        validateNewer(offer)
        if (file.parentFile?.canonicalFile != cache.canonicalFile || !file.isFile || file.length() != offer.size)
            reject("E_INTEGRITY", "APK length or location mismatch")
        if (rehash) {
            val digest = MessageDigest.getInstance("SHA-256")
            FileInputStream(file).use { input ->
                val buf = ByteArray(64 * 1024)
                while (true) {
                    val len = input.read(buf)
                    if (len < 0) break
                    digest.update(buf, 0, len)
                }
            }
            if (hex(digest.digest()) != offer.sha) reject("E_INTEGRITY", "APK checksum mismatch")
        }
        val parsed = context.packageManager.getPackageArchiveInfo(file.absolutePath, archiveFlags())
        android.util.Log.i("WardUpdateDiag", "modern archive parsed=${parsed != null}, identity=${parsed?.packageName == PACKAGE_ID}, version=${parsed?.let { code(it) == offer.versionCode && it.versionName == offer.versionName }}, signer=${parsed?.let { signers(it) == listOf(SIGNER) }}")
        if (parsed == null || parsed.packageName != PACKAGE_ID || code(parsed) != offer.versionCode || parsed.versionName != offer.versionName || signers(parsed) != listOf(SIGNER)) {
            try {
                val legacy = context.packageManager.getPackageArchiveInfo(file.absolutePath, PackageManager.GET_SIGNATURES)
                val legacyMatch = legacy?.signatures?.map { sha(it.toByteArray()) } == listOf(SIGNER)
                android.util.Log.i("WardUpdateDiag", "diagnostic-only legacy archive parsed=${legacy != null}, identity=${legacy?.packageName == PACKAGE_ID}, version=${legacy?.let { code(it) == offer.versionCode && it.versionName == offer.versionName }}, signer=$legacyMatch; NOT used for acceptance")
            } catch (e: Exception) { android.util.Log.i("WardUpdateDiag", "legacy diagnostic unavailable ${e.javaClass.simpleName}") }
        }
        val info = parsed ?: reject("E_INTEGRITY", "APK package could not be verified")
        if (info.packageName != PACKAGE_ID || code(info) != offer.versionCode ||
            info.versionName != offer.versionName || signers(info) != listOf(SIGNER))
            reject("E_INTEGRITY", "APK package, version or signer mismatch")
    }
    private fun fail(promise: Promise, error: Throwable) {
        if (error is UpdateFailure) android.util.Log.w("WardUpdateDiag", "REJECTION ${error.code}: ${error.message}")
        else android.util.Log.w("WardUpdateDiag", "REJECTION unexpected ${error.javaClass.simpleName}")
        if (cancelled.get() || error is UpdateFailure && error.code == "E_CANCELLED") promise.reject("E_CANCELLED", "Download cancelled")
        else if (error is UpdateFailure) promise.reject(error.code, error.message)
        else if (error.message?.contains("ENOSPC",ignoreCase=true)==true || error.message?.contains("No space left",ignoreCase=true)==true) promise.reject("E_STORAGE","Not enough private cache space")
        else promise.reject("E_NETWORK", "Update download or installer failed")
    }
    @ReactMethod
    fun download(map: ReadableMap, promise: Promise) {
        if (!busy.compareAndSet(false, true)) { promise.reject("E_BUSY", "An update is already running"); return }
        cancelled.set(false)
        executor.execute {
            var part: File? = null
            var finalFile: File? = null
            try {
                val offer = parse(map)
                android.util.Log.i("WardUpdateDiag", "offer accepted versionCode=${offer.versionCode} expectedBytes=${offer.size}")
                clearCache(); staged = null
                ensureSpace(offer.size)
                val start = SystemClock.elapsedRealtime()
                val temp = File(cache, UUID.randomUUID().toString() + ".part"); part = temp
                val target = File(cache, "ward-update-" + offer.versionCode + ".apk"); finalFile = target
                val conn = open(offer.url, start)
                val length = conn.contentLengthLong
                if (length >= 0 && length != offer.size) reject("E_INTEGRITY", "Unexpected APK length")
                val encoding = conn.contentEncoding
                if (encoding != null && !encoding.equals("identity", ignoreCase = true)) reject("E_INTEGRITY", "Unexpected download encoding")
                val digest = MessageDigest.getInstance("SHA-256")
                var received = 0L; var last = 0L
                emit("downloading", 0, offer.size)
                conn.inputStream.use { input ->
                    FileOutputStream(temp).use { output ->
                        val buffer = ByteArray(64 * 1024)
                        while (true) {
                            checkCancelled(start)
                            val n = input.read(buffer)
                            if (n < 0) break
                            if (n == 0) continue
                            received += n.toLong()
                            if (received > offer.size) reject("E_INTEGRITY", "APK exceeded verified size")
                            digest.update(buffer, 0, n); output.write(buffer, 0, n)
                            val now = SystemClock.elapsedRealtime()
                            if (now - last >= 200) { emit("downloading", received, offer.size); last = now }
                        }
                        output.fd.sync()
                    }
                }
                checkCancelled(start)
                val digestMatches = hex(digest.digest()) == offer.sha
                android.util.Log.i("WardUpdateDiag", "stream length=$received expected=${offer.size} shaMatches=$digestMatches")
                if (received != offer.size || !digestMatches) reject("E_INTEGRITY", "APK checksum or length mismatch")
                emit("verifying", received, offer.size)
                if (!temp.renameTo(target)) reject("E_STORAGE", "Could not stage verified APK")
                part = null
                verifyArchive(target, offer)
                staged = Staged(offer, target)
                finalFile = null
                emit("ready", received, offer.size)
                busy.set(false)
                promise.resolve("ready")
            } catch (e: Throwable) {
                staged = null
                fail(promise, e)
            } finally {
                connection?.disconnect(); connection = null
                part?.delete(); finalFile?.delete()
                busy.set(false)
            }
        }
    }
    @ReactMethod
    fun cancel(promise: Promise) {
        cancelled.set(true); connection?.disconnect()
        promise.resolve(true)
    }
    @ReactMethod
    fun discard(promise: Promise) {
        if (busy.get()) { cancelled.set(true); connection?.disconnect(); promise.resolve(true); return }
        staged?.file?.delete(); staged = null; promise.resolve(true)
    }
    @ReactMethod
    fun requestInstall(promise: Promise) {
        if (!busy.compareAndSet(false, true)) { promise.reject("E_BUSY", "An update is already running"); return }
        cancelled.set(false)
        executor.execute {
            try {
                val ready = staged ?: reject("E_INTEGRITY", "No verified APK is staged")
                verifyArchive(ready.file, ready.offer, true)
                if (Build.VERSION.SDK_INT >= 26 && !context.packageManager.canRequestPackageInstalls()) {
                    busy.set(false); promise.resolve("permission-required"); return@execute
                }
                val uri = FileProvider.getUriForFile(context, context.packageName + ".ward-updates", ready.file)
                // Standard Android installer; no bypass, install flags, auto acceptance, or elevated permission.
                val intent = Intent(Intent.ACTION_INSTALL_PACKAGE).apply {
                    setDataAndType(uri, "application/vnd.android.package-archive")
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
                    clipData = android.content.ClipData.newRawUri("Ward Planner verified update", uri)
                }
                @Suppress("DEPRECATION")
                val handler = context.packageManager.resolveActivity(intent, PackageManager.MATCH_DEFAULT_ONLY)?.activityInfo
                val flags = handler?.applicationInfo?.flags ?: 0
                if (handler==null || (flags and (ApplicationInfo.FLAG_SYSTEM or ApplicationInfo.FLAG_UPDATED_SYSTEM_APP))==0)
                    reject("E_INSTALLER","Android system package installer unavailable")
                intent.component = ComponentName(handler.packageName,handler.name)
                main.post {
                    try { context.startActivity(intent); promise.resolve("installer-opened") }
                    catch (_: Exception) { promise.reject("E_INSTALLER", "Android installer is unavailable") }
                    finally { busy.set(false) }
                }
            } catch (e: Throwable) {
                if (e is UpdateFailure && e.code == "E_INTEGRITY") { staged?.file?.delete(); staged = null }
                busy.set(false); fail(promise,e)
            }
        }
    }
    @ReactMethod
    fun openInstallPermission(promise: Promise) {
        if (Build.VERSION.SDK_INT < 26 || staged == null) { promise.reject("E_INSTALLER","No verified update is ready"); return }
        // Called only by the user's explicit Allow installation button.
        main.post {
            try {
                val intent = Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + context.packageName))
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); context.startActivity(intent); promise.resolve(true)
            } catch (_: Exception) { promise.reject("E_INSTALLER", "Android installation settings unavailable") }
        }
    }
    override fun invalidate() {
        cancelled.set(true); connection?.disconnect(); executor.shutdownNow(); super.invalidate()
    }
}
