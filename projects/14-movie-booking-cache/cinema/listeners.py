import threading

import redis
from django.conf import settings


def start_expiry_listener():
    r = redis.Redis.from_url(settings.CACHES["default"]["LOCATION"])
    pubsub = r.pubsub()
    pubsub.subscribe("__keyevent@2__:expired")

    print("[LISTENER] Started. Listening for expired keys in DB 2...")

    for message in pubsub.listen():
        if message["type"] != "message":
            continue
        key = message["data"].decode("utf-8")
        if key.startswith("cinema:"):
            print(f"[LISTENER] Cache key expired: {key}")


def start_in_thread():
    t = threading.Thread(target=start_expiry_listener, daemon=True)
    t.start()
