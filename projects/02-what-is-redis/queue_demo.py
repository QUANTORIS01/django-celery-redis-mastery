import redis


QUEUE_NAME = "email_queue"


def main() -> None:
    """Build a queue with Redis, push 5 jobs, then process them all."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    # Start clean
    client.delete(QUEUE_NAME)

    # Producer side: push jobs to the LEFT
    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    for user in users:
        job = f"send_email:{user}"
        client.lpush(QUEUE_NAME, job)
        print(f"Queued: {job}")

    print(f"\nQueue length: {client.llen(QUEUE_NAME)}")
    print(f"Raw contents: {client.lrange(QUEUE_NAME, 0, -1)}")

    # Consumer side: pop jobs from the RIGHT (FIFO)
    print("\nProcessing...")
    while True:
        job = client.rpop(QUEUE_NAME)
        if job is None:
            print("Queue is empty.")
            break
        print(f"Processing: {job}")


if __name__ == "__main__":
    main()
