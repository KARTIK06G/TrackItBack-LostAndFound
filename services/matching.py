import os
import math
import pandas as pd
import numpy as np
from flask import current_app
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from models.item import Item
from services.ai_matching import match_by_image

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    """
    Computes distance in kilometers between two coordinates using the Haversine formula.
    """
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return None
    try:
        # Radius of the Earth in km
        R = 6371.0
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c # In kilometers
    except Exception as e:
        print(f"[GIS Engine] Haversine Error: {e}")
        return None

def get_matches_for_item(target_item_id, threshold=10.0):
    """
    Find matching items using a Multi-dimensional fusion grading system:
    - Text Similarity (TF-IDF + Cosine Similarity) -> 40% weight
    - Visual Similarity (Downsampled Color Cosine Similarity) -> 40% weight
    - Geographic Proximity (Haversine GIS Proximity Decay) -> 20% weight
    
    Dynamically adjusts weights if image uploads or coordinates are missing.
    """
    target_item = Item.query.get(target_item_id)
    if not target_item:
        return []

    opposite_type = 'found' if target_item.type == 'lost' else 'lost'
    other_items = Item.query.filter_by(type=opposite_type, status='approved').all()

    if not other_items:
        return []

    # Get uploads directory
    upload_dir = current_app.config['UPLOAD_FOLDER']
    target_img_path = os.path.join(upload_dir, target_item.image_path) if target_item.image_path else None

    # Text corpus preparation
    target_text = f"{target_item.title} {target_item.description}"
    items_data = []
    
    for item in other_items:
        text = f"{item.title} {item.description}"
        items_data.append({
            'id': item.id,
            'text': text,
            'item': item
        })
        
    corpus = [target_text] + [data['text'] for data in items_data]
    
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(corpus)
        
        # 1. Text Similarity Score
        text_sims = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
        
        matches = []
        for i, text_score in enumerate(text_sims):
            item = items_data[i]['item']
            
            # 2. Visual Similarity Score
            img_score = 0.0
            has_images = False
            if target_img_path and item.image_path:
                other_img_path = os.path.join(upload_dir, item.image_path)
                img_score = match_by_image(target_img_path, other_img_path)
                has_images = True
                
            # 3. GIS Proximity Score
            distance_km = None
            proximity_score = 0.0
            has_coordinates = False
            
            if target_item.latitude and target_item.longitude and item.latitude and item.longitude:
                distance_km = calculate_haversine_distance(
                    target_item.latitude, target_item.longitude,
                    item.latitude, item.longitude
                )
                if distance_km is not None:
                    has_coordinates = True
                    # Decay formula: 100% match at 0km, decaying linearly to 0% at 3km radius
                    proximity_score = max(0.0, 1.0 - (distance_km / 3.0))

            # Dynamic Weight Calculation
            if has_images and has_coordinates:
                w_text, w_img, w_geo = 0.40, 0.40, 0.20
            elif has_images and not has_coordinates:
                w_text, w_img, w_geo = 0.50, 0.50, 0.00
            elif not has_images and has_coordinates:
                w_text, w_img, w_geo = 0.70, 0.00, 0.30
            else: # Neither exists
                w_text, w_img, w_geo = 1.00, 0.00, 0.00
                
            # Calculate combined weighted score (as percentage)
            combined_score = (text_score * w_text + img_score * w_img + proximity_score * w_geo) * 100.0
            
            if combined_score >= threshold:
                matches.append({
                    'item': item,
                    'text_score': round(text_score * 100, 1),
                    'img_score': round(img_score * 100, 1) if has_images else None,
                    'geo_score': round(proximity_score * 100, 1) if has_coordinates else None,
                    'distance_km': round(distance_km, 2) if distance_km is not None else None,
                    'score': round(combined_score, 1)
                })
                
        # Sort by overall multimodal grading score descending
        matches.sort(key=lambda x: x['score'], reverse=True)
        return matches
    except Exception as e:
        print(f"[Multimodal Matcher] Matching error: {e}")
        return []
