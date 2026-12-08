
import os
import json
import base64
import io

import torch
from torchvision import models, transforms
from PIL import Image


def init():
    global model, device, transform

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model_dir = os.environ.get("AZUREML_MODEL_DIR", ".")
    model_dir = os.path.join(model_dir, "azure_model")
    weights_path = os.path.join(model_dir, "model.pth")
    labels_path = os.path.join(model_dir, "labels.json")

    model = models.mobilenet_v2(weights=None)
    model.classifier[1] = torch.nn.Linear(1280, 1000)

    model.load_state_dict(
        torch.load(weights_path, map_location=device)
    )

    model.to(device)
    model.eval()

    with open(labels_path, "r") as f:
        global labels
        labels = json.load(f)

    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])


def run(raw_data):
    try:
        data = json.loads(raw_data)

        image_bytes = base64.b64decode(data["image_base64"])
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        tensor = transform(image).unsqueeze(0).to(device)

        with torch.no_grad():
            outputs = model(tensor)
            probabilities = torch.nn.functional.softmax(
                outputs, dim=1
            )

        top_prob, top_indices = torch.topk(probabilities, 5)

        predictions = []

        for prob, index in zip(top_prob[0], top_indices[0]):
            idx = index.item()

            predictions.append({
                "class": str(labels[idx]),
                "confidence": round(prob.item(), 4)
            })

        return {"predictions": predictions}

    except Exception as e:
        return {"error": str(e)}
