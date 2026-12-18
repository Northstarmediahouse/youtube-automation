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

## Sign in each channel (once per channel)

Do this on **your own computer** (the sign-in opens a browser, so it can't run in a cloud session):

```
git clone https://github.com/Northstarmediahouse/youtube-automation && cd youtube-automation
pip install -r requirements.txt
# put the OAuth file from step 5 at secrets/client_secret.json
python -m pipeline youtube-login african-history
python -m pipeline youtube-login business-money-docs
```

In Google's account chooser, pick the **channel** (the Brand Account), not just your Gmail.
The pipeline checks the channel and refuses if it doesn't match channel.yaml: by `channel_id`
when one is set (Quiet Wealth: `UCLb1d_XFiUx65Z84dCExm-w`), otherwise by `handle`. The ID never
changes, so a later handle change won't break uploads.
Each sign-in is saved as `secrets/youtube_token_<channel>.json` (git-ignored; treat it like a password).

To upload from a cloud session, add the file's contents as an environment variable in the
environment settings (never paste it in chat):
`YOUTUBE_TOKEN_AFRICAN_HISTORY` and `YOUTUBE_TOKEN_BUSINESS_MONEY_DOCS`.

## Uploading

```
python -m pipeline upload <channel> <NNN> --prepare-only --at 2027-01-05   # text + STUDIO.md only
python -m pipeline upload <channel> <NNN> --at 2027-01-05                  # after the audit
python -m pipeline upload <channel> <NNN> --private                        # test upload, any time
```

- `upload/youtube.yaml` holds the title, description (summary, chapters, sources, credits,
  disclaimer), tags and each Short's text. Edit it; your edits are kept.
- **Before the audit passes**, API uploads are locked private for good, so the command refuses a
  scheduled upload. Use `upload/STUDIO.md`: the same text as a step-by-step checklist for YouTube Studio.
  When the audit passes, set `upload.api_audited: true` in channel.yaml.
- Shorts are scheduled 24, 48 and 72 hours after the long video (`upload.shorts_offsets_hours`),
  so their "Full story" link works the moment they go out.
- One long video + 3 Shorts + thumbnail + captions is about 6,900 quota units, and both channels
  share the 10,000 a day. If the quota runs out mid-way, progress is saved: run the same command
  the next day and it carries on. Ask for more quota in the audit form.
- Not possible through the API, so do these in Studio: thumbnail Test & compare (B and C),
  end screens, pinned comments, the Shorts "Related video" link.
