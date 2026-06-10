import numpy as np
import hashlib
import zlib
import json
import cv2
from PIL import Image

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

def receiver(qr_path):
    img = cv2.imread(qr_path)
    detector = cv2.QRCodeDetector()
    data, _, _ = detector.detectAndDecode(img)
    if data == "":
        print("QR reading failed")
        return

    metadata = json.loads(data)

    with open("encrypted_data.bin", "rb") as f:
        compressed = f.read()

    if hashlib.sha256(compressed).hexdigest() != metadata["hash"]:
        print("Integrity check failed")
        return
    print("Integrity verified")

    encrypted = zlib.decompress(compressed)
    encrypted = np.frombuffer(encrypted, dtype=np.uint8)

    h = metadata["height"]
    w = metadata["width"]

    # Load seed and permutation index saved by sender
    seed = float(open("seed.txt").read())
    chaos = logistic_map(len(encrypted), seed)
    idx = np.load("perm_idx.npy")

    # Reverse diffusion
    permuted = np.bitwise_xor(encrypted, chaos)

    # Reverse permutation
    inverse_idx = np.argsort(idx)
    original = permuted[inverse_idx]

    img = original.reshape(h, w)
    Image.fromarray(img).save("recovered_image.png")
    print("Recovered image saved as recovered_image.png")

if __name__ == "__main__":
    path = input("Enter QR code image path: ")
    receiver(path)
