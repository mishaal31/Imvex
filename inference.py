import io, json, base64
import torch
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image

TF = T.Compose([T.Resize(256), T.CenterCrop(224), T.ToTensor(),
                T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])

def model_fn(model_dir):
    m = models.mobilenet_v2()
    m.load_state_dict(torch.load(f'{model_dir}/model.pth', map_location='cpu'))
    m.eval()
    labels = json.load(open(f'{model_dir}/labels.json'))
    return {'model': m, 'labels': labels}

def input_fn(body, content_type):
    d = json.loads(body)
    if 'image_base64' in d:
        img = Image.open(io.BytesIO(base64.b64decode(d['image_base64']))).convert('RGB')
        return TF(img).unsqueeze(0)
    if 'tensor' in d:
        return torch.tensor(d['tensor'], dtype=torch.float32).reshape(1, 3, 224, 224)
    raise ValueError('Send JSON with image_base64 or tensor')

def predict_fn(x, bundle):
    with torch.no_grad():
        p = torch.softmax(bundle['model'](x)[0], 0)
    top = torch.topk(p, 5)
    return [{'label': bundle['labels'][int(i)], 'score': round(float(s), 4)}
            for s, i in zip(top.values, top.indices)]

def output_fn(pred, accept):
    return json.dumps({'predictions': pred}), 'application/json'