package __PACKAGE__

import android.app.Activity
import android.content.Intent
import android.net.Uri
import com.facebook.react.ReactPackage
import com.facebook.react.bridge.ActivityEventListener
import com.facebook.react.bridge.BaseActivityEventListener
import com.facebook.react.bridge.NativeModule
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod
import com.facebook.react.uimanager.ViewManager
import java.io.File
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicReference

class WardDocumentSaverPackage : ReactPackage {
    override fun createNativeModules(context: ReactApplicationContext): List<NativeModule> =
        listOf(WardDocumentSaver(context))
    override fun createViewManagers(context: ReactApplicationContext): List<ViewManager<*, *>> = emptyList()
}

/** Use the system's single-document picker, not a writable Downloads tree. */
class WardDocumentSaver(private val context: ReactApplicationContext) : ReactContextBaseJavaModule(context) {
    private data class Request(val source: File, val promise: Promise)
    private val pending = AtomicReference<Request?>(null)
    private val io = Executors.newSingleThreadExecutor()
    private val listener: ActivityEventListener = object : BaseActivityEventListener() {
        override fun onActivityResult(activity: Activity, requestCode: Int, resultCode: Int, data: Intent?) {
            if (requestCode != REQUEST_CODE) return
            val request = pending.getAndSet(null) ?: return
            val destination = data?.data
            if (resultCode != Activity.RESULT_OK || destination == null) {
                request.promise.resolve(false)
                return
            }
            if (destination.scheme != "content") {
                request.promise.reject("E_SAVE", "The selected location is not a document provider.")
                return
            }
            io.execute {
                try {
                    val output = context.contentResolver.openOutputStream(destination, "w")
                        ?: throw java.io.IOException("The document provider could not open the file.")
                    output.use { out -> request.source.inputStream().use { input -> input.copyTo(out) } }
                    request.promise.resolve(true)
                } catch (e: Exception) {
                    request.promise.reject("E_SAVE", "The selected location could not be written.", e)
                }
            }
        }
    }
    init { context.addActivityEventListener(listener) }
    override fun getName() = "WardDocumentSaver"

    @ReactMethod
    fun save(uri: String, name: String, mime: String, promise: Promise) {
        try {
            val parsed = Uri.parse(uri)
            require(parsed.scheme == "file") { "Expected an app cache file." }
            val source = File(requireNotNull(parsed.path)).canonicalFile
            val cache = context.cacheDir.canonicalFile
            require(source.path.startsWith(cache.path + File.separator) && source.isFile) { "Invalid cache file." }
            require(mime in setOf("application/pdf", "image/png", "application/json")) { "Unsupported document type." }
            require(name.isNotBlank() && !name.contains('/') && !name.contains('\\')) { "Invalid filename." }
            val activity = context.currentActivity ?: throw IllegalStateException("No foreground activity.")
            val request = Request(source, promise)
            if (!pending.compareAndSet(null, request)) {
                promise.reject("E_BUSY", "A save dialog is already open.")
                return
            }
            activity.runOnUiThread {
                try {
                    val intent = Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
                        addCategory(Intent.CATEGORY_OPENABLE)
                        type = mime
                        putExtra(Intent.EXTRA_TITLE, name)
                    }
                    activity.startActivityForResult(intent, REQUEST_CODE)
                } catch (e: Exception) {
                    if (pending.compareAndSet(request, null)) promise.reject("E_SAVE", "The save dialog could not be opened.", e)
                }
            }
        } catch (e: Exception) {
            promise.reject("E_SAVE", "The document could not be saved.", e)
        }
    }

    override fun invalidate() {
        context.removeActivityEventListener(listener)
        pending.getAndSet(null)?.promise?.reject("E_SAVE", "The save dialog was closed.")
        io.shutdown()
        super.invalidate()
    }
    companion object { private const val REQUEST_CODE = 48961 }
}
