/**
 * Decap CMS <-> GitHub OAuth proxy for Cloudflare Workers.
 *
 * Why: Decap CMS is a static front end and must not hold the GitHub OAuth
 * client_secret. This Worker performs the server-side code <-> token exchange.
 *
 * Based on the standard decap-cms OAuth proxy flow. Deploy as a Cloudflare
 * Worker, then set the CMS config `auth_endpoint` to this Worker's URL.
 *
 * Required Worker secrets (set with: wrangler secret put NAME):
 *   GITHUB_CLIENT_ID     - from the GitHub OAuth App
 *   GITHUB_CLIENT_SECRET - from the GitHub OAuth App
 *
 * Required Worker vars (in wrangler.toml [vars]):
 *   ALLOWED_ORIGIN  - https://www.wesci.world
 */

const GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize";
const GITHUB_ACCESS_TOKEN_URL = "https://github.com/login/oauth/access_token";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "https://www.wesci.world",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Access-Control-Allow-Credentials": "true",
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", ...CORS_HEADERS },
  });
}

function base64urlEncode(str) {
  return btoa(str).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

async function sha256(message) {
  const msgBuffer = new TextEncoder().encode(message);
  const hashBuffer = await crypto.subtle.digest("SHA-256", msgBuffer);
  return [...new Uint8Array(hashBuffer)]
    .map((b) => String.fromCharCode(b))
    .join("");
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    // Step 1: CMS redirects the browser here to begin login.
    if (url.pathname === "/auth") {
      const redirectUri = url.searchParams.get("redirect_uri");
      const state = url.searchParams.get("state") || base64urlEncode(crypto.randomUUID());
      if (!redirectUri || !redirectUri.startsWith(env.ALLOWED_ORIGIN)) {
        return json({ error: "invalid redirect_uri" }, 400);
      }
      const params = new URLSearchParams({
        client_id: env.GITHUB_CLIENT_ID,
        redirect_uri: redirectUri,
        scope: "repo,user",
        state,
        allow_signup: "false",
      });
      return Response.redirect(`${GITHUB_AUTHORIZE_URL}?${params.toString()}`, 302);
    }

    // Step 2: GitHub redirects back here with ?code=...&state=...
    // The configured OAuth callback URL in GitHub must point here + /callback.
    if (url.pathname === "/callback") {
      const code = url.searchParams.get("code");
      if (!code) return json({ error: "missing code" }, 400);

      const res = await fetch(GITHUB_ACCESS_TOKEN_URL, {
        method: "POST",
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
          "User-Agent": "wesci-cms-auth",
        },
        body: JSON.stringify({
          client_id: env.GITHUB_CLIENT_ID,
          client_secret: env.GITHUB_CLIENT_SECRET,
          code,
        }),
      });
      const data = await res.json();
      if (data.error || !data.access_token) {
        return json({ error: data.error_description || data.error || "token exchange failed" }, 400);
      }

      // Render a tiny HTML page that posts the token back to the CMS opener
      // via window.opener, which is what Decap CMS expects.
      const token = JSON.stringify({ token: data.access_token, provider: "github" });
      const html = `<!DOCTYPE html><html><body><script>
        (function(){
          var msg = ${token};
          if (window.opener) {
            window.opener.postMessage('authorization:github:success:' + JSON.stringify(msg), '${env.ALLOWED_ORIGIN}');
          }
          window.close();
        })();
      <\/script></body></html>`;
      return new Response(html, {
        status: 200,
        headers: { "Content-Type": "text/html; charset=utf-8", ...CORS_HEADERS },
      });
    }

    return json({ error: "not found" }, 404);
  },
};
