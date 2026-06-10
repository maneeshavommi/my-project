import numpy as np
import cv2
import matplotlib.pyplot as plt
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

# ---------- PSNR & SSIM ----------
def psnr_ssim(original, decrypted):
    psnr = peak_signal_noise_ratio(original, decrypted, data_range=255)
    ssim = structural_similarity(original, decrypted, data_range=255)
    return psnr, ssim

# ---------- ENTROPY ----------
def entropy(img):
    hist = np.bincount(img.flatten(), minlength=256)
    prob = hist / np.sum(hist)
    prob = prob[prob > 0]
    return -np.sum(prob * np.log2(prob))

# ---------- HISTOGRAM ----------
def plot_histogram(img1, img2, title1="Image1", title2="Image2"):
    plt.hist(img1.flatten(), bins=256, alpha=0.5, label=title1)
    plt.hist(img2.flatten(), bins=256, alpha=0.5, label=title2)
    plt.legend()
    plt.title("Histogram Comparison")
    plt.show()

# ---------- NPCR & UACI ----------
def npcr_uaci(img1, img2):
    diff = img1 != img2
    npcr = np.sum(diff) / diff.size * 100
    uaci = np.sum(np.abs(img1.astype(np.int32) - img2.astype(np.int32))) / (img1.size * 255) * 100
    return npcr, uaci

# ---------- CORRELATION ----------
def correlation_coefficient(img1, img2):
    x = img1.flatten()
    y = img2.flatten()
    corr = np.corrcoef(x, y)[0, 1]
    return corr

# ---------- LOAD IMAGES ----------
original = cv2.imread("original.png", cv2.IMREAD_GRAYSCALE)
decrypted = cv2.imread("recovered_image.png", cv2.IMREAD_GRAYSCALE)
encrypted = cv2.imread("encrypted_image.png", cv2.IMREAD_GRAYSCALE)

# ---------- METRICS ----------
# Integrity (Original vs Decrypted)
psnr, ssim = psnr_ssim(original, decrypted)
print("PSNR (Original vs Decrypted):", psnr)
print("SSIM (Original vs Decrypted):", ssim)

print("Entropy Original:", entropy(original))
print("Entropy Decrypted:", entropy(decrypted))
plot_histogram(original, decrypted, "Original", "Decrypted")

corr_od = correlation_coefficient(original, decrypted)
print("Correlation (Original vs Decrypted):", corr_od)

# Security (Original vs Encrypted)
print("Entropy Encrypted:", entropy(encrypted))
plot_histogram(original, encrypted, "Original", "Encrypted")

npcr, uaci = npcr_uaci(original, encrypted)
print("NPCR (Original vs Encrypted):", npcr, "%")
print("UACI (Original vs Encrypted):", uaci, "%")

corr_oe = correlation_coefficient(original, encrypted)
print("Correlation (Original vs Encrypted):", corr_oe)