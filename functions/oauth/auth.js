/**
 * Cloudflare Pages Function: /oauth/auth
 * Step 1 of Decap CMS <-> GitHub OAuth proxy.
 *
 * The CMS opens this URL in a popup. We redirect the browser to GitHub's
 * authorization page. GitHub then calls back to /oauth/callback on the SAME
 * domain (www.wesci.world), which is fast and reliable in mainland China.
 */
const CLIENT_ID = "Ov23liHTVFDcLk5qEhXg";
const GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize";
const CALLBACK_URL = "https://www.wesci.world/oauth/callback";

export function onRequest(context) {
  const url = new URL(context.request.url);
  const state = url.searchParams.get("state") || crypto.randomUUID();

  const params = new URLSearchParams({
    client_id: CLIENT_ID,
    redirect_uri: CALLBACK_URL,
    scope: "repo,user",
    state: state,
    allow_signup: "false",
  });

  return Response.redirect(`${GITHUB_AUTHORIZE_URL}?${params.toString()}`, 302);
}
