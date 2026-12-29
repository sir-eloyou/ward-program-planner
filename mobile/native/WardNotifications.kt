package __PACKAGE__

import android.Manifest
import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.job.JobInfo
import android.app.job.JobParameters
import android.app.job.JobScheduler
import android.app.job.JobService
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import com.facebook.react.ReactPackage
import com.facebook.react.bridge.BaseActivityEventListener
import com.facebook.react.bridge.LifecycleEventListener
import com.facebook.react.bridge.NativeModule
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod
import com.facebook.react.modules.core.DeviceEventManagerModule
import com.facebook.react.uimanager.ViewManager
import org.json.JSONArray
import org.json.JSONObject
import java.util.Calendar
import java.util.UUID
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean

internal object WardNotificationStore {
    private const val STORE = "ward-local-notifications-v1"
    private const val KEY = "ward_notification_key"
    private const val TOKEN = "ward_notification_token"
    private const val ALARM = "com.angelocaringal.wardplanner.nativepreview.WARD_LOCAL_ALARM"
    private const val UPDATE_JOB = 2143021
    private const val MAX_QUEUE = 128
    private const val MAX_HISTORY = 100
    private const val MAX_SEEN = 512
    private const val DAY = 24L * 60 * 60 * 1000
    private const val HOUR = 60L * 60 * 1000
    private val kinds = listOf("upcoming", "ongoing", "suggestion", "updates")
    private val programKinds = setOf("upcoming", "ongoing")
    private val safeId = Regex("^[A-Za-z0-9_.:@%+\\-]{1,512}$")
    private val version = Regex("^(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})\\.(0|[1-9][0-9]{0,5})$")
    private fun storage(c: Context) = c.getSharedPreferences(STORE, Context.MODE_PRIVATE)
    private fun defaults() = JSONObject().apply { kinds.forEach { put(it, false) } }
    private fun root(c: Context): JSONObject {
        return try { JSONObject(storage(c).getString("state", "{}") ?: "{}") } catch (_: Exception) { JSONObject() }
    }
    private fun prefs(r: JSONObject) = (r.optJSONObject("prefs") ?: defaults()).let { incoming ->
        defaults().apply { kinds.forEach { put(it, incoming.opt(it) == true) } }
    }
    private fun queue(r: JSONObject) = rows(r.optJSONArray("scheduled"))
    private fun history(r: JSONObject) = rows(r.optJSONArray("history"))
    private fun rows(a: JSONArray?): List<JSONObject> = if (a == null) emptyList() else (0 until a.length()).mapNotNull { a.optJSONObject(it) }
    private fun save(c: Context, r: JSONObject) {
        check(storage(c).edit().putString("state", r.toString()).commit()) { "Could not save notification settings" }
    }
    private fun manager(c: Context) = c.getSystemService(NotificationManager::class.java)
    private fun alarmManager(c: Context) = c.getSystemService(AlarmManager::class.java)
    fun allowed(c: Context): Boolean {
        if (Build.VERSION.SDK_INT >= 33 &&
            c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return false
        return manager(c)?.areNotificationsEnabled() == true
    }
    private fun channel(kind: String) = "ward-local-$kind"
    private fun channels(c: Context) {
        if (Build.VERSION.SDK_INT < 26) return
        val manager = manager(c) ?: return
        val names = mapOf("upcoming" to "Upcoming programs", "ongoing" to "Program start", "suggestion" to "Program suggestions", "updates" to "App updates")
        kinds.forEach { kind ->
            val ch = NotificationChannel(channel(kind), names.getValue(kind), NotificationManager.IMPORTANCE_DEFAULT)
            ch.description = "Optional Ward Planner reminders"
            ch.lockscreenVisibility = Notification.VISIBILITY_PRIVATE
            ch.setShowBadge(true)
            manager.createNotificationChannel(ch)
        }
    }
    private fun channelEnabled(c: Context, kind: String): Boolean {
        return allowed(c) && (Build.VERSION.SDK_INT < 26 ||
            manager(c)?.getNotificationChannel(channel(kind))?.importance != NotificationManager.IMPORTANCE_NONE)
    }
    private fun millis(o: JSONObject, name: String): Long {
        val d = (o.opt(name) as? Number)?.toDouble() ?: throw IllegalArgumentException("Invalid time")
        require(d.isFinite() && d % 1.0 == 0.0 && d in 1.0..9_000_000_000_000.0) { "Invalid time" }
        return d.toLong()
    }
    private fun versionCode(o: JSONObject): Long {
        val d = (o.opt("versionCode") as? Number)?.toDouble() ?: return 0L
        return if (d.isFinite() && d % 1.0 == 0.0 && d in 1.0..2_100_000_000.0) d.toLong() else 0L
    }
    private fun entry(o: JSONObject, allowUpdate: Boolean = false): JSONObject {
        val kind = o.optString("kind")
        val key = o.optString("key")
        require(safeId.matches(key) && kind in kinds && (kind != "updates" || allowUpdate)) { "Invalid notification entry" }
        val at = millis(o, "when")
        val expiry = if (o.has("expiresAt")) millis(o, "expiresAt") else at + if (kind == "ongoing") HOUR else DAY
        require(expiry > at && expiry - at <= 8 * DAY) { "Invalid notification expiry" }
        val out = JSONObject().put("key", key).put("kind", kind).put("when", at).put("expiresAt", expiry)
        if (kind in programKinds) {
            val id = o.optString("programId")
            require(safeId.matches(id)) { "Invalid program identifier" }
            out.put("programId", id)
        }
        if (kind == "updates") {
            val name = o.optString("version"); val code = versionCode(o)
            require(version.matches(name) && code > 0 && key == "update:$code") { "Invalid update entry" }
            out.put("version", name).put("versionCode", code)
        }
        return out
    }
    private fun quiet(at: Long): Boolean = Calendar.getInstance().apply { timeInMillis = at }.get(Calendar.HOUR_OF_DAY).let { it >= 22 || it < 7 }
    private fun morning(at: Long): Long = Calendar.getInstance().apply {
        timeInMillis = at
        if (get(Calendar.HOUR_OF_DAY) >= 22) add(Calendar.DAY_OF_YEAR, 1)
        set(Calendar.HOUR_OF_DAY, 7); set(Calendar.MINUTE, 0); set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0)
    }.timeInMillis
    private fun fireTime(o: JSONObject, now: Long): Long? {
        val expiry = o.optLong("expiresAt")
        var fire = maxOf(o.optLong("when"), now + 500)
        if (quiet(fire)) {
            if (o.optString("kind") == "ongoing") return null
            fire = morning(fire)
        }
        return fire.takeIf { it < expiry }
    }
    private fun alarmIntent(c: Context, key: String, create: Boolean): PendingIntent? {
        val i = Intent(c, WardNotificationAlarmReceiver::class.java).apply {
            action = ALARM
            data = Uri.Builder().scheme("ward-local").authority("scheduled").appendPath(key).build()
            putExtra(KEY, key)
        }
        return PendingIntent.getBroadcast(c, 0, i, PendingIntent.FLAG_IMMUTABLE or if (create) PendingIntent.FLAG_UPDATE_CURRENT else PendingIntent.FLAG_NO_CREATE)
    }
    private fun cancelAlarm(c: Context, key: String) {
        val pending = alarmIntent(c, key, false) ?: return
        alarmManager(c)?.cancel(pending); pending.cancel()
    }
    private fun setAlarm(c: Context, o: JSONObject, now: Long = System.currentTimeMillis()) {
        val whenAt = fireTime(o, now) ?: return
        val intent = alarmIntent(c, o.optString("key"), true) ?: return
        // Inexact by design. No exact-alarm or battery-exemption permissions.
        alarmManager(c)?.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, whenAt, intent)
    }
    private fun cancelVisible(c: Context, kind: String) {
        val m = manager(c) ?: return
        m.activeNotifications.filter { it.notification.extras.getString("wardKind") == kind }.forEach { m.cancel(it.tag, it.id) }
    }
    private fun cancelVisibleKey(c: Context, key: String) { manager(c)?.cancel("ward:$key", 0) }
    private fun enableJob(c: Context, enabled: Boolean) {
        val scheduler = c.getSystemService(JobScheduler::class.java) ?: return
        if (!enabled) { scheduler.cancel(UPDATE_JOB); return }
        if (scheduler.getPendingJob(UPDATE_JOB) != null) return
        val job = JobInfo.Builder(UPDATE_JOB, ComponentName(c, WardUpdateCheckJob::class.java))
            .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
            .setPeriodic(12 * HOUR)
            .setPersisted(true)
            .build()
        check(scheduler.schedule(job) == JobScheduler.RESULT_SUCCESS) { "Android could not schedule update checks" }
    }
    private fun cleanSeen(r: JSONObject, now: Long): LinkedHashMap<String, Long> {
        val array = rows(r.optJSONArray("seen"))
        val out = LinkedHashMap<String, Long>()
        array.filter { it.optLong("until") > now && safeId.matches(it.optString("key")) }.takeLast(MAX_SEEN)
            .forEach { out[it.optString("key")] = it.optLong("until") }
        return out
    }
    private fun recordSeen(r: JSONObject, o: JSONObject, now: Long) {
        val seen = cleanSeen(r, now)
        seen[o.optString("key")] = maxOf(o.optLong("expiresAt"), now + 14 * DAY)
        r.put("seen", JSONArray(seen.entries.toList().takeLast(MAX_SEEN).map { JSONObject().put("key", it.key).put("until", it.value) }))
    }
    private fun visibleHistory(r: JSONObject): JSONArray = JSONArray(history(r).map {
        JSONObject(it.toString()).apply { remove("tapToken"); remove("tapped"); remove("expiresAt") }
    })
    private fun state(c: Context, r: JSONObject): String =
        JSONObject().put("allowed", allowed(c)).put("prefs", prefs(r))
            .put("scheduled", JSONArray(queue(r))).put("history", visibleHistory(r)).toString()
    @Synchronized fun getState(c: Context): String {
        val r = root(c); channels(c)
        val blocked = kinds.filter { !channelEnabled(c, it) }
        val old = queue(r); val now = System.currentTimeMillis()
        val keep = old.filterNot { it.optString("kind") in blocked || it.optLong("expiresAt") <= now || (it.optString("kind")=="updates" && it.optLong("versionCode") <= WardNotificationUpdateVerifier.installedCode(c)) }
        val keys = keep.map { it.optString("key") }.toSet()
        if (keep.size != old.size) {
            old.filterNot { it.optString("key") in keys }.forEach { cancelAlarm(c, it.optString("key")) }
            r.put("scheduled", JSONArray(keep)); save(c, r)
        }
        blocked.forEach { cancelVisible(c, it) }
        if ("updates" in blocked) enableJob(c, false)
        return state(c, r)
    }
    @Synchronized fun sync(c: Context, prefsJson: String, scheduleJson: String): String {
        require(prefsJson.length <= 1024 && scheduleJson.length <= 96_000) { "Notification input too large" }
        val p = prefs(JSONObject().put("prefs", JSONObject(prefsJson)))
        val array = JSONArray(scheduleJson)
        require(array.length() <= MAX_QUEUE) { "Too many notification entries" }
        val requested = (0 until array.length()).map { entry(array.getJSONObject(it)) }
        require(requested.map { it.optString("key") }.distinct().size == requested.size) { "Duplicate notification keys" }
        val r = root(c); val old = queue(r); val now = System.currentTimeMillis()
        val seen = cleanSeen(r, now); channels(c)
        val desired = (requested + old.filter { it.optString("kind") == "updates" }).filter {
            p.optBoolean(it.optString("kind")) && channelEnabled(c, it.optString("kind")) && it.optString("key") !in seen &&
                it.optLong("expiresAt") > now && fireTime(it, now) != null &&
                (it.optString("kind") != "updates" || it.optLong("versionCode") > WardNotificationUpdateVerifier.installedCode(c))
        }.sortedBy { it.optLong("when") }.take(MAX_QUEUE)
        val desiredByKey = desired.associateBy { it.optString("key") }
        val oldByKey = old.associateBy { it.optString("key") }
        r.put("prefs", p).put("scheduled", JSONArray(desired))
        save(c, r)
        old.forEach { previous ->
            val key = previous.optString("key")
            if (desiredByKey[key]?.toString() != previous.toString()) {
                cancelAlarm(c, key)
                cancelVisibleKey(c, key)
            }
        }
        // Opt-out immediately dismisses system notifications, including delivered ones.
        kinds.filter { !p.optBoolean(it) || !channelEnabled(c,it) }.forEach { cancelVisible(c, it) }
        desired.forEach {
            // Replacing a PendingIntent with the same identity is safe and prevents
            // orphan alarms after OS cancellation/restart/permission changes.
            if (oldByKey[it.optString("key")]?.toString() != it.toString() || alarmIntent(c, it.optString("key"), false) == null)
                setAlarm(c, it, now)
        }
        enableJob(c, p.optBoolean("updates") && channelEnabled(c, "updates"))
        return state(c, r)
    }
    @Synchronized fun restore(c: Context) {
        val r = root(c); val p = prefs(r); val now = System.currentTimeMillis()
        channels(c)
        val seen = cleanSeen(r, now)
        val keep = queue(r).filter {
            p.optBoolean(it.optString("kind")) && channelEnabled(c, it.optString("kind")) && it.optString("key") !in seen &&
            fireTime(it, now) != null &&
            (it.optString("kind") != "updates" || it.optLong("versionCode") > WardNotificationUpdateVerifier.installedCode(c))
        }.take(MAX_QUEUE)
        queue(r).forEach { cancelAlarm(c, it.optString("key")) }
        r.put("scheduled", JSONArray(keep)); save(c, r)
        keep.forEach { setAlarm(c, it, now) }
        enableJob(c, p.optBoolean("updates") && channelEnabled(c, "updates"))
    }
    private fun genericBody(kind: String): String = when (kind) {
        "upcoming" -> "A scheduled program is coming up. Open Ward Planner."
        "ongoing" -> "A scheduled program is starting. Open Ward Planner."
        "suggestion" -> "Ready to prepare a program? Open Ward Planner."
        else -> "A new app version is available. Open Ward Planner to review it."
    }
    @Suppress("DEPRECATION")
    private fun post(c: Context, o: JSONObject, token: String) {
        val key = o.optString("key"); val kind = o.optString("kind")
        val i = Intent(c, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP
            data = Uri.Builder().scheme("ward-local").authority("open").appendPath(token).build()
            putExtra(KEY, key); putExtra(TOKEN, token)
        }
        val pending = PendingIntent.getActivity(c, 0, i, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val builder = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(c, channel(kind)) else Notification.Builder(c)
        val publicBuilder = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(c, channel(kind)) else Notification.Builder(c)
        val publicVersion = publicBuilder.setSmallIcon(R.drawable.ic_ward_notification)
            .setContentTitle("Ward Planner").setContentText("Open the app for details.").build()
        val n = builder.setSmallIcon(R.drawable.ic_ward_notification)
            .setContentTitle("Ward Planner").setContentText(genericBody(kind))
            .setStyle(Notification.BigTextStyle().bigText(genericBody(kind)))
            .setContentIntent(pending).setAutoCancel(true).setVisibility(Notification.VISIBILITY_PRIVATE)
            .setPublicVersion(publicVersion).setCategory(Notification.CATEGORY_REMINDER)
            .addExtras(android.os.Bundle().apply { putString("wardKind", kind) })
        if (Build.VERSION.SDK_INT < 26) n.setPriority(Notification.PRIORITY_DEFAULT)
        val m = manager(c) ?: error("Android notification manager unavailable")
        check(channelEnabled(c,kind)) { "Notification permission/channel no longer available" }
        m.notify("ward:$key", 0, n.build())
    }
    @Synchronized fun fire(c: Context, key: String) {
        val r = root(c); val now = System.currentTimeMillis()
        val old = queue(r); val o = old.singleOrNull { it.optString("key") == key } ?: return
        val kind = o.optString("kind")
        val enabled = prefs(r).optBoolean(kind) && allowed(c)
        val valid = o.optLong("expiresAt") > now && key !in cleanSeen(r, now) &&
            (kind != "updates" || o.optLong("versionCode") > WardNotificationUpdateVerifier.installedCode(c))
        if (enabled && valid && now < o.optLong("when")) { setAlarm(c, o, now); return }
        if (enabled && valid && quiet(now) && kind != "ongoing") {
            if (morning(now) < o.optLong("expiresAt")) { setAlarm(c, o, now); return }
        }
        r.put("scheduled", JSONArray(old.filterNot { it.optString("key") == key }))
        cancelAlarm(c, key)
        if (!enabled || !valid || quiet(now)) { save(c, r); return }
        channels(c)
        if (!channelEnabled(c, kind)) { save(c, r); return }
        val token = UUID.randomUUID().toString()
        val item = JSONObject(o.toString()).put("when", now).put("read", false).put("tapToken", token)
        // Save the history and dedup marker before showing. The tap is valid only
        // for a private, unguessable token attached to this delivered notification.
        val previousHistory = history(r); val previousSeen = r.optJSONArray("seen") ?: JSONArray(); val previousCode = r.optLong("lastUpdateCode")
        r.put("history", JSONArray((listOf(item) + previousHistory).take(MAX_HISTORY)))
        recordSeen(r, o, now)
        if (kind == "updates") r.put("lastUpdateCode", maxOf(previousCode, o.optLong("versionCode")))
        save(c, r)
        try { post(c, o, token) } catch (_: Exception) {
            r.put("history", JSONArray(previousHistory)).put("seen", previousSeen).put("lastUpdateCode", previousCode)
            save(c,r)
        }
    }
    @Synchronized fun updatesEnabled(c: Context): Boolean = prefs(root(c)).optBoolean("updates") && channelEnabled(c, "updates")
    @Synchronized fun notifyUpdate(c: Context, name: String, code: Long) {
        if (!version.matches(name) || code !in 1L..2_100_000_000L ||
            !WardNotificationUpdateVerifier.isNewerInstalled(c, name, code) || !updatesEnabled(c)) return
        val r = root(c); val now = System.currentTimeMillis()
        val key = "update:$code"
        val pending = queue(r)
        if (code <= r.optLong("lastUpdateCode") || key in cleanSeen(r, now) ||
            pending.any { it.optString("kind")=="updates" && it.optLong("versionCode") >= code }) return
        val oldUpdates = pending.filter { it.optString("kind") == "updates" }
        oldUpdates.forEach { cancelAlarm(c, it.optString("key")) }
        val update = entry(JSONObject().put("key", key).put("kind", "updates").put("when", now)
            .put("expiresAt", now + DAY).put("version", name).put("versionCode", code), true)
        val others = pending.filterNot { it.optString("kind") == "updates" }.sortedBy { it.optLong("when") }
        val kept = others.take(MAX_QUEUE - 1)
        others.drop(MAX_QUEUE - 1).forEach { cancelAlarm(c, it.optString("key")) }
        r.put("scheduled", JSONArray(kept + update)); save(c, r)
        if (quiet(now)) setAlarm(c, update, now) else fire(c, key)
    }
    @Synchronized fun rememberTap(c: Context, i: Intent?): Boolean {
        val key = i?.getStringExtra(KEY) ?: return false
        val token = i.getStringExtra(TOKEN)
        i.removeExtra(KEY); i.removeExtra(TOKEN)
        if (token == null) return false
        val r = root(c)
        val item = history(r).singleOrNull { it.optString("key") == key && it.optString("tapToken") == token && !it.optBoolean("tapped") } ?: return false
        item.put("tapped", true).put("read", true)
        r.put("history", JSONArray(history(r).map { if (it.optString("key") == key) item else it }))
        val tap = JSONObject().put("key", key).put("kind", item.optString("kind"))
        if (item.has("programId")) tap.put("programId", item.optString("programId"))
        if (item.has("version")) tap.put("version", item.optString("version")).put("versionCode", item.optLong("versionCode"))
        r.put("pendingTap", tap); save(c, r); return true
    }
    // MainActivity captures before any React lifecycle or bridge is available.
    // Never crash the activity if a malformed/untrusted intent or storage error occurs.
    fun captureActivityIntent(c: Context, i: Intent?) {
        try { rememberTap(c.applicationContext, i) } catch (_: Exception) { }
    }
    @Synchronized fun hasPendingTap(c: Context): Boolean = root(c).optJSONObject("pendingTap") != null
    @Synchronized fun consumeTap(c: Context): String? {
        val r = root(c); val tap = r.optJSONObject("pendingTap") ?: return null
        r.remove("pendingTap"); save(c, r); return tap.toString()
    }
    @Synchronized fun markRead(c: Context, key: String) {
        val r = root(c); val items = history(r)
        items.filter { it.optString("key") == key }.forEach { it.put("read", true) }
        r.put("history", JSONArray(items)); save(c, r)
    }
    @Synchronized fun clearHistory(c: Context) {
        val r = root(c)
        history(r).forEach { cancelVisibleKey(c, it.optString("key")) }
        r.put("history", JSONArray()); r.remove("pendingTap"); save(c, r)
        // Preserve seen tombstones and update version dedup.
    }
}

class WardNotificationAlarmReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != context.packageName + ".WARD_LOCAL_ALARM") return
        val key = intent.getStringExtra("ward_notification_key") ?: return
        try { WardNotificationStore.fire(context, key) } catch (_: Exception) { /* Local alarm must not crash the app. */ }
    }
}
class WardNotificationBootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action !in setOf(Intent.ACTION_BOOT_COMPLETED, Intent.ACTION_MY_PACKAGE_REPLACED, Intent.ACTION_TIME_CHANGED, Intent.ACTION_TIMEZONE_CHANGED)) return
        try { WardNotificationStore.restore(context) } catch (_: Exception) { /* Best effort OS restore. */ }
    }
}
class WardUpdateCheckJob : JobService() {
    private val executor = Executors.newSingleThreadExecutor()
    private var active: AtomicBoolean? = null
    override fun onStartJob(params: JobParameters): Boolean {
        if (!WardNotificationStore.updatesEnabled(this)) return false
        val running = AtomicBoolean(true)
        active?.set(false); active = running
        executor.execute {
            try {
                val offer = WardNotificationUpdateVerifier.check(this) { running.get() }
                if (running.get() && offer != null && WardNotificationStore.updatesEnabled(this))
                    WardNotificationStore.notifyUpdate(this, offer.version, offer.code)
            } catch (_: Exception) { /* Offline/rate-limited/invalid metadata is not an alert. */ }
            finally { if (running.compareAndSet(true, false)) jobFinished(params, false) }
        }
        return true
    }
    override fun onStopJob(params: JobParameters): Boolean { active?.set(false); return false }
    override fun onDestroy() { active?.set(false); executor.shutdownNow(); super.onDestroy() }
}

class WardNotificationsPackage : ReactPackage {
    override fun createNativeModules(reactContext: ReactApplicationContext): List<NativeModule> = listOf(WardNotifications(reactContext))
    override fun createViewManagers(reactContext: ReactApplicationContext): List<ViewManager<*, *>> = emptyList()
}
class WardNotifications(private val context: ReactApplicationContext) : ReactContextBaseJavaModule(context) {
    private fun signalPendingTap() {
        try {
            // MainActivity already captured the token before the RN event. Signal
            // based on the durable pending state, not whether extras still exist.
            if (WardNotificationStore.hasPendingTap(context))
                context.getJSModule(DeviceEventManagerModule.RCTDeviceEventEmitter::class.java).emit("WardNotificationTap", null)
        } catch (_: Exception) { /* JS mounts/resumes and consumes the durable tap. */ }
    }
    private val events = object : BaseActivityEventListener() {
        override fun onNewIntent(intent: Intent) {
            WardNotificationStore.captureActivityIntent(context, intent)
            signalPendingTap()
        }
    }
    private val lifecycle = object : LifecycleEventListener {
        override fun onHostResume() {
            WardNotificationStore.captureActivityIntent(context, context.currentActivity?.intent)
            signalPendingTap()
        }
        override fun onHostPause() {}
        override fun onHostDestroy() {}
    }
    init {
        context.addActivityEventListener(events)
        context.addLifecycleEventListener(lifecycle)
    }
    override fun getName() = "WardNotifications"
    @ReactMethod fun addListener(eventName: String) {}
    @ReactMethod fun removeListeners(count: Int) {}
    private fun resolve(p: Promise, run: () -> Any?) {
        try { p.resolve(run()) } catch (_: Exception) { p.reject("E_NOTIFICATIONS", "Could not update Android notifications") }
    }
    @ReactMethod fun getState(p: Promise) = resolve(p) { WardNotificationStore.getState(context) }
    @ReactMethod fun sync(prefsJson: String, scheduleJson: String, p: Promise) = resolve(p) { WardNotificationStore.sync(context, prefsJson, scheduleJson) }
    @ReactMethod fun consumeTap(p: Promise) = resolve(p) {
        WardNotificationStore.rememberTap(context, context.currentActivity?.intent)
        WardNotificationStore.consumeTap(context)
    }
    @ReactMethod fun markRead(key: String, p: Promise) = resolve(p) { WardNotificationStore.markRead(context, key); true }
    @ReactMethod fun clearHistory(p: Promise) = resolve(p) { WardNotificationStore.clearHistory(context); true }
    @ReactMethod fun notifyUpdate(versionName: String, versionCode: Double, p: Promise) = resolve(p) {
        require(versionCode.isFinite() && versionCode % 1.0 == 0.0 && versionCode in 1.0..2_100_000_000.0)
        WardNotificationStore.notifyUpdate(context, versionName, versionCode.toLong()); true
    }
    override fun invalidate() {
        context.removeActivityEventListener(events)
        context.removeLifecycleEventListener(lifecycle)
        super.invalidate()
    }
}
