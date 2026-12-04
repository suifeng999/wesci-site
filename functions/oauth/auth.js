/**
 * Cloudflare Pages Function: /oauth/auth
 *
 * Decap CMS GitHub backend uses the Netlify OAuth popup protocol:
 *   1. CMS opens this page in a popup.
 *   2. This page postMessages "authorizing:github" to window.opener.
 *   3. CMS replies with the same message; only then we navigate to GitHub.
 *   4. GitHub calls back to /oauth/callback, which posts the token back.
 *
 * IMPORTANT: postMessage origin must equal `base_url` in config.yml, which is
 * https://www.wesci.world. This page is served from that exact origin.
 */
const CLIENT_ID = "Ov23liHTVFDcLk5qEhXg";
const ORIGIN = "https://www.wesci.world";
const GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize";
const CALLBACK_URL = "https://www.wesci.world/oauth/callback";

export function onRequest() {
  const state = crypto.randomUUID();
  const params = new URLSearchParams({
    client_id: CLIENT_ID,
    redirect_uri: CALLBACK_URL,
    scope: "repo,user",
    state: state,
    allow_signup: "false",
  });
  const githubUrl = `${GITHUB_AUTHORIZE_URL}?${params.toString()}`;

  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>Connecting to GitHub</title></head><body>
<p>Connecting to GitHub, please wait...</p>
<script>
(function () {
  var origin = ${JSON.stringify(ORIGIN)};
  var githubUrl = ${JSON.stringify(githubUrl)};
  window.addEventListener("message", function (event) {
    if (event.origin === origin && event.data === "authorizing:github") {
      window.location.href = githubUrl;
    }
  });
  if (window.opener) {
    window.opener.postMessage("authorizing:github", origin);
  } else {
    document.body.innerHTML = "<p>This page must be opened from the WESCI site admin.</p>";
  }
})();
<\/script></body></html>`;

  return new Response(html, {
    status: 200,
    headers: { "Content-Type": "text/html; charset=utf-8" },
  });
}
