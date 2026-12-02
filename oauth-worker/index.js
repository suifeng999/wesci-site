/**
 * Decap CMS <-> GitHub OAuth proxy for Cloudflare Workers.
 *
 * Why: Decap CMS is a static front end and must not hold the GitHub OAuth
 * client_secret. This Worker performs the server-side code <-> token exchange.
 *
 * Flow:
 *   1. CMS opens /auth in a popup.
 *   2. /auth redirects to GitHub. GitHub must call back to THIS worker at
 *      /callback (the URL registered as the OAuth App callback), so the code
 *      never reaches the public site.
 *   3. /callback exchanges code + client_secret for an access token.
 *   4. /callback posts the token back to the CMS opener via postMessage.
 *
 * Secrets (set with: wrangler secret put NAME):
 *   GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET
 * Var (in wrangler.toml): ALLOWED_ORIGIN = https://www.wesci.world
 */

const GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize";
const GITHUB_ACCESS_TOKEN_URL = "https://github.com/login/oauth/access_token";

function corsHeaders(env) {
  const origin = env.ALLOWED_ORIGIN || "https://www.wesci.world";
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Credentials": "true",
  };
}

function json(body, status, env) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", ...corsHeaders(env) },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(env) });
    }

    // Step 1: begin login. Both "/" and "/auth" start the flow.
    if (url.pathname === "/" || url.pathname === "/auth") {
      const targetOrigin = env.ALLOWED_ORIGIN || "https://www.wesci.world";
      const returned = url.searchParams.get("redirect_uri");
      if (returned) {
        try {
          if (new URL(returned).origin !== new URL(targetOrigin).origin) {
            return json({ error: "invalid redirect_uri" }, 400, env);
          }
        } catch (e) {
          return json({ error: "invalid redirect_uri" }, 400, env);
        }
      }
      // GitHub's callback must be this worker's /callback (registered in the
      // OAuth App), not the CMS page.
      const callbackUrl = `${url.origin}/callback`;
      const state = url.searchParams.get("state") || crypto.randomUUID();
      const params = new URLSearchParams({
        client_id: env.GITHUB_CLIENT_ID,
        redirect_uri: callbackUrl,
        scope: "repo,user",
        state,
        allow_signup: "false",
      });
      return Response.redirect(`${GITHUB_AUTHORIZE_URL}?${params.toString()}`, 302);
    }

    // Step 2: GitHub redirects back with ?code=...
    if (url.pathname === "/callback") {
      const code = url.searchParams.get("code");
      if (!code) return json({ error: "missing code" }, 400, env);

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
        return json(
          { error: data.error_description || data.error || "token exchange failed" },
          400,
          env
        );
      }

      // Decap CMS listens for this exact message from the popup opener.
      const message =
        "authorization:github:success:" +
        JSON.stringify({ token: data.access_token, provider: "github" });
      const target = env.ALLOWED_ORIGIN || "https://www.wesci.world";
      const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>Login complete</title></head><body>
<p>Signed in successfully. You can close this window.</p>
<script>
(function () {
  var msg = ${JSON.stringify(message)};
  var target = ${JSON.stringify(target)};
  if (window.opener) { window.opener.postMessage(msg, target); }
  window.close();
})();
<\/script></body></html>`;
      return new Response(html, {
        status: 200,
        headers: { "Content-Type": "text/html; charset=utf-8", ...corsHeaders(env) },
      });
    }

    return json({ error: "not found" }, 404, env);
  },
};
