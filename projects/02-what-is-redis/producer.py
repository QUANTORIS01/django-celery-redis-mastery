import sys
import time

import redis


QUEUE_NAME = "email_queue"


def main() -> None:
    """Add jobs to the queue. Optional CLI arg = custom job name."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)

    if len(sys.argv) > 1:
        job = " ".join(sys.argv[1:])
        client.lpush(QUEUE_NAME, job)
        print(f"Queued: {job}")
    else:
        for user in ["Ali", "Sara", "Reza", "Maryam", "Hossein"]:
            job = f"send_email:{user}"
            client.lpush(QUEUE_NAME, job)
            print(f"Queued: {job}")
            time.sleep(0.3)

    print(f"Queue length: {client.llen(QUEUE_NAME)}")


if __name__ == "__main__":
    main()
