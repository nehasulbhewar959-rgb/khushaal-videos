# Khushaal Fortune DM Bot — setup (official, Meta-approved route)

This bot uses ONLY the official Instagram API with Instagram Login.
No password, no scraping, no fake logins — Instagram sees a registered app that you own,
with the exact permissions you approve. This is the same method ManyChat / LinkDM use.

## 1. Create the Meta app (free)
1. Go to developers.facebook.com → My Apps → Create app → use case **"Manage messaging & content on Instagram"**.
2. Add product **Instagram → API setup with Instagram login**.
3. Add your account @khushaal.archive_ and generate an access token.
4. Permissions needed (nothing more):
   - `instagram_business_basic` – read your own posts and comments
   - `instagram_business_manage_comments` – reply to comments
   - `instagram_business_manage_messages` – send the DM

## 2. Make it legal for everyone (App Review)
While the app is in *Development* mode it can only DM people added as testers.
To DM everyone, submit **App Review** for `instagram_business_manage_messages` and
`instagram_business_manage_comments`:
- Privacy policy URL: link to `PRIVACY.md` (raw GitHub link is fine).
- Data deletion: instructions are in `PRIVACY.md`.
- Use case text: "When a user comments on our reel, we send one private reply asking them to follow
  and reply DONE. When they reply, we check follow status (is_user_follow_business) and send one
  motivational message. Users always start the conversation; we never send unsolicited DMs."
- Screen recording of the flow (comment → DM → reply DONE → message).
Meta may ask for business verification. Then switch the app to **Live**.

## 3. Turn it on
GitHub repo → Settings → Secrets → Actions → add `IG_TOKEN` (the token from step 1).
Optional: `GH_PAT` (fine-grained token, "Secrets: write" on this repo) so the token auto-refreshes weekly.
The bot then runs every 5 minutes for free (GitHub Actions is unlimited on public repos).

## Rules the bot follows (keeps the account safe)
- Only replies to people who commented or messaged first (Instagram's 7-day / 24-hour windows).
- One ask per person per hour, never repeats a fortune to the same person.
- Edit messages in `config.json`, fortunes in `fortunes.txt`.
