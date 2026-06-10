
import numpy as np
import hashlib
import zlib
import json
from PIL import Image
import qrcode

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

# PERMUTATION
def permute_pixels(img, chaos):
    flat = img.flatten()
    idx = np.argsort(chaos[:len(flat)])
    return flat[idx], idx

# DIFFUSION
def diffusion(data, chaos):
    return np.bitwise_xor(data, chaos[:len(data)])

def sender(path):
    img = Image.open(path).convert("L")
    img_np = np.array(img)
    h, w = img_np.shape
    print("Image size:", h, w)

    entropy = calculate_entropy(img_np)
    key = generate_key(img_np, entropy)
    seed = int.from_bytes(key[:8], 'big') / 2**64
    chaos = logistic_map(h*w, seed)

    permuted, idx = permute_pixels(img_np, chaos)
    encrypted = diffusion(permuted, chaos)

    # Save encrypted image for metrics
    Image.fromarray(encrypted.reshape(h, w)).save("encrypted_image.png")
    print("Encrypted image saved as encrypted_image.png")

    # Save compressed binary for receiver
    compressed = zlib.compress(encrypted.tobytes(), 9)
    with open("encrypted_data.bin", "wb") as f:
        f.write(compressed)
    np.save("perm_idx.npy", idx)
    with open("seed.txt", "w") as f:
        f.write(str(seed))

    print("Encrypted data stored in encrypted_data.bin")

    metadata = {
        "height": h,
        "width": w,
        "entropy": entropy,
        "hash": hashlib.sha256(compressed).hexdigest()
    }
    metadata_str = json.dumps(metadata)

    qr = qrcode.make(metadata_str)
    qr = qr.convert("RGB")
    qr_np = np.array(qr)

    # Simple color transform
    r = qr_np[:,:,0] ^ 120
    g = qr_np[:,:,1] ^ 60
    b = qr_np[:,:,2] ^ 200
    color_qr = np.stack((r,g,b), axis=2)

    Image.fromarray(color_qr).save("metadata_qr.png")
    print("Color QR generated: metadata_qr.png")

if __name__ == "__main__":
    path = input("Enter grayscale medical image path: ")
    sender(path)