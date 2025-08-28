import numpy as np
from PIL import Image
from sklearn.cluster import KMeans


def rgb_to_lab(rgb):
    """Convert RGB to LAB color space for perceptually uniform matching"""
    rgb = np.array(rgb) / 255.0
    
    # Convert to XYZ
    rgb = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    xyz = rgb @ np.array([[0.4124, 0.3576, 0.1805],
                          [0.2126, 0.7152, 0.0722],
                          [0.0193, 0.1192, 0.9505]])
    
    # XYZ to LAB
    xyz = xyz / np.array([0.95047, 1.00000, 1.08883])
    xyz = np.where(xyz > 0.008856, xyz ** (1/3), (7.787 * xyz) + (16/116))
    
    L = (116 * xyz[1]) - 16
    a = 500 * (xyz[0] - xyz[1])
    b = 200 * (xyz[1] - xyz[2])
    
    return [L, a, b]


def extract_average_color(image):
    """Extract average RGB color from image"""
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    pixels = np.array(image)
    return np.mean(pixels, axis=(0, 1))


def extract_dominant_colors(image, k=3):
    """Extract dominant colors using K-means clustering"""
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    pixels = np.array(image).reshape(-1, 3)
    
    # Use smaller sample for large images
    if len(pixels) > 10000:
        idx = np.random.choice(len(pixels), 10000, replace=False)
        pixels = pixels[idx]
    
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(pixels)
    
    colors = kmeans.cluster_centers_
    labels = kmeans.labels_
    
    # Sort by frequency
    counts = np.bincount(labels)
    sorted_indices = np.argsort(counts)[::-1]
    
    return colors[sorted_indices]


def color_distance(color1, color2, color_space='lab'):
    """Calculate distance between two colors"""
    if color_space == 'lab':
        lab1 = rgb_to_lab(color1)
        lab2 = rgb_to_lab(color2)
        return np.sqrt(sum((a - b) ** 2 for a, b in zip(lab1, lab2)))
    else:  # RGB
        return np.sqrt(sum((a - b) ** 2 for a, b in zip(color1, color2)))


def extract_pixel_data(image, size=(50, 50)):
    """Extract pixel data for pixel-level matching (traditional photomosaic style)"""
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Resize to standard size for consistent comparison
    resized = image.resize(size, Image.Resampling.LANCZOS)
    
    # Return flattened pixel data as list
    return list(resized.getdata())


def pixel_distance(pixels1, pixels2):
    """Calculate pixel-level distance between two images using squared differences"""
    if len(pixels1) != len(pixels2):
        return float('inf')
    
    diff = 0
    for p1, p2 in zip(pixels1, pixels2):
        # Squared difference for each RGB channel
        diff += ((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2 + (p1[2] - p2[2]) ** 2)
    
    return diff


def analyze_image_colors(image):
    """Complete color analysis of an image"""
    avg_color = extract_average_color(image)
    dominant_colors = extract_dominant_colors(image)
    pixel_data = extract_pixel_data(image)
    
    return {
        'average': avg_color.tolist(),
        'dominant': dominant_colors.tolist(),
        'primary': dominant_colors[0].tolist(),
        'pixel_data': pixel_data
    }