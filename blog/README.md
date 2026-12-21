# Blogger cross-posting (network-enthusiast.blogspot.com)

Each evening the LinkedIn run also writes the day's blog article to `blog/posts/<date>-<slug>.json`
(with its image in `blog/images/`, kept permanently) using `pipeline/blog_post.py`.
The GitHub Action `Publish to Blogger` then creates it on Blogger, scheduled for 08:00 Amsterdam,
the same time as the LinkedIn post. `blog/published.json` records what was posted.

## One-time setup (about 10 minutes, free)

1. **Google Cloud project**: https://console.cloud.google.com/ → create a project (e.g. `blogger-autopost`) →
   APIs & Services → Library → enable **Blogger API v3**.
2. **OAuth consent screen** (Google Auth Platform): User type **External**, app name, your email.
   Then under Audience press **Publish app** so the status is **In production**
   (in "Testing", the token stops working after 7 days).
3. **Credentials** → Create credentials → **OAuth client ID** → type **Web application** →
   Authorized redirect URI: `https://developers.google.com/oauthplayground` → copy the **Client ID** and **Client secret**.
4. **Refresh token**: open https://developers.google.com/oauthplayground → gear icon →
   tick **Use your own OAuth credentials** → paste the Client ID and secret →
   in "Input your own scopes" type `https://www.googleapis.com/auth/blogger` → **Authorize APIs** →
   sign in with the Google account that owns the blog (if it says the app isn't verified: Advanced → Go to app) →
   **Exchange authorization code for tokens** → copy the **Refresh token**.
5. **GitHub secrets**: this repo → Settings → Secrets and variables → Actions → New repository secret, three times:
   `BLOGGER_CLIENT_ID`, `BLOGGER_CLIENT_SECRET`, `BLOGGER_REFRESH_TOKEN`.
6. **Test**: Actions tab → Publish to Blogger → Run workflow. Queued posts from the last 7 days are published
   (past times go live at once, future times are scheduled).

Never paste these values into a chat or commit them to the repo.
