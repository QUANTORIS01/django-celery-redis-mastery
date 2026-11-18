import time

def send_email(user: str) -> None:
    """Simulate sending an email that takes 2 seconds."""
    print(f"Sending email to {user} ...")
    time.sleep(2)  # Replace with real SMTP call
    print(f"Email to {user} sent.")

def main() -> None:
    users = ["Ali", "Sara", "Reza", "Maryam", "Hossein"]
    start = time.perf_counter()
    for user in users:
        send_email(user)  # Program waits here each iteration
    elapsed = time.perf_counter() - start
    print(f"\nTotal time: {elapsed:.2f} seconds")

if __name__ == "__main__":
    main()
