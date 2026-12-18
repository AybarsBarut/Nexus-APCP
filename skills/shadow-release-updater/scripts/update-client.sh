#!/usr/bin/env bash
# ==========================================================
#  Update System developed for Nexus-APCP
#  https://github.com/AybarsBarut/Nexus-APCP
#  nexus-apcp · shadow-release-updater · update-client.sh
# ==========================================================
# Linux / macOS client updater. Same manifest and policy rules as Update-Client.ps1.
#
# Usage:
#   update-client.sh --app myapp --manifest URL --current 1.3.2 --install-dir /opt/myapp \
#                    [--exe myapp] [--platform linux-x64] [--channel stable] \
#                    [--policy mandatory|prompted|manual|silent] [--token-env MYAPP_TOKEN] [--check-only] \
#                    [--pubkey /opt/myapp/release-signing.public.pem]   # enables signature verification (needs openssl)
# Exit codes: 0 up to date/declined · 10 installed · 11 staged · 20 available (--check-only) · 1 error
set -euo pipefail
SIGNATURE="Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP"

PUBKEY="" APP="" MANIFEST="" CURRENT="" INSTALL_DIR="" EXE="" CHANNEL="stable" POLICY="prompted" TOKEN_ENV="" CHECK_ONLY=0
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) PLATFORM="linux-x64" ;; Linux-aarch64) PLATFORM="linux-arm64" ;;
  Darwin-arm64) PLATFORM="macos-arm64" ;; Darwin-x86_64) PLATFORM="macos-x64" ;; *) PLATFORM="unknown" ;;
esac
while [[ $# -gt 0 ]]; do
  case "$1" in
    --app) APP="$2"; shift 2 ;; --manifest) MANIFEST="$2"; shift 2 ;; --current) CURRENT="$2"; shift 2 ;;
    --install-dir) INSTALL_DIR="$2"; shift 2 ;; --exe) EXE="$2"; shift 2 ;; --platform) PLATFORM="$2"; shift 2 ;;
    --channel) CHANNEL="$2"; shift 2 ;; --policy) POLICY="$2"; shift 2 ;; --token-env) TOKEN_ENV="$2"; shift 2 ;;
    --check-only) CHECK_ONLY=1; shift ;; --pubkey) PUBKEY="$2"; shift 2 ;; *) echo "unknown arg $1" >&2; exit 1 ;;
  esac
done
[[ -n "$APP" && -n "$MANIFEST" && -n "$CURRENT" && -n "$INSTALL_DIR" ]] || { echo "missing required args" >&2; exit 1; }
command -v python3 >/dev/null || { echo "python3 required" >&2; exit 1; }

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/$APP/updater"; mkdir -p "$DATA_DIR"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$DATA_DIR/updater.log"; }

AUTH=(); TOKEN=""
if [[ -n "$TOKEN_ENV" ]]; then TOKEN="${!TOKEN_ENV:-}"; fi
[[ -n "$TOKEN" ]] && AUTH=(-H "Authorization: Bearer $TOKEN" -H "X-GitHub-Api-Version: 2022-11-28")
ACCEPT=(); [[ "$MANIFEST" == https://api.github.com/* ]] && ACCEPT=(-H "Accept: application/vnd.github.raw")

MJSON="$(curl -fsSL "${AUTH[@]}" "${ACCEPT[@]}" "$MANIFEST")"
# Extract fields with python (no jq dependency). Prints: latest|minSupported|mandatory|file|url|apiUrl|sha256|size|sig|notes
INFO="$(MJSON="$MJSON" python3 - "$APP" "$CHANNEL" "$PLATFORM" <<'PY'
import json, os, sys
app, ch, plat = sys.argv[1:4]
m = json.loads(os.environ["MJSON"])
c = m["apps"][app]["channels"][ch]
r = c["releases"][c["latest"]]
a = r.get("assets", {}).get(plat, {})
notes = (r.get("notes") or "").replace("\n", " ").replace("|", "/")
print("|".join(str(x) for x in [c["latest"], c.get("minSupportedVersion") or "", str(r.get("mandatory", False)).lower(),
      a.get("file",""), a.get("url",""), a.get("apiUrl",""), a.get("sha256","").lower(), a.get("size",""), a.get("sig",""), notes]))
PY
)"
IFS='|' read -r LATEST MINV REL_MANDATORY FILE URL APIURL SHA SIZE SIG NOTES <<<"$INFO"

ver_lt() { [[ "$1" != "$2" ]] && [[ "$(printf '%s\n%s\n' "${1%%[-+]*}" "${2%%[-+]*}" | sort -V | head -n1)" == "${1%%[-+]*}" ]]; }
log "Current $CURRENT, latest $LATEST ($CHANNEL, $PLATFORM)"
ver_lt "$CURRENT" "$LATEST" || { log "Up to date."; exit 0; }
[[ -n "$FILE" ]] || { log "No asset for $PLATFORM."; exit 0; }

if [[ -n "$PUBKEY" ]]; then
  [[ -n "$SIG" ]] || { log "Release is not signed but signed updates are required. Aborted."; exit 1; }
  TMPV="$(mktemp -d)"
  printf '%s' "shadow-release/v1|$APP|$LATEST|$CHANNEL|$PLATFORM|$SHA|$SIZE" > "$TMPV/msg"
  printf '%s' "$SIG" | openssl base64 -d -A > "$TMPV/sig"
  if openssl dgst -sha256 -verify "$PUBKEY" -signature "$TMPV/sig" "$TMPV/msg" >/dev/null 2>&1; then
    log "Signature OK"; rm -rf "$TMPV"
  else
    rm -rf "$TMPV"; log "Release signature INVALID. Update aborted."; exit 1
  fi
else
  log "Warning: no --pubkey; release signature not verified."
fi

MANDATORY=0
[[ "$POLICY" == "mandatory" || "$REL_MANDATORY" == "true" ]] && MANDATORY=1
[[ -n "$MINV" ]] && ver_lt "$CURRENT" "$MINV" && MANDATORY=1
[[ $CHECK_ONLY -eq 1 ]] && { log "Update available: $LATEST (mandatory=$MANDATORY)"; exit 20; }

if [[ $MANDATORY -eq 0 && ( "$POLICY" == "prompted" || "$POLICY" == "manual" ) ]]; then
  read -r -p "$APP $LATEST is available. $NOTES — update now? [y/N] " ans
  [[ "$ans" =~ ^[Yy]$ ]] || { log "User postponed."; exit 0; }
fi

DL="$DATA_DIR/$FILE"
if [[ -n "$TOKEN" && -n "$APIURL" ]]; then
  curl -fL "${AUTH[@]}" -H "Accept: application/octet-stream" -o "$DL" "$APIURL"
else
  curl -fL -o "$DL" "$URL"
fi
if command -v sha256sum >/dev/null; then GOT="$(sha256sum "$DL" | cut -d' ' -f1)"; else GOT="$(shasum -a 256 "$DL" | cut -d' ' -f1)"; fi
[[ "$GOT" == "$SHA" ]] || { rm -f "$DL"; log "SHA-256 mismatch. Update aborted."; exit 1; }
log "Downloaded and verified $FILE"

if [[ "$POLICY" == "silent" && $MANDATORY -eq 0 ]]; then
  echo "$LATEST|$DL|$GOT" > "$DATA_DIR/staged"; log "Staged $LATEST."; exit 11
fi

[[ -n "$EXE" ]] && pkill -x "$EXE" 2>/dev/null || true
BAK="$DATA_DIR/backup"; rm -rf "$BAK"; cp -a "$INSTALL_DIR" "$BAK"
rollback() { log "Install failed, rolling back."; rm -rf "$INSTALL_DIR"; cp -a "$BAK" "$INSTALL_DIR"; exit 1; }
case "$FILE" in
  *.tar.gz|*.tgz) tar -xzf "$DL" -C "$INSTALL_DIR" || rollback ;;
  *.zip) unzip -o -q "$DL" -d "$INSTALL_DIR" || rollback ;;
  *.AppImage) install -m 755 "$DL" "$INSTALL_DIR/${EXE:-$FILE}" || rollback ;;
  *) log "Unsupported asset type: $FILE (use tar.gz/zip/AppImage)"; exit 1 ;;
esac
rm -f "$DL"
log "Updated to $LATEST. $SIGNATURE"
[[ -n "$EXE" && -x "$INSTALL_DIR/$EXE" ]] && (nohup "$INSTALL_DIR/$EXE" >/dev/null 2>&1 &)
exit 10
