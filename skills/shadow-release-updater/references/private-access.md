# Private release repo access

_Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP_

The **source** repo is private in Shadow mode. The **release** repo can be public or private.

| Option | How clients read | Risk | Recommend when |
|---|---|---|---|
| **A. Public release repo** (default) | `raw.githubusercontent.com` + `browser_download_url`, no token | Binaries and changelog are public (code is not) | Almost always |
| **B. Private repo + proxy** | Client → your proxy (Cloudflare Worker / small FastAPI) → GitHub API with a server-side token. Proxy can check a license key/device ID. | Proxy upkeep | Paid/closed-distribution apps |
| **C. Private repo + token in client** | GitHub API with a fine-grained PAT: *only* this repo, *Contents: read-only*, expiry set | Token can be extracted from the binary → anyone can download your binaries (cannot push: read-only) | Internal tools, small trusted user groups |

Never ship a token with write scope. Never ship the release **signing private key**.

Release signing (see `signing.md`) protects integrity in all three options: even if someone
can read or mirror the repo, they cannot publish a release the app accepts.

### Proxy sketch (Cloudflare Worker)

```js
// Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    const gh = u.pathname === "/manifest.json"
      ? `https://api.github.com/repos/${env.REPO}/contents/manifest.json`
      : u.pathname.startsWith("/asset/") ? `https://api.github.com/repos/${env.REPO}/releases/assets/${u.pathname.split("/")[2]}` : null;
    if (!gh) return new Response("not found", { status: 404 });
    // optional: validate req.headers.get("X-License") here
    return fetch(gh, { headers: {
      Authorization: `Bearer ${env.GH_TOKEN}`, "User-Agent": "shadow-release-proxy", "X-GitHub-Api-Version": "2022-11-28",
      Accept: u.pathname === "/manifest.json" ? "application/vnd.github.raw" : "application/octet-stream" } });
  }
};
```
Clients then use `https://<worker>/manifest.json` and rewrite `apiUrl` → `https://<worker>/asset/<id>`.
