"""Khushaal fortune-cookie DM bot (free, open source, runs on GitHub Actions).

Flow
1. Someone comments on a recent reel (any comment, or one of KEYWORDS).
2. Bot sends them a private DM: "Follow me, then reply DONE to unlock your message".
3. When they reply, the bot checks if they follow @khushaal.archive_.
   - Following  -> sends a random positive "fortune cookie" message (never the same one twice to a person).
   - Not yet    -> reminds them to follow and reply DONE again.

Uses only the official Instagram API (Instagram Login). Needs secret IG_TOKEN.
"""
import json, os, random, sys, time, pathlib
import urllib.request, urllib.parse

API = "https://graph.instagram.com/" + os.environ.get("IG_API_VERSION", "v22.0")
TOKEN = os.environ.get("IG_TOKEN", "")
HERE = pathlib.Path(__file__).parent
STATE = HERE / "state.json"
CFG = json.loads((HERE / "config.json").read_text())
FORTUNES = [l.strip() for l in (HERE / "fortunes.txt").read_text().splitlines() if l.strip()]


def call(method, path, params=None, body=None):
    params = dict(params or {}, access_token=TOKEN)
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("API error", method, path, e.code, e.read()[:300])
        return {}


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"seen_comments": [], "users": {}, "last_msg": {}}


def send_dm(recipient, text):
    return call("POST", "me/messages", body={"recipient": recipient, "message": {"text": text}})


def wants(comment_text):
    kws = [k.lower() for k in CFG.get("keywords", [])]
    return not kws or "*" in kws or any(k in comment_text.lower() for k in kws)


def handle_comments(st, my_id):
    media = call("GET", "me/media", {"fields": "id,timestamp", "limit": CFG.get("recent_posts", 10)}).get("data", [])
    for m in media:
        comments = call("GET", f"{m['id']}/comments", {"fields": "id,text,from,timestamp", "limit": 50}).get("data", [])
        for c in comments:
            cid = c["id"]
            if cid in st["seen_comments"]:
                continue
            st["seen_comments"].append(cid)
            frm = c.get("from", {})
            uid = frm.get("id")
            if not uid or uid == my_id or not wants(c.get("text", "")):
                continue
            u = st["users"].setdefault(uid, {"username": frm.get("username", ""), "got": [], "status": "new"})
            if u["status"] in ("asked", "unlocked") and time.time() - u.get("t", 0) < 3600:
                continue  # don't spam someone who commented twice
            r = send_dm({"comment_id": cid}, CFG["ask_follow"])
            if r:
                u["status"], u["t"] = "asked", time.time()
                print("asked", u["username"])
                if CFG.get("public_reply"):
                    call("POST", f"{cid}/replies", {"message": random.choice(CFG["public_reply"])})
    st["seen_comments"] = st["seen_comments"][-5000:]


def handle_messages(st, my_id):
    convs = call("GET", "me/conversations", {"platform": "instagram",
                 "fields": "participants,messages.limit(1){id,message,from,created_time}"}).get("data", [])
    for cv in convs:
        msgs = cv.get("messages", {}).get("data", [])
        if not msgs:
            continue
        last = msgs[0]
        sender = last.get("from", {}).get("id")
        if not sender or sender == my_id or st["last_msg"].get(sender) == last["id"]:
            continue
        st["last_msg"][sender] = last["id"]
        if last.get("message", "").strip().upper() == "DELETE":  # privacy: user asks to delete their data
            st["users"].pop(sender, None); st["last_msg"].pop(sender, None)
            send_dm({"id": sender}, "Done ✅ Your data has been deleted."); continue
        u = st["users"].get(sender)
        if not u or u["status"] not in ("asked", "unlocked"):
            continue
        prof = call("GET", sender, {"fields": "is_user_follow_business,username"})
        follows = prof.get("is_user_follow_business")
        if follows is None:  # Meta didn't resolve it -> trust the user's "DONE" (self-confirmed follow gate)
            follows = True
        if follows:
            pool = [f for f in FORTUNES if f not in u["got"]] or FORTUNES
            msg = random.choice(pool)
            gifs = CFG.get("gifs", [])
            if gifs:  # cute animated sticker first
                call("POST", "me/messages", body={"recipient": {"id": sender},
                     "message": {"attachment": {"type": "image", "payload": {"url": random.choice(gifs)}}}})
            if send_dm({"id": sender}, CFG["unlock_prefix"] + msg):
                u["got"].append(msg); u["status"] = "unlocked"; u["t"] = time.time()
                print("unlocked", u.get("username"))
        else:
            # Instagram can take a minute to report a new follow: give one grace check first
            if not u.get("grace"):
                u["grace"] = True; st["last_msg"].pop(sender, None); continue
            u["grace"] = False
            send_dm({"id": sender}, CFG["not_following"])
            print("not following yet", u.get("username"))


def main():
    if not TOKEN:
        print("IG_TOKEN secret not set - skipping."); return
    st = load_state()
    me = call("GET", "me", {"fields": "user_id,username"})
    my_id = me.get("user_id") or me.get("id")
    if not my_id:
        print("Token invalid or expired."); sys.exit(1)
    handle_comments(st, my_id)
    handle_messages(st, my_id)
    STATE.write_text(json.dumps(st, indent=1))


if __name__ == "__main__":
    main()
