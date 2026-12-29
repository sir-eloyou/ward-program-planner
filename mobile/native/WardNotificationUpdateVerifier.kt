package __PACKAGE__

import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.URL
import java.security.MessageDigest
import java.util.Locale
import javax.net.ssl.HttpsURLConnection

/**
 * Read-only periodic counterpart to mobile/update-check.cjs.
 * No APK download or installation, identifiers, credentials or analytics.
 * The existing app updater independently verifies the offer when opened.
 */
internal object WardNotificationUpdateVerifier {
    private const val REPO = "sir-eloyou/ward-program-planner"
    private const val PACKAGE = "com.angelocaringal.wardplanner.nativepreview"
    private const val SIGNER = "fac61745dc0903786fb9ede62a962b399f7348f0bb6f899b8332667591033b9c"
    private const val APK = "Ward-Planner-React-Native.apk"
    private const val MANIFEST = "ward-planner-update.json"
    private const val API = "https://api.github.com/repos/$REPO/releases?per_page=15"
    private const val MAX_JSON = 512 * 1024
    private const val MAX_MANIFEST = 4096
    private const val MAX_APK = 512L * 1024L * 1024L
    private val SHA = Regex("^[0-9a-f]{64}$")
    private val TAG = Regex("^v(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})-rn-preview\\.([1-9][0-9]{0,5})$")
    private val HOSTS = setOf("api.github.com","github.com","release-assets.githubusercontent.com","objects.githubusercontent.com","github-releases.githubusercontent.com")
    private val INVALID_NOTE = Regex("[<>\\u0000-\\u001f\\u007f]|https?:|www\\.|javascript:|://|\\]\\(", RegexOption.IGNORE_CASE)
    data class Offer(val version: String, val code: Long)
    private data class Asset(val url: String, val size: Long, val sha: String)
    private fun parseTag(tag: String): List<Int>? = if (tag.length <= 64) TAG.matchEntire(tag)?.groupValues?.drop(1)?.map { it.toInt() } else null
    private fun compare(a: List<Int>, b: List<Int>): Int {
        for (i in 0 until minOf(a.size, b.size)) if (a[i] != b[i]) return a[i].compareTo(b[i])
        return a.size.compareTo(b.size)
    }
    private fun hex(bytes: ByteArray) = bytes.joinToString("") { "%02x".format(Locale.US, it.toInt() and 255) }
    private fun sha(bytes: ByteArray) = hex(MessageDigest.getInstance("SHA-256").digest(bytes))
    private fun integer(o: JSONObject, key: String, min: Long, max: Long): Long? {
        val v = (o.opt(key) as? Number)?.toDouble() ?: return null
        return if (v.isFinite() && v % 1.0 == 0.0 && v >= min && v <= max) v.toLong() else null
    }
    @Suppress("DEPRECATION")
    private fun installed(c: Context): Pair<String, Long>? {
        if (c.packageName != PACKAGE) return null
        val flags = if (Build.VERSION.SDK_INT >= 28) PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
        val p = c.packageManager.getPackageInfo(PACKAGE, flags)
        val signers = if (Build.VERSION.SDK_INT >= 28) p.signingInfo?.apkContentsSigners ?: emptyArray() else p.signatures ?: emptyArray()
        if (signers.map { sha(it.toByteArray()) } != listOf(SIGNER)) return null
        val v = p.versionName ?: return null
        val code = if (Build.VERSION.SDK_INT >= 28) p.longVersionCode else p.versionCode.toLong()
        if (code !in 1L..2_100_000_000L || parseTag("v"+v+"-rn-preview.1") == null) return null
        return v to code
    }
    @Suppress("DEPRECATION")
    fun installedCode(c: Context): Long = try {
        val p = c.packageManager.getPackageInfo(c.packageName, 0)
        if (Build.VERSION.SDK_INT >= 28) p.longVersionCode else p.versionCode.toLong()
    } catch (_: Exception) { Long.MAX_VALUE }
    fun isNewerInstalled(c: Context, name: String, code: Long): Boolean {
        // Foreground JS independently validates exact metadata; reject malformed or
        // non-newer version names/codes here, without granting installer authority.
        val current = try { installed(c) } catch (_: Exception) { null } ?: return false
        val offered = parseTag("v"+name+"-rn-preview.1") ?: return false
        val previous = parseTag("v"+current.first+"-rn-preview.1") ?: return false
        return code in 1L..2_100_000_000L && code > current.second && compare(offered, previous) >= 0
    }
    private fun releaseUrl(tag: String) = "https://github.com/$REPO/releases/tag/$tag"
    private fun assetUrl(tag: String, name: String) = "https://github.com/$REPO/releases/download/$tag/$name"
    private fun rows(a: JSONArray?): List<JSONObject> =
        if (a == null) emptyList() else (0 until a.length()).mapNotNull { a.optJSONObject(it) }
    private fun asset(release: JSONObject, tag: String, name: String, limit: Long): Asset? {
        val entries = release.optJSONArray("assets") ?: return null
        if (entries.length() > 30) return null
        val a = rows(entries).singleOrNull { it.optString("name") == name } ?: return null
        val size = integer(a, "size", 1, limit) ?: return null
        val url = a.optString("browser_download_url")
        val digest = a.optString("digest")
        if (a.optString("state") != "uploaded" || url != assetUrl(tag, name) ||
            !digest.startsWith("sha256:") || !SHA.matches(digest.substring(7))) return null
        return Asset(url, size, digest.substring(7))
    }
    private fun validNotes(notes: JSONObject?): Boolean {
        if (notes == null || !notes.has("en")) return false
        val keys = notes.keys()
        while (keys.hasNext()) {
            val lang = keys.next()
            if (lang !in setOf("en","tl","ceb","bik")) return false
            val a = notes.optJSONArray(lang) ?: return false
            if (a.length() !in 1..4) return false
            for (i in 0 until a.length()) {
                val note = a.opt(i) as? String ?: return false
                if (note.length !in 1..180 || note.trim() != note || INVALID_NOTE.containsMatchIn(note)) return false
            }
        }
        return true
    }
    private fun verifyManifest(raw: ByteArray, manifestAsset: Asset, apk: Asset, tag: String, current: Pair<String, Long>): Offer? {
        if (raw.size.toLong() != manifestAsset.size || raw.any { (it.toInt() and 255) > 127 } || sha(raw) != manifestAsset.sha) return null
        val m = try { JSONObject(raw.toString(Charsets.US_ASCII)) } catch (_: Exception) { return null }
        if (integer(m,"schemaVersion",1,1) != 1L || m.optString("repository") != REPO ||
            m.optString("package") != PACKAGE || m.optString("signerSha256") != SIGNER ||
            m.optString("tag") != tag || m.optString("releaseUrl") != releaseUrl(tag)) return null
        val parts = parseTag(tag) ?: return null
        val installedTag = parseTag("v"+current.first+"-rn-preview.1") ?: return null
        val code = integer(m,"versionCode",1,2_100_000_000) ?: return null
        val version = m.optString("versionName")
        if (version != parts.take(3).joinToString(".") || compare(parts, installedTag) <= 0 || code <= current.second || !validNotes(m.optJSONObject("notes"))) return null
        val a = m.optJSONObject("apk") ?: return null
        if (a.optString("fileName") != APK || a.optString("url") != apk.url ||
            integer(a,"size",1,MAX_APK) != apk.size || a.optString("sha256") != apk.sha) return null
        return Offer(version, code)
    }
    private fun fetch(urlString: String, limit: Int, alive: () -> Boolean, deadline: Long): ByteArray {
        var url = URL(urlString)
        repeat(6) {
            check(alive() && SystemClock.elapsedRealtime() < deadline)
            check(url.protocol == "https" && url.host.lowercase(Locale.US) in HOSTS &&
                (url.port == -1 || url.port == 443) && url.userInfo == null && url.ref == null)
            val conn = url.openConnection() as HttpsURLConnection
            conn.instanceFollowRedirects = false
            conn.connectTimeout = 6000; conn.readTimeout = 6000; conn.useCaches = false
            conn.setRequestProperty("Accept", "application/json")
            conn.setRequestProperty("Accept-Encoding", "identity")
            conn.setRequestProperty("User-Agent", "WardPlanner-Android-Preview/1")
            try {
                val status = conn.responseCode
                if (status in setOf(301,302,303,307,308)) {
                    val location = conn.getHeaderField("Location")
                    check(!location.isNullOrBlank())
                    url = URL(url, location)
                } else {
                    check(status == 200 && conn.contentLengthLong <= limit.toLong())
                    val encoding = conn.contentEncoding
                    check(encoding == null || encoding.equals("identity", true))
                    val bytes = ByteArrayOutputStream()
                    conn.inputStream.use { input ->
                        val buffer = ByteArray(4096)
                        while (true) {
                            check(alive() && SystemClock.elapsedRealtime() < deadline)
                            val n = input.read(buffer)
                            if (n < 0) break
                            if (n == 0) continue
                            check(bytes.size() + n <= limit)
                            bytes.write(buffer, 0, n)
                        }
                    }
                    return bytes.toByteArray()
                }
            } finally { conn.disconnect() }
        }
        error("Too many redirects")
    }
    fun check(c: Context, alive: () -> Boolean): Offer? {
        val current = installed(c) ?: return null
        val installedTag = parseTag("v"+current.first+"-rn-preview.1") ?: return null
        val deadline = SystemClock.elapsedRealtime() + 45_000
        val releases = JSONArray(fetch(API, MAX_JSON, alive, deadline).toString(Charsets.UTF_8))
        if (releases.length() > 30) return null
        val later = rows(releases).mapNotNull { r ->
            val parts = parseTag(r.optString("tag_name")) ?: return@mapNotNull null
            if (r.opt("draft") == false && r.opt("prerelease") == true && compare(parts, installedTag) > 0) r to parts else null
        }.sortedWith { a, b -> compare(b.second, a.second) }
        for ((r, _) in later.take(3)) {
            val tag = r.optString("tag_name")
            if (r.optString("html_url") != releaseUrl(tag)) continue
            val manifestAsset = asset(r, tag, MANIFEST, MAX_MANIFEST.toLong()) ?: continue
            val apk = asset(r, tag, APK, MAX_APK) ?: continue
            val raw = fetch(manifestAsset.url, MAX_MANIFEST, alive, deadline)
            verifyManifest(raw, manifestAsset, apk, tag, current)?.let { return it }
        }
        return null
    }
}
