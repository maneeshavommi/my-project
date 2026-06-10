import streamlit as st
from PIL import Image
import numpy as np
import hashlib
import json
import qrcode

st.set_page_config(page_title="Medical Image Encryption System")

st.title("Medical Image Encryption System")

# ENTROPY
def calculate_entropy(img):
    hist = np.bincount(img.flatten(), minlength=256)
    prob = hist / np.sum(hist)
    prob = prob[prob > 0]
    return -np.sum(prob * np.log2(prob))

# SHA256 KEY
def generate_key(img, entropy):
    data = img.tobytes() + str(entropy).encode()
    return hashlib.sha256(data).digest()

# LOGISTIC MAP
def logistic_map(length, seed):
    r = 3.99
    x = seed
    seq = []

    for _ in range(length):
        x = r * x * (1 - x)
        seq.append(x)

    seq = np.array(seq)
    seq = (seq * 255) % 256

    return seq.astype(np.uint8)

# FILE UPLOAD
uploaded_file = st.file_uploader(
    "Upload Medical Image",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file is not None:

    # ORIGINAL IMAGE
    img = Image.open(uploaded_file).convert("L")
    img_np = np.array(img)

    st.subheader("Original Image")
    st.image(img, use_container_width=True)

    # ENTROPY
    entropy = calculate_entropy(img_np)

    # KEY GENERATION
    key = generate_key(img_np, entropy)

    st.write("Entropy:", round(entropy, 4))
    st.write("SHA256 Key:")
    st.code(key.hex())

    # CHAOS SEQUENCE
    seed = int.from_bytes(key[:8], "big") / 2**64
    chaos = logistic_map(img_np.size, seed)

    # ENCRYPTION
    encrypted = np.bitwise_xor(
        img_np.flatten(),
        chaos[:img_np.size]
    )

    encrypted_img = encrypted.reshape(img_np.shape)

    st.subheader("Encrypted Image")
    st.image(encrypted_img, use_container_width=True)

    # METADATA
    metadata = {
        "entropy": float(entropy),
        "hash": hashlib.sha256(
            encrypted.tobytes()
        ).hexdigest()
    }

    # COLOR QR CODE
    metadata_str = json.dumps(metadata)

    qr = qrcode.make(metadata_str)
    qr = qr.convert("RGB")

    qr_np = np.array(qr)

    r = qr_np[:, :, 0] ^ 120
    g = qr_np[:, :, 1] ^ 60
    b = qr_np[:, :, 2] ^ 200

    color_qr = np.stack((r, g, b), axis=2)

    st.subheader("Color Metadata QR Code")
    st.image(color_qr, use_container_width=True)

    st.success("Encryption Completed Successfully!")