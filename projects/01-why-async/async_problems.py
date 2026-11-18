import threading
import time
import random

def send_email(user: str) -> None:
    print(f"Sending email to {user}")
    time.sleep(random.uniform(0.5, 1.5))
    if random.random() < 0.3:
        raise RuntimeError(f"SMTP down for {user}")
    print(f"Email to {user} sent successfully")

def main() -> None:
    users = [f"user{i}" for i in range(10)]
    for u in users:
        threading.Thread(target=send_email, args=(u,)).start()

if __name__ == "__main__":
    main()
