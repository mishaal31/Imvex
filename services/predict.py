
import json
import base64
import urllib.request
import urllib.error

API_URL = "https://bxy9zwvkp1.execute-api.eu-north-1.amazonaws.com/predict"


def predict_image(image_bytes):

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    payload = json.dumps({
        "image_base64": image_base64
    }).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read().decode("utf-8")

        result = json.loads(raw)

        # Handle Lambda response wrapped in a list
        for _ in range(5):

            if isinstance(result, list):
                if not result:
                    raise ValueError("Empty API response")

                result = result[0]

            elif isinstance(result, str):
                result = json.loads(result)

            elif isinstance(result, dict) and "body" in result:
                result = result["body"]

            else:
                break

        if not isinstance(result, dict):
            raise ValueError(f"Unexpected response: {result}")

        if "predictions" not in result:
            raise ValueError(f"Predictions missing: {result}")

        return result

    except urllib.error.HTTPError as e:
        error_message = e.read().decode("utf-8", errors="replace")
        raise Exception(f"API error ({e.code}): {error_message}")

    except urllib.error.URLError as e:
        raise Exception(f"API connection failed: {e.reason}")
