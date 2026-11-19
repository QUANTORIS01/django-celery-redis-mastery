import time

import redis


QUEUE_NAME = "email_queue"


def process_job(job: str) -> None:
    """Pretend to do the work."""
    print(f"Processing: {job}")
    time.sleep(1)
    print(f"Done:       {job}")


def main() -> None:
    """Block on BRPOP and process every incoming job."""
    client = redis.Redis(host="localhost", port=6379, decode_responses=True)
    print(f"Consumer listening on '{QUEUE_NAME}' ...")

    while True:
        result = client.brpop(QUEUE_NAME, timeout=5)
        if result is None:
            print("No jobs for 5 seconds. Still listening ...")
            continue
        _, job = result
        process_job(job)


if __name__ == "__main__":
    main()
