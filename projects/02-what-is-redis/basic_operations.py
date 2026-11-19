import redis


def main() -> None:
    """Demonstrate the basic Redis operations we'll rely on later."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    # 1. Simple key-value (String)
    client.set("greeting", "Hello, Redis!")
    print(f"greeting       = {client.get('greeting')}")

    # 2. Atomic counter (INCR)
    client.delete("visits")
    for _ in range(3):
        client.incr("visits")
    print(f"visits         = {client.get('visits')}")

    # 3. Delete a key
    client.delete("greeting")
    print(f"greeting after delete = {client.get('greeting')}")

    # 4. Key with expiry (TTL)
    client.setex("temp_key", 10, "expires_in_10_seconds")
    print(f"temp_key       = {client.get('temp_key')}")
    print(f"temp_key TTL   = {client.ttl('temp_key')} seconds")


if __name__ == "__main__":
    main()
