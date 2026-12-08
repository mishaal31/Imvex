import base64
from html import escape

import streamlit as st
from services.predict import predict_image

st.set_page_config(page_title="Imvex - Image Recognition", page_icon="📷", layout="wide")

CSS = """
<style>
.stApp {background:#05050a; color:#fff; font-family:Arial, sans-serif;}
header[data-testid="stHeader"], footer {display:none;}
.block-container {max-width:1500px; padding:18px 32px 12px;}
.stApp p, .stApp label, .stApp h1, .stApp h3 {color:#fff;}
.stApp .muted {color:#a9a9bd; line-height:1.6;}
.logo {display:flex; align-items:center; gap:10px; font-size:22px; font-weight:700; letter-spacing:3px;}
.st-key-hero {min-height:calc(100vh - 130px); justify-content:center;}
.st-key-hero img {width:100%; max-height:calc(100vh - 150px); object-fit:contain;}
.empty {min-height:clamp(365px, calc(100vh - 145px), 925px);}
.stButton button {border-radius:24px; min-height:44px; border:0; color:#fff;
  background:linear-gradient(90deg,#4f52f5,#0a78c2);}
.stButton button:hover {color:#fff; filter:brightness(1.15);}
.stButton button:disabled {opacity:.45; color:#fff;}
.stButton button p {font-weight:600;}
[data-testid="stFileUploaderDropzone"] {background:#14141d; border:2px dashed #4a4a66;
  border-radius:14px; min-height:130px;}
[data-testid="stFileUploaderDropzone"] * {color:#fff;}
[data-testid="stFileUploaderDropzone"] button {background:transparent; border:1px solid #8b7cff;
  border-radius:22px;}
[data-testid="stFileUploaderFile"] * {color:#fff;}
.st-key-image_card, .card {background:#14141d; border:1px solid #2a2a3a; border-radius:18px; padding:20px;}
.st-key-drop [data-testid="stFileUploader"] > label {display:none;}
.st-key-drop [data-testid="stFileUploaderDropzone"] {height:clamp(240px, calc(100vh - 270px), 800px);
  flex-direction:column; justify-content:center; align-items:center; gap:12px;}
.st-key-drop [data-testid="stFileUploaderDropzone"]::before {content:"Drag and drop an image here"; font-weight:700;}
.st-key-drop [data-testid="stFileUploaderDropzone"]::after {content:"JPG or PNG · preview appears here";
  font-size:13px; color:#a9a9bd;}
.st-key-drop [data-testid="stFileUploaderDropzoneInstructions"] {display:none;}
.st-key-drop [data-testid="stFileUploaderDropzone"] button {font-size:0; min-height:44px; padding:0 28px;}
.st-key-drop [data-testid="stFileUploaderDropzone"] button * {display:none;}
.st-key-drop [data-testid="stFileUploaderDropzone"] button::after {content:"Upload image"; font-size:14px; font-weight:600;}
.preview {height:clamp(240px, calc(100vh - 270px), 800px); border:2px dashed #4a4a66; border-radius:14px;
  display:flex; align-items:center; justify-content:center; overflow:hidden; margin-bottom:16px;}
.preview img {max-width:100%; max-height:100%; object-fit:contain;}
.card {margin-bottom:14px;}
.top5 {display:flex; flex-direction:column; justify-content:space-between; min-height:calc(100vh - 287px);}
.row {display:flex; justify-content:space-between; font-size:14px; margin-top:12px;}
.track {height:6px; margin-top:7px; border-radius:3px; background:#2a2a3a;}
.fill {height:6px; border-radius:3px; background:linear-gradient(90deg,#b58cff,#5aa9ff);}
</style>
"""

LOGO = """<div class="logo"><svg width="34" height="34" viewBox="0 0 40 40" fill="none">
<path d="M3 12V3h9M28 3h9v9M37 28v9h-9M12 37H3v-9" stroke="#5aa9ff" stroke-width="3"/>
<circle cx="20" cy="20" r="9" stroke="#b58cff" stroke-width="3"/>
<circle cx="20" cy="20" r="3" fill="#fff"/></svg>IMVEX</div>"""


def html(content):
    # Remove line breaks so Markdown does not treat the HTML as a code block
    st.markdown(content.replace("\n", " "), unsafe_allow_html=True)


def smooth_path(points):
    n = len(points)
    path = f"M{points[0][0]:.0f} {points[0][1]:.0f}"
    for i in range(n):
        a, b, c, d = (points[(i + k) % n] for k in (-1, 0, 1, 2))
        path += (f"C{b[0] + (c[0] - a[0]) / 6:.0f} {b[1] + (c[1] - a[1]) / 6:.0f} "
                 f"{c[0] - (d[0] - b[0]) / 6:.0f} {c[1] - (d[1] - b[1]) / 6:.0f} "
                 f"{c[0]:.0f} {c[1]:.0f}")
    return path + "Z"


def rings(outer, core, gradient):
    result = ""
    for k in range(1, 15):
        t = k / 14
        points = [(core[0] + (x - core[0]) * t, core[1] + (y - core[1]) * t) for x, y in outer]
        opacity = 1 if k < 11 else (15 - k) / 5
        result += (f'<path d="{smooth_path(points)}" stroke="url(#{gradient})" '
                   f'stroke-width="2" stroke-opacity="{opacity}"/>')
    return result


def hero_art():
    top = [(600, 140), (690, 160), (735, 215), (720, 300), (735, 370), (790, 450), (750, 515),
           (660, 520), (570, 460), (480, 420), (440, 340), (485, 240), (530, 170)]
    bottom = [(900, 385), (990, 370), (1080, 420), (1160, 470), (1175, 590), (1090, 645),
              (990, 625), (900, 650), (790, 660), (760, 605), (800, 540), (850, 430)]
    gradients = "".join(
        f'<radialGradient id="{name}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="260">'
        f'<stop offset="0" stop-color="{inner}"/><stop offset="1" stop-color="{edge}"/></radialGradient>'
        for name, x, y, inner, edge in [("g1", 605, 250, "#e27be8", "#5aa9ff"),
                                        ("g2", 890, 470, "#c58cff", "#6b6bff")])
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="490 130 710 520" fill="none">'
        f'<defs>{gradients}</defs><g transform="translate(101 28) scale(0.916)">'
        f'{rings(top, (595, 245), "g1")}{rings(bottom, (880, 465), "g2")}</g>'
        '<g font-family="Arial, sans-serif" text-anchor="middle">'
        '<text x="917" y="284" font-size="30" fill="#fff">Image recognition.</text>'
        '<g font-size="13" fill="#a9a9bd"><text x="917" y="318">A MobileNetV2 model running on AWS</text>'
        '<text x="917" y="339">names what is in your photo.</text></g></g></svg>')
    return base64.b64encode(svg.encode()).decode()


def go_to(page):
    st.session_state.page = page


def landing_page():
    logo, _, button = st.columns([3, 5, 2])
    with logo:
        html(LOGO)
    with st.container(key="hero"):
        hero_content()


def hero_content():
    text, art = st.columns([4, 6], vertical_alignment="center")
    with text:
        html('<h1 style="font-size:clamp(56px, 6vw, 104px); padding:0 0 20px">Welcome.</h1>'
             '<p class="muted" style="font-size:clamp(17px, 1.3vw, 22px)">Cloud-based image recognition. Upload a photo '
             'and Imvex returns the top 5 predictions with confidence scores.</p>')
        left, _ = st.columns([3, 1])
        with left:
            st.button("Get started", on_click=go_to, args=("dashboard",), use_container_width=True)
    with art:
        html(f'<img alt="Image recognition. A MobileNetV2 model running on AWS names what is in '
             f'your photo." '
             f'src="data:image/svg+xml;base64,{hero_art()}">')


def show_results(predictions):
    best = predictions[0]
    html(f'<div class="card" style="border-color:#6c5ce7"><div class="muted">Final prediction</div>'
         f'<div style="font-size:32px; font-weight:700">{escape(best["label"].title())}</div>'
         f'<div class="muted">{best["score"] * 100:.2f}% confidence</div></div>')
    rows = "".join(
        f'<div><div class="row"><span>{escape(p["label"].title())}</span><span>{p["score"] * 100:.2f}%</span></div>'
        f'<div class="track"><div class="fill" style="width:{p["score"] * 100:.2f}%"></div></div></div>'
        for p in predictions)
    html(f'<div class="card top5"><b>Top 5 predictions</b>{rows}</div>')


def save_upload():
    file = st.session_state[f"upload_{st.session_state.get('upload_id', 0)}"]
    if file is not None:
        st.session_state.image = (file.getvalue(), file.type)
        st.session_state.pop("result", None)


def clear_image():
    st.session_state.pop("image", None)
    st.session_state.pop("result", None)
    st.session_state.upload_id = st.session_state.get("upload_id", 0) + 1


def dashboard_page():
    html(LOGO + '<hr style="border-color:#2a2a3a; margin:4px 0 8px">')
    left, right = st.columns([640, 476], gap="medium")
    image = st.session_state.get("image")

    with left, st.container(key="image_card"):
        html("<b>Your image</b>")
        if image is None:
            with st.container(key="drop"):
                st.file_uploader("Upload image", type=["jpg", "jpeg", "png"],
                                 key=f"upload_{st.session_state.get('upload_id', 0)}",
                                 on_change=save_upload)
            clicked = st.button("Classify Image", disabled=True, use_container_width=True)
        else:
            data = base64.b64encode(image[0]).decode()
            html(f'<div class="preview"><img alt="Uploaded image" src="data:{image[1]};base64,{data}"></div>')
            classify, change = st.columns([3, 1])
            with classify:
                clicked = st.button("Classify Image", use_container_width=True)
            with change:
                st.button("Change image", on_click=clear_image, use_container_width=True)

    with right:
        if clicked:
            with st.spinner("Analyzing image..."):
                try:
                    st.session_state.result = predict_image(image[0])
                except Exception as e:
                    st.session_state.pop("result", None)
                    st.error(f"Prediction failed: {e}")
                    return
        result = st.session_state.get("result")
        if result and result["predictions"]:
            show_results(result["predictions"])
        else:
            html('<div class="card empty"><b>Predictions</b><p class="muted">Upload an image and '
                 'select Classify Image to see results here.</p></div>')


html(CSS)
if st.session_state.get("page", "landing") == "landing":
    landing_page()
else:
    dashboard_page()