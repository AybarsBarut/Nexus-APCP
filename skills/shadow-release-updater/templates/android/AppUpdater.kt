// ==========================================================
//  Update System developed for Nexus-APCP
//  https://github.com/AybarsBarut/Nexus-APCP
//  nexus-apcp · shadow-release-updater · AppUpdater.kt
// ==========================================================
//
// Android in-app updater for APKs distributed outside Play Store.
// Placeholders: {{PACKAGE}}, {{APP_ID}}, {{MANIFEST_URL}}, {{CHANNEL}}, {{PLATFORM_KEY}} (android / android-tv / quest)
//
// AndroidManifest.xml:
//   <uses-permission android:name="android.permission.INTERNET" />
//   <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />
//   <provider android:name="androidx.core.content.FileProvider"
//             android:authorities="${applicationId}.updates"
//             android:exported="false" android:grantUriPermissions="true">
//       <meta-data android:name="android.support.FILE_PROVIDER_PATHS" android:resource="@xml/update_paths" />
//   </provider>
// res/xml/update_paths.xml:
//   <paths><cache-path name="updates" path="updates/" /></paths>
//
// Note: Android never installs an APK silently for normal apps. "Mandatory" = show a
// blocking screen (no dismiss) until the user completes the system install dialog.
// The new APK must be signed with the same key, and versionCode must increase.

package {{PACKAGE}}.update

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.util.Base64
import android.net.Uri
import android.os.Build
import android.provider.Settings
import androidx.core.content.FileProvider
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.KeyFactory
import java.security.MessageDigest
import java.security.Signature
import java.security.spec.X509EncodedKeySpec

enum class UpdatePolicy { MANDATORY, PROMPTED, MANUAL, SILENT }

data class UpdateInfo(
    val version: String,
    val notes: String,
    val mandatory: Boolean,
    val fileName: String,
    val url: String,
    val apiUrl: String?,
    val sha256: String,
    val size: Long,
    val sig: String?,
    val signerCertSha256: String?,
)

class AppUpdater(
    private val context: Context,
    private val appId: String = "{{APP_ID}}",
    private val manifestUrl: String = "{{MANIFEST_URL}}",
    private val channel: String = "{{CHANNEL}}",
    private val platformKey: String = "{{PLATFORM_KEY}}",
    val policy: UpdatePolicy = UpdatePolicy.PROMPTED,
    /** Read-only token for a PRIVATE release repo. Prefer a proxy; a token in an APK can be extracted. */
    private val tokenProvider: (() -> String?)? = null,
    /**
     * release-signing.public.pem content. ONLY the public key goes into the APK: it can
     * verify release signatures but cannot create them, so extracting it gives an attacker nothing.
     * The private key stays with the developer (backed up offline / in a password manager).
     */
    private val releasePublicKeyPem: String = """{{RELEASE_PUBLIC_KEY_PEM}}""",
) {
    companion object { const val SIGNATURE = "Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP" }

    private val updateDir get() = File(context.cacheDir, "updates").apply { mkdirs() }

    /** Returns update info if a newer version exists, else null. Call off the main thread. */
    suspend fun check(currentVersion: String): UpdateInfo? = withContext(Dispatchers.IO) {
        val accept = if (manifestUrl.startsWith("https://api.github.com/")) "application/vnd.github.raw" else null
        val root = JSONObject(httpGet(manifestUrl, accept).bufferedReader().use { it.readText() })
        val ch = root.getJSONObject("apps").getJSONObject(appId).getJSONObject("channels").getJSONObject(channel)
        val latest = ch.getString("latest")
        if (compare(latest, currentVersion) <= 0) return@withContext null
        val rel = ch.getJSONObject("releases").getJSONObject(latest)
        val asset = rel.optJSONObject("assets")?.optJSONObject(platformKey) ?: return@withContext null
        val minSupported = ch.optString("minSupportedVersion", "")
        val forced = policy == UpdatePolicy.MANDATORY || rel.optBoolean("mandatory", false) ||
            (minSupported.isNotEmpty() && compare(currentVersion, minSupported) < 0)
        UpdateInfo(
            version = latest,
            notes = rel.optString("notes", ""),
            mandatory = forced,
            fileName = asset.getString("file"),
            url = asset.optString("url", ""),
            apiUrl = asset.optString("apiUrl", "").ifEmpty { null },
            sha256 = asset.getString("sha256").lowercase(),
            size = asset.optLong("size", -1),
            sig = asset.optString("sig", "").ifEmpty { null },
            signerCertSha256 = asset.optString("signerCertSha256", "").ifEmpty { null },
        ).also { verifyReleaseSignature(it) }
    }

    /** Layer 1: ECDSA P-256/SHA-256 signature over the manifest entry (proves the developer published it). */
    private fun verifyReleaseSignature(info: UpdateInfo) {
        val sig = info.sig ?: throw SecurityException("Release is not signed; update refused")
        val der = Base64.decode(
            releasePublicKeyPem.replace(Regex("-----[A-Z ]+-----"), "").replace(Regex("\\s"), ""), Base64.DEFAULT)
        val key = KeyFactory.getInstance("EC").generatePublic(X509EncodedKeySpec(der))
        val msg = "shadow-release/v1|$appId|${info.version}|$channel|$platformKey|${info.sha256}|${info.size}"
        val ok = Signature.getInstance("SHA256withECDSA").run {
            initVerify(key); update(msg.toByteArray(Charsets.UTF_8)); verify(Base64.decode(sig, Base64.DEFAULT))
        }
        if (!ok) throw SecurityException("Release signature INVALID; update refused")
    }

    /**
     * Layer 2: the downloaded APK must be signed with the SAME certificate as the installed app
     * (Android also enforces this at install time; checking early gives a clear error).
     */
    @Suppress("DEPRECATION")
    private fun verifyApkSigner(apk: File, expectedFromManifest: String?) {
        val pm = context.packageManager
        fun digests(info: android.content.pm.PackageInfo?): Set<String> {
            val sigs = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P)
                info?.signingInfo?.apkContentsSigners else info?.signatures
            return sigs.orEmpty().map { s ->
                MessageDigest.getInstance("SHA-256").digest(s.toByteArray()).joinToString("") { "%02x".format(it) }
            }.toSet()
        }
        val flags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P)
            PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
        val newSigners = digests(pm.getPackageArchiveInfo(apk.path, flags))
        val ownSigners = digests(pm.getPackageInfo(context.packageName, flags))
        if (newSigners.isEmpty() || newSigners != ownSigners) throw SecurityException("APK signing certificate mismatch")
        if (expectedFromManifest != null && expectedFromManifest.lowercase() !in newSigners)
            throw SecurityException("APK certificate does not match manifest signerCertSha256")
    }

    /** Downloads and verifies the APK. Throws on hash mismatch. Call off the main thread. */
    suspend fun download(info: UpdateInfo, onProgress: (Float) -> Unit = {}): File = withContext(Dispatchers.IO) {
        val out = File(updateDir, info.fileName)
        val token = tokenProvider?.invoke()
        val stream = if (token != null && info.apiUrl != null) httpGet(info.apiUrl, "application/octet-stream")
                     else httpGet(info.url, null)
        val digest = MessageDigest.getInstance("SHA-256")
        stream.use { input ->
            out.outputStream().use { output ->
                val buf = ByteArray(64 * 1024)
                var total = 0L
                while (true) {
                    val n = input.read(buf); if (n < 0) break
                    output.write(buf, 0, n); digest.update(buf, 0, n); total += n
                    if (info.size > 0) onProgress(total.toFloat() / info.size)
                }
            }
        }
        val got = digest.digest().joinToString("") { "%02x".format(it) }
        if (got != info.sha256) { out.delete(); throw SecurityException("SHA-256 mismatch, update aborted") }
        try { verifyApkSigner(out, info.signerCertSha256) } catch (e: SecurityException) { out.delete(); throw e }
        out
    }

    /** True if the user must first allow "install unknown apps" for this app (Android 8+). */
    fun needsInstallPermission(): Boolean =
        Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && !context.packageManager.canRequestPackageInstalls()

    fun openInstallPermissionSettings() {
        context.startActivity(
            Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:${context.packageName}"))
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        )
    }

    /** Hands the verified APK to the system installer. */
    fun install(apk: File) {
        val uri = FileProvider.getUriForFile(context, "${context.packageName}.updates", apk)
        context.startActivity(
            Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive")
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
        )
    }

    private fun httpGet(url: String, accept: String?): java.io.InputStream {
        var target = URL(url)
        repeat(5) {
            val c = (target.openConnection() as HttpURLConnection).apply {
                instanceFollowRedirects = false
                connectTimeout = 15_000; readTimeout = 60_000
                setRequestProperty("User-Agent", "$appId-updater")
                accept?.let { setRequestProperty("Accept", it) }
                // send token only to GitHub API, never to redirected CDN hosts
                if (target.host == "api.github.com") tokenProvider?.invoke()?.let {
                    setRequestProperty("Authorization", "Bearer $it")
                    setRequestProperty("X-GitHub-Api-Version", "2022-11-28")
                }
            }
            when (c.responseCode) {
                in 200..299 -> return c.inputStream
                301, 302, 303, 307, 308 -> { target = URL(target, c.getHeaderField("Location")); c.disconnect() }
                else -> throw java.io.IOException("HTTP ${c.responseCode} for $target")
            }
        }
        throw java.io.IOException("Too many redirects")
    }

    private fun compare(a: String, b: String): Int {
        val pa = a.split('-', '+')[0].split('.').map { it.toIntOrNull() ?: 0 }
        val pb = b.split('-', '+')[0].split('.').map { it.toIntOrNull() ?: 0 }
        for (i in 0 until maxOf(pa.size, pb.size)) {
            val d = (pa.getOrElse(i) { 0 }).compareTo(pb.getOrElse(i) { 0 })
            if (d != 0) return d
        }
        return 0
    }
}

/*
 Usage sketch (Activity / ViewModel):

 val updater = AppUpdater(this, policy = UpdatePolicy.PROMPTED)
 lifecycleScope.launch {
     val info = updater.check(BuildConfig.VERSION_NAME) ?: return@launch
     // MANDATORY / info.mandatory -> show non-cancelable dialog
     // PROMPTED  -> dialog with "Update" / "Later"
     // MANUAL    -> call check() only from the Settings "Check for updates" button
     // SILENT    -> download now, call install() on next app start
     if (updater.needsInstallPermission()) { updater.openInstallPermissionSettings(); return@launch }
     val apk = updater.download(info) { p -> progressBar.progress = (p * 100).toInt() }
     updater.install(apk)
 }
 Settings/About screen footer (optional): AppUpdater.SIGNATURE
*/
