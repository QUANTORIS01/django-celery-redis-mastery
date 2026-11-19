import redis


def main() -> None:
    """Connect to Redis and verify it's alive."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    try:
        response = client.ping()
        print(f"Connected to Redis: {response}")
    except redis.ConnectionError as exc:
        print(f"Could not connect to Redis: {exc}")
        print("Make sure Redis is running on localhost:6379.")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
