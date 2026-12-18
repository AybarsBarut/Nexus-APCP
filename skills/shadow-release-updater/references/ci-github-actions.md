# CI publishing from the private source repo

_Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP_

Secrets in the **source** repo:
- `RELEASE_REPO_TOKEN` — fine-grained PAT, only the release repo, Contents: read & write.
- `SHADOW_SIGNING_KEY_PEM` — content of `release-signing.private.pem`.
- Android: `ANDROID_KEYSTORE_B64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`.

```yaml
# .github/workflows/release.yml — Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP
name: release
on:
  push:
    tags: ['v*']
jobs:
  build-windows:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4
      # … build steps producing build/MyApp-Setup.exe …
      - uses: actions/upload-artifact@v4
        with: { name: windows-x64, path: build/MyApp-Setup.exe }

  build-android:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: echo "${{ secrets.ANDROID_KEYSTORE_B64 }}" | base64 -d > release.jks
      # … ./gradlew assembleRelease with signingConfig reading the env vars …
      - uses: actions/upload-artifact@v4
        with: { name: android, path: app/build/outputs/apk/release/app-release.apk }

  publish:
    needs: [build-windows, build-android]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/download-artifact@v4
        with: { path: dist }
      - name: Publish to release repo
        shell: pwsh
        env:
          GH_TOKEN: ${{ secrets.RELEASE_REPO_TOKEN }}
          SHADOW_SIGNING_KEY_PEM: ${{ secrets.SHADOW_SIGNING_KEY_PEM }}
        run: |
          git config --global user.name  "release-bot"
          git config --global user.email "release-bot@users.noreply.github.com"
          gh auth setup-git
          $v = "${{ github.ref_name }}".TrimStart('v')
          pwsh release/Publish-Release.ps1 -AppId myapp -Version $v -ReleaseRepo owner/myapp-releases `
            -Artifacts @{ 'windows-x64' = (Get-ChildItem dist/windows-x64 -File)[0].FullName;
                          'android'     = (Get-ChildItem dist/android -File)[0].FullName } `
            -Notes (git tag -l --format='%(contents)' "${{ github.ref_name }}")
```

`apksigner` is on GitHub's ubuntu runners under `$ANDROID_HOME/build-tools/<ver>/`; add it to
PATH if you want `signerCertSha256` recorded.
