// ==========================================================
//  Update System developed for Nexus-APCP
//  https://github.com/AybarsBarut/Nexus-APCP
//  nexus-apcp · shadow-release-updater · AutoUpdater.cs
// ==========================================================
//
// .NET 7+ in-app updater (raw string literal for the key; on .NET 6 use a normal string) (WPF / WinForms / console / Avalonia).
// Checks the manifest, downloads + verifies the asset, then hands installation to
// Update-Client.ps1 (which waits for this process to exit, swaps files, restarts).
//
// Unity: System.Text.Json is unavailable — replace the parsing with Newtonsoft.Json
// (com.unity.nuget.newtonsoft-json) and HttpClient with UnityWebRequest; logic is the same.
//
// Placeholders: {{NAMESPACE}}, {{APP_ID}}, {{MANIFEST_URL}}, {{CHANNEL}}

using System;
using System.Diagnostics;
using System.IO;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace {{NAMESPACE}}.Update;

public enum UpdatePolicy { Mandatory, Prompted, Manual, Silent }

public sealed record UpdateInfo(string Version, string Notes, bool Mandatory,
    string FileName, string Url, string? ApiUrl, string Sha256, long Size, string? Sig);

public sealed class AutoUpdater
{
    public const string Signature = "Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP";

    private readonly string _appId;
    private readonly string _manifestUrl;
    private readonly string _channel;
    private readonly Func<string?>? _token;   // private release repo only; prefer a proxy

    // Only the PUBLIC key is embedded. It verifies signatures but cannot create them,
    // so extracting it from the binary does not let anyone forge a release.
    private const string ReleasePublicKeyPem = """
{{RELEASE_PUBLIC_KEY_PEM}}
""";
    public UpdatePolicy Policy { get; }

    private static readonly HttpClient Http = new();

    public AutoUpdater(UpdatePolicy policy, string appId = "{{APP_ID}}",
        string manifestUrl = "{{MANIFEST_URL}}", string channel = "{{CHANNEL}}", Func<string?>? token = null)
    {
        Policy = policy; _appId = appId; _manifestUrl = manifestUrl; _channel = channel; _token = token;
    }

    public static string PlatformKey => RuntimeInformation.OSArchitecture == Architecture.Arm64
        ? (OperatingSystem.IsWindows() ? "windows-arm64" : OperatingSystem.IsMacOS() ? "macos-arm64" : "linux-arm64")
        : (OperatingSystem.IsWindows() ? "windows-x64" : OperatingSystem.IsMacOS() ? "macos-x64" : "linux-x64");

    public async Task<UpdateInfo?> CheckAsync(string currentVersion, CancellationToken ct = default)
    {
        var accept = _manifestUrl.StartsWith("https://api.github.com/") ? "application/vnd.github.raw" : null;
        using var req = Request(_manifestUrl, accept, sendToken: true);
        using var res = await Http.SendAsync(req, ct);
        res.EnsureSuccessStatusCode();
        using var doc = JsonDocument.Parse(await res.Content.ReadAsStringAsync(ct));

        var ch = doc.RootElement.GetProperty("apps").GetProperty(_appId).GetProperty("channels").GetProperty(_channel);
        var latest = ch.GetProperty("latest").GetString()!;
        if (Compare(latest, currentVersion) <= 0) return null;

        var rel = ch.GetProperty("releases").GetProperty(latest);
        if (!rel.TryGetProperty("assets", out var assets) || !assets.TryGetProperty(PlatformKey, out var a)) return null;

        var minSupported = ch.TryGetProperty("minSupportedVersion", out var m) ? m.GetString() : null;
        var forced = Policy == UpdatePolicy.Mandatory
                     || (rel.TryGetProperty("mandatory", out var mand) && mand.GetBoolean())
                     || (!string.IsNullOrEmpty(minSupported) && Compare(currentVersion, minSupported) < 0);

        return new UpdateInfo(latest,
            rel.TryGetProperty("notes", out var n) ? n.GetString() ?? "" : "",
            forced,
            a.GetProperty("file").GetString()!,
            a.TryGetProperty("url", out var u) ? u.GetString() ?? "" : "",
            a.TryGetProperty("apiUrl", out var au) ? au.GetString() : null,
            a.GetProperty("sha256").GetString()!.ToLowerInvariant(),
            a.TryGetProperty("size", out var s) ? s.GetInt64() : -1,
            a.TryGetProperty("sig", out var sg) ? sg.GetString() : null) is var info && VerifySignature(info) ? info : null;
    }

    /// <summary>ECDSA P-256 / SHA-256 check of the manifest entry. Throws if unsigned or invalid.</summary>
    private bool VerifySignature(UpdateInfo info)
    {
        if (string.IsNullOrEmpty(info.Sig)) throw new CryptographicException("Release is not signed; update refused.");
        using var ec = ECDsa.Create();
        ec.ImportFromPem(ReleasePublicKeyPem);
        var msg = $"shadow-release/v1|{_appId}|{info.Version}|{_channel}|{PlatformKey}|{info.Sha256}|{info.Size}";
        var ok = ec.VerifyData(System.Text.Encoding.UTF8.GetBytes(msg), Convert.FromBase64String(info.Sig),
            HashAlgorithmName.SHA256, DSASignatureFormat.Rfc3279DerSequence);
        if (!ok) throw new CryptographicException("Release signature INVALID; update refused.");
        return true;
    }

    public async Task<string> DownloadAsync(UpdateInfo info, IProgress<double>? progress = null, CancellationToken ct = default)
    {
        var dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), _appId, "updater", "staged");
        Directory.CreateDirectory(dir);
        var path = Path.Combine(dir, info.FileName);

        var usePrivate = _token?.Invoke() is not null && info.ApiUrl is not null;
        using var req = usePrivate ? Request(info.ApiUrl!, "application/octet-stream", sendToken: true)
                                   : Request(info.Url, null, sendToken: false);
        using var res = await Http.SendAsync(req, HttpCompletionOption.ResponseHeadersRead, ct);
        res.EnsureSuccessStatusCode();

        using (var sha = SHA256.Create())
        await using (var input = await res.Content.ReadAsStreamAsync(ct))
        await using (var output = File.Create(path))
        {
            var buf = new byte[81920]; long total = 0; int read;
            while ((read = await input.ReadAsync(buf, ct)) > 0)
            {
                await output.WriteAsync(buf.AsMemory(0, read), ct);
                sha.TransformBlock(buf, 0, read, null, 0);
                total += read;
                if (info.Size > 0) progress?.Report((double)total / info.Size);
            }
            sha.TransformFinalBlock(Array.Empty<byte>(), 0, 0);
            var got = Convert.ToHexString(sha.Hash!).ToLowerInvariant();
            if (got != info.Sha256)
            {
                output.Close(); File.Delete(path);
                throw new InvalidDataException("SHA-256 mismatch, update aborted.");
            }
        }
        return path;
    }

    /// <summary>Starts Update-Client.ps1 to apply the staged update after this app exits, then exits.</summary>
    public void ApplyAndExit(string updaterScriptPath, string exeName, string installDir, string currentVersion)
    {
        var args = $"-NoProfile -ExecutionPolicy Bypass -File \"{updaterScriptPath}\" -AppId {_appId} " +
                   $"-ManifestUrl \"{_manifestUrl}\" -Channel {_channel} -CurrentVersion {currentVersion} " +
                   $"-InstallDir \"{installDir}\" -ExeName {exeName} -Policy mandatory";
        Process.Start(new ProcessStartInfo("powershell.exe", args) { UseShellExecute = false, CreateNoWindow = true });
        Environment.Exit(0);
    }

    private HttpRequestMessage Request(string url, string? accept, bool sendToken)
    {
        var req = new HttpRequestMessage(HttpMethod.Get, url);
        req.Headers.UserAgent.Add(new ProductInfoHeaderValue(_appId + "-updater", "1"));
        if (accept is not null) req.Headers.Accept.Add(new MediaTypeWithQualityHeaderValue(accept));
        if (sendToken && url.StartsWith("https://api.github.com/") && _token?.Invoke() is { } t)
        {
            req.Headers.Authorization = new AuthenticationHeaderValue("Bearer", t);
            req.Headers.Add("X-GitHub-Api-Version", "2022-11-28");
        }
        return req;
    }

    private static int Compare(string a, string b)
    {
        static Version V(string s) => Version.Parse(s.Split('-', '+')[0]);
        return V(a).CompareTo(V(b));
    }
}
