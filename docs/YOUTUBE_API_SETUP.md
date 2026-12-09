# YouTube Data API setup (do this Dec 11; the audit is the slow part)

1. Go to console.cloud.google.com and create a project, e.g. "northstar-yt-pipeline".
2. APIs & Services → Library → enable **YouTube Data API v3**.
3. Credentials → Create credentials → **API key**. Restrict it to YouTube Data API v3.
   This is `YOUTUBE_API_KEY` (research only).
4. OAuth consent screen → External → add yourself as a test user.
   Scopes: `youtube.upload`, `youtube.force-ssl` (for the AI-content flag and thumbnails).
5. Credentials → Create credentials → **OAuth client ID** → Desktop app.
   Download the JSON and save it as `secrets/client_secret.json` (git-ignored).
6. **Apply for the API audit right away**: search "YouTube API Services Audit and Quota
   Extension Form". Until approved, videos uploaded through the API stay private.
   Fallback for the launch batch: schedule in YouTube Studio by hand, or via vidIQ.

Quota: 10,000 units/day by default. One upload costs about 1,600, so about 6 uploads/day.
Enough for this plan (about 12 uploads/week across both channels).
