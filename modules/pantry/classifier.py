
from pathlib import Path
from urllib.request import urlretrieve
from io import BytesIO

import streamlit as st
import numpy as np
import onnxruntime as ort

from PIL import Image, ImageOps


MODEL_DIR = Path("models")
MODEL_PATH = MODEL_DIR / "mobilenetv2.onnx"
LABELS_PATH = MODEL_DIR / "imagenet_classes.txt"


def download_model_files():

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    model_url = (
        "https://huggingface.co/onnxmodelzoo/"
        "mobilenetv2-12/resolve/main/mobilenetv2-12.onnx"
    )

    labels_url = (
        "https://raw.githubusercontent.com/pytorch/hub/"
        "master/imagenet_classes.txt"
    )

    # Download model if missing or incomplete
    if not MODEL_PATH.exists() or MODEL_PATH.stat().st_size < 1000000:
        if MODEL_PATH.exists():
            MODEL_PATH.unlink()

        urlretrieve(model_url, MODEL_PATH)

    # Download labels if missing
    if not LABELS_PATH.exists():
        urlretrieve(labels_url, LABELS_PATH)


@st.cache_resource
def load_model():

    download_model_files()

    session = ort.InferenceSession(
        str(MODEL_PATH),
        providers=["CPUExecutionProvider"]
    )

    with open(LABELS_PATH, "r") as file:
        labels = [line.strip() for line in file]

    return session, labels


def preprocess_image(image_bytes):

    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    image = ImageOps.fit(image, (224, 224))

    image_array = np.asarray(
        image,
        dtype=np.float32
    ) / 255.0

    mean = np.array(
        [0.485, 0.456, 0.406],
        dtype=np.float32
    )

    std = np.array(
        [0.229, 0.224, 0.225],
        dtype=np.float32
    )

    image_array = (image_array - mean) / std

    image_array = np.transpose(
        image_array,
        (2, 0, 1)
    )

    image_array = np.expand_dims(
        image_array,
        axis=0
    )

    return image_array.astype(np.float32)


def classify_food_image(image_bytes, session, labels):

    image_array = preprocess_image(image_bytes)

    input_name = session.get_inputs()[0].name

    outputs = session.run(
        None,
        {input_name: image_array}
    )

    scores = outputs[0][0]

    exp_scores = np.exp(
        scores - np.max(scores)
    )

    probabilities = exp_scores / np.sum(exp_scores)

    top_indices = np.argsort(
        probabilities
    )[-5:][::-1]

    results = []

    for index in top_indices:

        results.append({
            "label": labels[index],
            "confidence": float(probabilities[index])
        })

    return results
