import threading
import time

def send_email(user: str) -> None:
    print(f"Sending email to {user} ...")
    time.sleep(2)
    print(f"Email to {user} sent.")

def main() -> None:
    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    start = time.perf_counter()

    threads = [threading.Thread(target=send_email, args=(u,)) for u in users]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    elapsed = time.perf_counter() - start
    print(f"\nTotal time: {elapsed:.2f} seconds")

if __name__ == "__main__":
    main()
