package __PACKAGE__

import android.os.Bundle
import com.facebook.react.ReactPackage
import com.facebook.react.bridge.*
import com.facebook.react.uimanager.ViewManager
import com.google.firebase.FirebaseApp
import com.google.firebase.analytics.FirebaseAnalytics

/** Opt-in only, separate preferences; no program data crosses this boundary. */
class WardAnalyticsPackage : ReactPackage {
    override fun createNativeModules(context: ReactApplicationContext): List<NativeModule> =
        listOf(WardAnalyticsModule(context))
    override fun createViewManagers(context: ReactApplicationContext): List<ViewManager<*, *>> = emptyList()
}
class WardAnalyticsModule(private val context: ReactApplicationContext) : ReactContextBaseJavaModule(context) {
    override fun getName() = "WardAnalytics"
    private val prefs = context.getSharedPreferences("ward-analytics-consent-v1", 0)
    private var sdk: FirebaseAnalytics? = null
    private var active = false
    private val screens = setOf("dashboard","program_list","templates","settings","editor","preview","workspace")
    private val actions = setOf("create","duplicate","open","preview","export","share","navigate")
    private fun consent(granted: Boolean) = mapOf(
        FirebaseAnalytics.ConsentType.ANALYTICS_STORAGE to if(granted) FirebaseAnalytics.ConsentStatus.GRANTED else FirebaseAnalytics.ConsentStatus.DENIED,
        FirebaseAnalytics.ConsentType.AD_STORAGE to FirebaseAnalytics.ConsentStatus.DENIED,
        FirebaseAnalytics.ConsentType.AD_USER_DATA to FirebaseAnalytics.ConsentStatus.DENIED,
        FirebaseAnalytics.ConsentType.AD_PERSONALIZATION to FirebaseAnalytics.ConsentStatus.DENIED
    )
    @ReactMethod fun getState(promise: Promise) {
        promise.resolve(prefs.getString("state","off")?.takeIf { it in setOf("off","on","test") } ?: "off")
    }
    @ReactMethod @Synchronized fun setState(state: String, promise: Promise) {
        active = false
        try {
            require(state in setOf("off","on","test"))
            if(state != "on") {
                sdk?.let { it.setAnalyticsCollectionEnabled(false); it.setConsent(consent(false)); it.resetAnalyticsData() }
                check(prefs.edit().putString("state",state).commit())
                promise.resolve(true); return
            }
            // FirebaseInitProvider is removed by the config plugin. This is the only initialization site.
            val app = FirebaseApp.getApps(context).firstOrNull { it.name == FirebaseApp.DEFAULT_APP_NAME }
                ?: FirebaseApp.initializeApp(context)
                ?: throw IllegalStateException("Analytics not configured")
            require(app.options.applicationId == "1:738752397178:android:66d8757070fac25f24e0c3")
            val analytics = FirebaseAnalytics.getInstance(context)
            sdk = analytics
            analytics.setAnalyticsCollectionEnabled(false)
            analytics.setConsent(consent(true))
            analytics.setUserProperty(FirebaseAnalytics.UserProperty.ALLOW_AD_PERSONALIZATION_SIGNALS,"false")
            check(prefs.edit().putString("state","on").commit())
            analytics.setAnalyticsCollectionEnabled(true)
            active = true
            promise.resolve(true)
        } catch (_: Exception) {
            sdk?.setAnalyticsCollectionEnabled(false)
            sdk?.setConsent(consent(false))
            prefs.edit().putString("state","off").commit()
            active = false
            promise.resolve(false)
        }
    }
    @ReactMethod @Synchronized fun record(kind: String, value: String?, promise: Promise) {
        if(!active || prefs.getString("state","off")!="on"){promise.resolve(false);return}
        try {
            val analytics=sdk ?: throw IllegalStateException()
            when {
                kind=="app_visit" && value==null -> analytics.logEvent("app_visit", null)
                kind=="screen" && value in screens -> analytics.logEvent("planner_screen", Bundle().apply {putString("screen",value)})
                kind=="action" && value in actions -> analytics.logEvent("planner_action", Bundle().apply {putString("action",value)})
                else -> { promise.resolve(false);return }
            }
            promise.resolve(true)
        } catch (_:Exception) {promise.resolve(false)}
    }
}
