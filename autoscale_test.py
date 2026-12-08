
import base64
import json
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor

API_URL = "https://bxy9zwvkp1.execute-api.eu-north-1.amazonaws.com/predict"
IMAGE_PATH = r"D:\GettyImages-627540386.jpg"

with open(IMAGE_PATH, "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode("utf-8")

payload = json.dumps({"image_base64": image_base64}).encode("utf-8")

def send_request(number):
    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            response.read()
            return f"Request {number}: SUCCESS ({response.status})"
    except Exception as e:
        return f"Request {number}: FAILED ({e})"

success = 0
failed = 0

print("Starting controlled AWS autoscaling test...")

with ThreadPoolExecutor(max_workers=5) as executor:
    for minute in range(1, 4):
        print(f"\nMinute {minute}: sending 75 requests")
        start = time.time()
        futures = []

        for i in range(75):
            futures.append(executor.submit(send_request, (minute - 1) * 75 + i + 1))
            time.sleep(0.8)

        for future in futures:
            result = future.result()
            print(result)
            if "SUCCESS" in result:
                success += 1
            else:
                failed += 1

print("\nTEST FINISHED")
print("Successful:", success)
print("Failed:", failed)
