/**
 * Cloudflare Pages Function: /oauth/callback
 * Step 2 of Decap CMS <-> GitHub OAuth proxy.
 *
 * GitHub sends the user back here with ?code=... after authorization.
 * This function exchanges the code for an access token and posts it back
 * to the CMS opener.
 *
 * Secret handling: GITHUB_CLIENT_SECRET is read from the Pages environment
 * variable (a Pages "secret"). If it is not set, the request is proxied to
 * the already-deployed OAuth Worker, which holds the secret. This keeps the
 * secret out of the public GitHub repository in all cases.
 */
const CLIENT_ID = "Ov23liHTVFDcLk5qEhXg";
const GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token";
const TARGET_ORIGIN = "https://www.wesci.world";
const FALLBACK_WORKER = "https://wesci-cms-auth.zding-f91.workers.dev/callback";

function completionHtml(message) {
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><title>Login complete</title></head><body>
<p>Signed in successfully. You can close this window.</p>
<script>
(function () {
  var msg = ${JSON.stringify(message)};
  var target = ${JSON.stringify(TARGET_ORIGIN)};
  if (window.opener) { window.opener.postMessage(msg, target); }
  window.close();
})();
<\/script></body></html>`;
}

function htmlResponse(body, status) {
  return new Response(body, {
    status: status || 200,
    headers: { "Content-Type": "text/html; charset=utf-8" },
  });
}

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const code = url.searchParams.get("code");
  if (!code) {
    return htmlResponse("<p>Missing authorization code. Please close this window and try again.</p>", 400);
  }

  const secret = context.env && context.env.GITHUB_CLIENT_SECRET;

  // Preferred path: exchange directly using the Pages secret.
  if (secret) {
    const res = await fetch(GITHUB_TOKEN_URL, {
      method: "POST",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
        "User-Agent": "wesci-cms-auth",
      },
      body: JSON.stringify({
        client_id: CLIENT_ID,
        client_secret: secret,
        code: code,
      }),
    });
    const data = await res.json();
    if (data.error || !data.access_token) {
      return htmlResponse(
        "<p>Login failed: " +
          String(data.error_description || data.error || "token exchange failed") +
          "</p>",
        400
      );
    }
    const message =
      "authorization:github:success:" +
      JSON.stringify({ token: data.access_token, provider: "github" });
    return htmlResponse(completionHtml(message));
  }

  // Fallback path: let the existing Worker perform the exchange. The call is
  // made inside Cloudflare's network, so mainland connectivity is irrelevant.
  // If the upstream does not return a Decap CMS success message, surface a
  // clear error instead of forwarding arbitrary HTML (e.g. "Hello World!"),
  // which otherwise leaves the CMS popup waiting forever.
  try {
    const upstream = new URL(FALLBACK_WORKER);
    upstream.searchParams.set("code", code);
    const res = await fetch(upstream.toString(), { method: "GET" });
    const body = await res.text();
    const expectedPrefix = "authorization:github:success:";
    if (!body || body.indexOf(expectedPrefix) < 0) {
      return htmlResponse(
        "<p>Login service is not configured correctly (missing GitHub secret). " +
          "Please ask the site administrator to set the GITHUB_CLIENT_SECRET " +
          "secret on this Pages project, then try again.</p>",
        500
      );
    }
    return new Response(body, {
      status: res.status,
      headers: { "Content-Type": "text/html; charset=utf-8" },
    });
  } catch (e) {
    return htmlResponse("<p>Login service unavailable. Please try again later.</p>", 502);
  }
}
