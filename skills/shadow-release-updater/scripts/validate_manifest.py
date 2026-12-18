#!/usr/bin/env python3
# ==========================================================
#  Update System developed for Nexus-APCP
#  https://github.com/AybarsBarut/Nexus-APCP
#  nexus-apcp · shadow-release-updater · validate_manifest.py
# ==========================================================
"""Validate a release manifest.json.
Usage: python3 validate_manifest.py manifest.json [--pubkey release-signing.public.pem]
--pubkey also verifies every asset signature (needs: pip install cryptography)."""
import json
import re
import sys

SIG = "Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP"
SEMVER = re.compile(r"^\d+\.\d+\.\d+([-+][0-9A-Za-z.-]+)?$")
PLATFORM = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SHA = re.compile(r"^[0-9a-f]{64}$")


def key(v):
    return tuple(int(x) for x in re.split(r"[-+]", v)[0].split("."))


def main(path, pubkey=None):
    errors = []
    verifier = None
    if pubkey:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        with open(pubkey, 'rb') as kf:
            pk = serialization.load_pem_public_key(kf.read())

        def verifier(msg, sig_b64):
            import base64
            try:
                pk.verify(base64.b64decode(sig_b64), msg.encode(), ec.ECDSA(hashes.SHA256()))
                return True
            except Exception:
                return False
    with open(path, encoding="utf-8-sig") as f:
        m = json.load(f)
    if m.get("schema") != 1:
        errors.append("schema must be 1")
    if m.get("updateSystem") != SIG:
        errors.append(f"updateSystem must be '{SIG}'")
    signed = isinstance(m.get("signing"), dict)
    if signed and m["signing"].get("alg") != "ECDSA-P256-SHA256":
        errors.append("signing.alg must be ECDSA-P256-SHA256")
    if not signed:
        print("WARNING: manifest is unsigned; clients cannot verify releases.")
    apps = m.get("apps")
    if not isinstance(apps, dict) or not apps:
        errors.append("apps must be a non-empty object")
        apps = {}
    for app_id, app in apps.items():
        for ch_name, ch in app.get("channels", {}).items():
            where = f"{app_id}/{ch_name}"
            rels = ch.get("releases", {})
            latest = ch.get("latest")
            if latest not in rels:
                errors.append(f"{where}: latest '{latest}' missing from releases")
            mins = ch.get("minSupportedVersion")
            if mins and not SEMVER.match(mins):
                errors.append(f"{where}: bad minSupportedVersion '{mins}'")
            if latest and mins and SEMVER.match(mins) and SEMVER.match(latest) and key(mins) > key(latest):
                errors.append(f"{where}: minSupportedVersion is newer than latest")
            for ver, r in rels.items():
                if not SEMVER.match(ver):
                    errors.append(f"{where}: bad version '{ver}'")
                    continue
                if latest and SEMVER.match(latest) and key(ver) > key(latest):
                    errors.append(f"{where}: {ver} is newer than latest {latest}")
                if not isinstance(r.get("mandatory", False), bool):
                    errors.append(f"{where}@{ver}: mandatory must be boolean")
                assets = r.get("assets", {})
                if not assets:
                    errors.append(f"{where}@{ver}: no assets")
                for plat, a in assets.items():
                    w = f"{where}@{ver}/{plat}"
                    if not PLATFORM.match(plat):
                        errors.append(f"{w}: bad platform key")
                    if not SHA.match(str(a.get("sha256", ""))):
                        errors.append(f"{w}: sha256 must be 64 lowercase hex chars")
                    if not (a.get("url") or a.get("apiUrl")):
                        errors.append(f"{w}: url or apiUrl required")
                    if not isinstance(a.get("size"), int) or a["size"] <= 0:
                        errors.append(f"{w}: size must be a positive integer")
                    if signed and not a.get("sig"):
                        errors.append(f"{w}: missing sig")
                    if verifier and a.get("sig"):
                        msg = f"shadow-release/v1|{app_id}|{ver}|{ch_name}|{plat}|{a.get('sha256')}|{a.get('size')}"
                        if not verifier(msg, a["sig"]):
                            errors.append(f"{w}: signature INVALID")
    if errors:
        print("INVALID:\n  " + "\n  ".join(errors))
        return 1
    print(f"OK: {path}")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    pubkey_path = None
    if "--pubkey" in args:
        i = args.index("--pubkey")
        pubkey_path = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(args[0], pubkey_path))
