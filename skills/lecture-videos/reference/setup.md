# One-time setup: access to the YouTube channel

About 20 minutes, once per teacher (not per course). Walk the teacher through it step by step:
they do the clicking in the Google Cloud console; you save nothing there for them. Afterwards
nothing is manual except signing in again in the browser: every 7 days while the app is in
Testing (step 3), and on a new computer.

What the teacher creates: a **Google Cloud project** of their own (free; no billing account),
with the **YouTube Data API v3** turned on and an **OAuth client** that lets this skill's script
manage the channel once the teacher has allowed it in the browser.

## The steps

1. **Project.** Open <https://console.cloud.google.com/projectcreate>, signed in with the Google
   account that owns the channel. Name it, e.g., "TeachSkills YouTube". A personal account has no
   organisation: leave Location as "No organization". Create.
2. **The API.** With the new project selected at the top, open
   <https://console.cloud.google.com/apis/library/youtube.googleapis.com> and click **Enable**.
3. **The consent screen.** Menu → **Google Auth platform** → **Branding**
   (<https://console.cloud.google.com/auth/branding>) → **Get started**:
   - App name "lecture-videos", user support email: the teacher's own → Next;
   - Audience: **External** → Next;
   - Contact information: the teacher's email → Next → agree to the user data policy → Continue →
     Create.

   Then:
   - **Data Access** (<https://console.cloud.google.com/auth/scopes>) → **Add or Remove
     Scopes** → find "YouTube Data API v3", `.../auth/youtube.force-ssl` ("See, edit, and
     permanently delete your YouTube videos, ratings, comments and captions"; the one permission
     that covers uploads, playlists and later captions) → Update → **Save**.
   - **Audience** (<https://console.cloud.google.com/auth/audience>) → **Test users** → **Add
     users** → the teacher's own Google account (the one that manages the channel) → Save. Leave
     the publishing status at **Testing**: Google lets an app leave Testing only when its Branding
     page has a public home page and privacy policy (below, "Publishing the app"). In Testing,
     Google ends a sign-in after 7 days, so the teacher signs in again about once a week (step 5,
     half a minute in the browser); the scripts say when.
4. **The client.** Google Auth platform → **Clients**
   (<https://console.cloud.google.com/auth/clients>) → **Create client** → Application type
   **Desktop app**, name "lecture-videos" (leave "Use this client for an AI-powered agent"
   unchecked) → Create. In the dialog that follows, **Download JSON** right away: Google may not
   show the secret again. Save the file as `client_secret.json` in the teacher's private folder
   for this skill, `<private_dir>/lecture-videos/` (`local-config.json` names `private_dir`;
   without it, `~/.claude/teachskills/lecture-videos/`). Never in a repository or a course folder.
5. **Sign in.** Run `uv run <skill folder>/scripts/youtube.py auth` with a 10-minute timeout. A
   browser opens:
   - choose the Google account that owns the channel, and the channel itself if it is a Brand
     Account;
   - "Google hasn't verified this app": **Continue** (or **Advanced** → **Go to lecture-videos
     (unsafe)**). It is the teacher's own app, so this is expected;
   - allow access (tick the YouTube permission if Google shows a checkbox). The script prints the
     channel's name: check with the teacher that it is the right channel.

   The sign-in is stored on this computer only, in
   `~/.claude/teachskills-secrets/lecture-videos/youtube-token.json`, outside any synced folder.
   This step is repeated when the sign-in runs out (every 7 days while the app is in Testing;
   `auth` opens the browser only then) and on a new computer (the client file comes along in the
   private folder).
6. **Test.** `uv run <skill folder>/scripts/youtube.py selftest` uploads a 10-second test clip as
   unlisted, checks that YouTube keeps it unlisted, and deletes it. "OK" means everything works.

Optional, in YouTube Studio:
- **Comments** cannot be set per video through the API. To have them off, set the channel's
  default (Settings → Community → Defaults) and check on the first upload that it took effect.
- **Audience:** Settings → Channel → Advanced settings → "No, set this channel as not made for
  kids". The script also declares each video not made for kids.

## Publishing the app (optional: no weekly sign-in)

Once the app is published ("In production"), a sign-in lasts until the teacher revokes it. But
**Publish app** stays greyed out ("To publish your app, you must complete your configuration on
the Branding page"; hovering over it lists what is missing) until Branding has, besides the app
name and support email:
- an **application home page** that describes the tool (not only a sign-in page);
- an **application privacy policy link**;
- the domain of both under **Authorized domains** (required once the links are in).

Both pages must be public, on a domain the teacher controls: their own website, or a free GitHub
Pages site (`<user>.github.io`). The privacy policy says what the tool does with the account: it
runs on the teacher's computer, uses only the teacher's own channel, and sends nothing
elsewhere. Then Audience → **Publish app** → Confirm, and sign in once more (step 5), so that the
saved sign-in is one without the 7-day limit. Google's verification is still **not** needed for a
tool only the teacher uses: the app stays "unverified", which means a warning at sign-in and at
most 100 users.

## Limits worth knowing

| What | Limit |
|---|---|
| Uploads | 100 per day per project (their own quota since June 2026) |
| Everything else | 10,000 units per day per project: adding to a playlist or updating a video costs 50, listing 1, deleting 50. A lecture uses well under 100. |
| Size | 256 GB per file |
| Length | over 15 minutes needs a verified channel (phone number; <https://www.youtube.com/verify>) |

The daily quotas reset at midnight Pacific time.

## If uploads come back private

From July 2020, YouTube locked every video uploaded through an API project that had not passed
its compliance audit as **private**. Google's reference for uploads (`videos.insert`, updated
October 2026) now says the opposite: "Videos uploaded from unverified API projects are not
restricted to private viewing mode." The change has no entry in the API's revision history, so
`selftest` checks it on the teacher's own channel, and `upload` warns if a video still comes back
private. If that happens:

1. Stop uploading through the API, and tell the teacher.
2. **The way around it, no audit needed:** the teacher uploads the files in YouTube Studio
   (drag and drop; first set Settings → Upload defaults: visibility Unlisted, category
   Education, the course language). Then run `youtube.py adopt`: it finds the uploads by file name
   (or by the title Studio gives them, the file name), sets their title, description and
   settings, and adds them to the playlist. Everything else in the workflow stays the same.
3. **To lift the restriction**, the teacher can apply for YouTube's audit with the "YouTube API
   Services – Audit and Quota Extension Form" (<https://support.google.com/youtube/contact/yt_api_form>).
   It takes weeks.
4. A video already locked as private cannot be unlocked: upload it again in Studio (then
   `adopt`), and delete the locked copy.
