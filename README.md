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
| `oauth-worker/` | Cloudflare Worker for the GitHub OAuth token exchange |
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

## Before the CMS can go live

Two values must be filled in (see `docs/GITHUB_SETUP.md`):

1. `admin/config.yml` — replace `<WORKER_SUBDOMAIN>` in `auth_endpoint` with the
   deployed OAuth Worker's subdomain, and confirm `repo:` matches your account.
2. The OAuth Worker secrets `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` must be
   set in Cloudflare. They are never stored in this repository.
