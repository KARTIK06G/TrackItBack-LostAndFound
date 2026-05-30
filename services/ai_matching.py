import os
import numpy as np
from PIL import Image

def get_image_feature_vector(image_path):
    """
    Extracts a robust color & spatial structure feature vector from an image.
    Uses PIL to downsample the image (CNN pooling analogue) and build a color distribution.
    Returns a normalized numpy array representing the image signature.
    """
    if not image_path or not os.path.exists(image_path):
        return None
    try:
        with Image.open(image_path) as img:
            img = img.convert('RGB')
            
            # 1. Downsample to capture spatial structural layout (8x8 grid = 192 features)
            img_resized = img.resize((8, 8), Image.Resampling.BILINEAR)
            spatial_features = np.array(img_resized).flatten() / 255.0
            
            # 2. Extract Color Histogram to capture overall color profile (8 bins per channel = 24 features)
            r, g, b = img.split()
            r_hist, _ = np.histogram(np.array(r), bins=8, range=(0, 256))
            g_hist, _ = np.histogram(np.array(g), bins=8, range=(0, 256))
            b_hist, _ = np.histogram(np.array(b), bins=8, range=(0, 256))
            
            hist_features = np.concatenate([r_hist, g_hist, b_hist])
            hist_norm = np.linalg.norm(hist_features)
            if hist_norm > 0:
                hist_features = hist_features / hist_norm
                
            # Combine spatial structural layout (weight 0.6) and color profile (weight 0.4)
            combined_vector = np.concatenate([spatial_features * 0.6, hist_features * 0.4])
            
            # Normalize vector to unit length for direct cosine similarity calculation
            v_norm = np.linalg.norm(combined_vector)
            if v_norm > 0:
                return combined_vector / v_norm
            return combined_vector
    except Exception as e:
        print(f"[AI Visual Feature Extractor] Error analyzing {image_path}: {e}")
        return None

def match_by_image(image_path_target, image_path_candidate):
    """
    Calculates cosine similarity between visual feature vectors of two images.
    Returns a float score between 0.0 and 1.0.
    """
    vec1 = get_image_feature_vector(image_path_target)
    vec2 = get_image_feature_vector(image_path_candidate)
    
    if vec1 is None or vec2 is None:
        return 0.0
        
    dot_product = np.dot(vec1, vec2)
    # Clamp between 0.0 and 1.0
    similarity = float(max(0.0, min(1.0, dot_product)))
    return similarity

def combined_matching_score(text_score, img_score, text_weight=0.5, img_weight=0.5):
    """
    Calculates combined similarity score.
    """
    return (text_score * text_weight) + (img_score * img_weight)

def auto_tag_item(description):
    """
    Automatically extracts keywords from the description to generate category tags.
    """
    if not description:
        return []
    
    # Predefined keyword taxonomy
    taxonomy = {
        'Electronics': ['phone', 'laptop', 'charger', 'iphone', 'macbook', 'earbuds', 'headphones', 'camera', 'tablet', 'mobile', 'charger'],
        'Documents': ['id', 'passport', 'wallet', 'card', 'license', 'document', 'ticket', 'aadhaar', 'pan', 'hallticket'],
        'Personal Items': ['keys', 'glasses', 'watch', 'jewelry', 'ring', 'bag', 'backpack', 'purse', 'umbrella', 'spectacles'],
        'Clothing': ['jacket', 'sweater', 'coat', 'hat', 'scarf', 'shoes', 'gloves', 'shirt', 'cap']
    }
    
    desc_lower = description.lower()
    tags = []
    
    for category, keywords in taxonomy.items():
        if any(kw in desc_lower for kw in keywords):
            tags.append(category)
            
    # Also add individual common keywords as tags if found
    all_kws = [kw for kws in taxonomy.values() for kw in kws]
    for kw in all_kws:
        if kw in desc_lower and kw.capitalize() not in tags:
            if kw in ['phone', 'wallet', 'keys', 'laptop', 'bag']:
                tags.append(kw.capitalize())

    return list(set(tags))[:3]
