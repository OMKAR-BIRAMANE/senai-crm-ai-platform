import json
import time
import argparse
import requests

def replay_emails(file_path: str, speed: float):
    with open(file_path, "r", encoding="utf-8") as f:
        emails = json.load(f)

    for email in emails:
        print(f"\nIngesting {email['message_id']} - {email['subject']}")

        try:
            response = requests.post(
                "http://127.0.0.1:8000/api/ingest",
                json=email,
                timeout=60
            )

            try:
                print(response.status_code, response.json())
            except Exception:
                print("Backend returned non-JSON response.")
                print("Status code:", response.status_code)
                print("Raw response:", response.text[:1000])

        except Exception as e:
            print("Request failed for:", email["message_id"])
            print("Error:", str(e))

        time.sleep(speed)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default="email-data-advanced.json")
    parser.add_argument("--speed", type=float, default=1.0)

    args = parser.parse_args()

    replay_emails(args.file, args.speed)