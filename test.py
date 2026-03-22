import time
import requests

# The IP of your friend's laptop
FRIEND_IP = "192.168.1.199"
MODEL = "llama3.2:3b"


def test_remote_speed():
    print(f"🚀 Testing {MODEL} on remote GPU ({FRIEND_IP})...")

    url = f"http://{FRIEND_IP}:11434/api/generate"
    payload = {
        "model": MODEL,
        "prompt": "RIse and fall of Kendrick Lamar",
        "stream": False,
        "options": {
            "num_predict": 250  # Force a longer response for a better speed average
        },
    }

    try:
        start_time = time.time()
        response = requests.post(url, json=payload, timeout=60)
        end_time = time.time()

        if response.status_code == 200:
            data = response.json()

            # Use Ollama's internal timing for 100% accuracy
            # eval_count is the number of tokens generated
            # eval_duration is in nanoseconds
            tokens = data.get("eval_count", 0)
            duration_ns = data.get("eval_duration", 1)
            actual_tps = tokens / (duration_ns / 1e9)

            total_duration = end_time - start_time

            print(f"\nResponse Preview: {data['response'][:150]}...")
            print("-" * 30)
            print(f"⏱️  Network Round Trip: {total_duration:.2f}s")
            print(f"🤖 Generation Time: {(duration_ns / 1e9):.2f}s")
            print(f"💎 Tokens Generated: {tokens}")
            print(f"📊 Actual Speed: {actual_tps:.2f} tokens/sec")
            print("-" * 30)

            if actual_tps < 30:
                print(
                    "⚠️  Performance Note: Speed is lower than expected for an RTX 5050."
                )
                print(
                    "Check if the laptop is plugged into power and set to 'High Performance'."
                )
        else:
            print(f"❌ Server returned error: {response.status_code}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Connection Failed: {e}")


if __name__ == "__main__":
    test_remote_speed()
