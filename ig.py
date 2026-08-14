#!/usr/bin/env python3

import os
import sys
import json
import time
import http.cookiejar
import urllib.request
import urllib.parse
import urllib.error

IG_APP_ID = "936619743392459"
APPUA = ("Instagram 287.0.0.22.81 Android (30/11; 480dpi; 1080x2340; "
         "samsung; SM-A515F; a51; exynos9610; en_US; 2x)")
API = "https://www.instagram.com/api/v1"
DELAY = 1.0

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "nofollowback.txt")


def info(msg): print("[*]", msg)
def die(msg):
    print("[x]", msg, file=sys.stderr)
    sys.exit(1)


def make_opener(cookie_str):
    jar = http.cookiejar.CookieJar()
    for chunk in cookie_str.split(";"):
        if "=" not in chunk:
            continue
        k, v = chunk.strip().split("=", 1)
        if not k:
            continue
        for dom in (".instagram.com", "www.instagram.com"):
            c = http.cookiejar.Cookie(
                version=0, name=k, value=v,
                port=None, port_specified=False,
                domain=dom, domain_specified=True, domain_initial_dot=dom.startswith("."),
                path="/", path_specified=True, secure=True,
                expires=None, discard=False,
                comment=None, comment_url=None, rest={}, rfc2109=False)
            jar.set_cookie(c)
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def build_headers(csrf):
    return {
        "user-agent": APPUA,
        "x-ig-app-id": IG_APP_ID,
        "x-csrftoken": csrf,
        "x-asbd-id": "129477",
        "origin": "https://www.instagram.com",
        "referer": "https://www.instagram.com/",
        "accept": "*/*",
    }


def api_get(url, opener, csrf):
    req = urllib.request.Request(url, headers=build_headers(csrf))
    try:
        with opener.open(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            raise


def parse_cookie_string(raw):
    raw = raw.strip()
    if not raw:
        die("La cookie vino vacía.")
    pairs = {}
    for chunk in raw.split(";"):
        chunk = chunk.strip()
        if "=" not in chunk:
            continue
        k, v = chunk.split("=", 1)
        pairs[k.strip()] = v.strip()
    missing = [n for n in ("sessionid", "csrftoken", "mid", "ig_did") if n not in pairs]
    if missing:
        die("Faltan campos clave en la cookie: " + ", ".join(missing) +
            ". exportá el Header String completo desde Cookie-Editor, "
            "no solo sessionid y csrftoken.")
    return "; ".join(f"{k}={v}" for k, v in pairs.items()), pairs.get("csrftoken", "")


def fetch_list(pk, opener, csrf, kind):
    users = []
    max_id = ""
    page = 0
    while True:
        url = f"{API}/friendships/{pk}/{kind}/?count=200"
        if max_id:
            url += "&max_id=" + urllib.parse.quote(max_id)
        data = api_get(url, opener, csrf)
        for u in data.get("users", []):
            users.append(u.get("username", ""))
        page += 1
        info(f"  {kind}: página {page} ({len(users)} registros)")
        max_id = data.get("next_max_id") or ""
        if not max_id:
            return users
        time.sleep(DELAY)


def main():
    info("pegá el Header String completo que copiaste de Cookie-Editor")
    print("  1) con instagram.com abierto y logueado, abrí Cookie-Editor")
    print("  2) export -> Header String -> copiá todo el texto")
    print("  3) pegalo abajo en una sola línea y dale enter")
    raw = input("  Cookie: ").strip()
    cookie_str, csrf = parse_cookie_string(raw)
    opener = make_opener(cookie_str)

    info("validando sesión")
    try:
        me = api_get(f"{API}/accounts/current_user/?edit=true", opener, csrf)["user"]
    except Exception as e:
        die(f"no pude validar la sesión: {e}")
    pk = str(me["pk"])
    real = me.get("username") or "(cookie)"
    info(f"Sesión ok: @{real} (pk {pk})")

    info("descargando seguidores (en cuentas grandes puede tardar)")
    followers = sorted(set(fetch_list(pk, opener, csrf, "followers")))
    info("Descargando seguidos...")
    following = sorted(set(fetch_list(pk, opener, csrf, "following")))

    nofollowback = sorted(set(following) - set(followers))

    with open(OUT, "w") as f:
        f.write("\n".join(nofollowback) + ("\n" if nofollowback else ""))

    info(f"reporte de @{real} ({time.strftime('%Y-%m-%d %H:%M')})")
    print(f"  seguidores actuales:     {len(followers)}")
    print(f"  cuentas que sigues:      {len(following)}")
    print(f"  los sigues pero no te siguen:  {len(nofollowback)}")
    print(f"\nguardado en {OUT}, son estas:")
    for u in nofollowback:
        print(" ", u)
    print("\nlisto, la cookie no quedó guardada en ningún lado.")


if __name__ == "__main__":
    main()