# WESCI website repository

Static bilingual website for the World Academy of Ecology Sciences, with a
Decap CMS browser editor. Editing a page in the CMS commits a change to
`content/`; Cloudflare Pages rebuilds the site and publishes it within 1–2
minutes. No server-side runtime is needed for the public website.

## Layout

| Path | Purpose |
|---|---|
| `build_site.py` | Generator: reads `content/*.json`, writes the 20 HTML pages |
| `content/en/*.json` | Official English page content (10 files) |
| `content/zh/*.json` | Chinese translation content (10 files) |
| `admin/` | Decap CMS editor (`index.html`) and its `config.yml` |
| `oauth-worker/` | Legacy Cloudflare Worker for GitHub OAuth token exchange (not used by the live site) |
| `functions/oauth/` | Live login endpoints on the site's own domain: `auth.js` (handshake) and `callback.js` (token exchange) |
| `assets/` | CSS, JavaScript and the WESCI logo |
| `validate_site.py` | Self-check for links, assets and content red lines |

English is the official collection. Chinese is an unofficial translation; where
the two differ, the English original prevails.

## How publishing works

1. Editor opens `https://www.wesci.world/admin/` and signs in with GitHub.
2. Editor changes a page and clicks **Publish**. Decap CMS commits JSON to this
   repository on branch `main`.
3. Cloudflare Pages detects the commit, runs the build command below, and
   republishes the site.

## Cloudflare Pages build settings

- **Framework preset:** None (static / other)
- **Build command:** `python build_site.py`
- **Build output directory:** `/` (repository root)
- **Root directory:** `/` (repository root)

The generator uses only the Python standard library, so no dependency install
step is required.

## Local preview

```bash
python build_site.py
python validate_site.py
```

Then serve the directory with any static server, e.g. `python -m http.server`.

## CMS authentication setup

Login uses Decap CMS's GitHub backend with a Pages Functions OAuth proxy on the
site's own domain (`www.wesci.world`), so it works reliably in mainland China.

1. `admin/config.yml` sets `base_url: https://www.wesci.world`,
   `auth_endpoint: oauth/auth`, `site_domain: www.wesci.world`, plus the public
   OAuth App client ID.
2. GitHub OAuth App **Redirect URI** must be
   `https://www.wesci.world/oauth/callback`.
3. A Pages **secret** named `GITHUB_CLIENT_SECRET` must be set on the `wesci`
   Pages project (Settings → Variables and secrets → Add → Secret, Production).
   `callback.js` reads it from `context.env`; it is never stored in this repo.
   Adding or changing the secret requires a redeploy to take effect.
4. If the secret is missing, `/oauth/callback` returns a clear error message
   instead of silently waiting. Diagnose with:
   `curl https://www.wesci.world/oauth/callback?code=test`

Secrets are never committed to this public repository.
