import sqlite3
import jellyfish # The phonetics pro
from rapidfuzz import fuzz
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from dotenv import load_dotenv
import os
import torch
load_dotenv()
CONFIG = {
    "db_path": "trademark_tracker.db",
    "table_name": "trademarks",
    "index_name": "trademark-industry",
    "id_column": "serial_number",
    "search_column": "goods_services",  # The text we turn into a vector
    "metadata_columns": ["mark_name", "class_code"], # Extra info to store
    "batch_size": 100,
    "offset": 0, # Set to 0 for a brand new dataset
    "model_name": 'all-MiniLM-L6-v2'
}
# ==========================================
# 🔍 ULTIMATE FEDERAL SEARCH FUNCTION
# ===========================================   

device = 'mps' if torch.backends.mps.is_available() else 'cpu'
model = SentenceTransformer(CONFIG["model_name"], device=device)
pc = Pinecone(api_key=os.getenv("API_KEY"))

def generate_risk_signal(name_sim, same_industry, niche_sim):
    """
    Finalized Sliding Scale Risk Logic:
    - Identical/Near-Identical names stay HIGH even if industries differ.
    - Industry matches act as a significant score booster for mid-range names.
    - Niche similarity (AI) provides the final 'contextual' nudge.
    """
    
    # 1. Start with the niche adjustment (small nudge based on AI vector similarity)
    # This adds 0 to 10 points based on niche overlap
    niche_adjustment = 0.1 * niche_sim
    score = 0.0
    label = ""

    # -------- TIER 1: THE "IDENTITY" ZONE (>=90) --------
    # If names are this close, the risk is automatically high.
    if name_sim >= 90:
        if same_industry:
            score = 100.0
            label = "🔴 CRITICAL: Extreme Conflict"
        else:
            # Different industry? Only a -10 penalty. Still 🟠 HIGH.
            score = max(80.0, name_sim - 10 + niche_adjustment)
            label = "🟠 HIGH: Likely Refusal"

    # -------- TIER 2: THE "CONFUSION" ZONE (70-89) --------
    elif name_sim >= 70:
        if same_industry:
            # High name similarity + Same industry = 🟠 HIGH
            score = min(95.0, 85.0 + niche_adjustment)
            label = "🟠 HIGH: Significant Risk"
        else:
            # High name similarity + Different industry = 🟡 MEDIUM
            # Take a -10 tax from the similarity score.
            score = max(60.0, name_sim - 10 + niche_adjustment)
            label = "🟡 MEDIUM: Use Caution"

    # -------- TIER 3: THE "DISTINCT" ZONE (<60) --------
    elif name_sim < 60:
        if not same_industry:
            # Low similarity AND different industry = 🟢 SAFE
            score = max(0, name_sim * 0.5)
            label = "🟢 SAFE: Distinct"
        else:
            # Low similarity BUT same industry = 🟡 MEDIUM
            # Industry overlap makes even a different-ish name a potential hurdle.
            score = min(70.0, name_sim + 10 + niche_adjustment)
            label = "🟡 MEDIUM: Possible Overlap"

    # -------- TIER 4: THE "GREY" ZONE (60-70) --------
    else:
        # Balanced weighting for mid-tier similarity
        adjustment = 15 if same_industry else -5
        score = max(0, min(100, name_sim + adjustment + niche_adjustment))
        label = "🟡 MEDIUM: Concept Overlap"

    return label, round(score, 1)

def pinecone_extract_semantic_scores(candidate_ids, niche):
    index = pc.Index(CONFIG['index_name'])
    query_vector = model.encode(niche).tolist()
    
    # Query Pinecone using the specific Serial Numbers found in SQL
    search_response = index.query(
        vector=query_vector,
        top_k=len(candidate_ids) if candidate_ids else 1,
        ids=[str(cid) for cid in candidate_ids], 
        include_metadata=True
    )
    
    # 🔥 IMPORTANT: Map score to the ID (Serial Number), not the name
    id_score_map = {match['id']: match['score'] for match in search_response['matches']}
    return id_score_map

def federal_search(brand, niche, industry_code):
    conn = sqlite3.connect(CONFIG["db_path"])
    cursor = conn.cursor()
    user_input_clean = brand.strip().upper()
    
    # 1. Phonetic Key for the user's brand
    # 'Sparky' -> 'SPRK'
    user_phonetic = jellyfish.metaphone(user_input_clean)
    
    # 2. Pull candidates (keeping the n-1 prefix for safety)
    min_len = max(3, len(user_input_clean) - 1)
    prefix = user_input_clean[:min_len] + "%"
    
    query = """
        SELECT DISTINCT serial_number, mark_name, class_code, goods_services 
        FROM trademarks 
        WHERE mark_name LIKE ? OR mark_name LIKE ? OR mark_name LIKE ?
    """
    params = [user_input_clean, prefix, f"% {user_input_clean} %"]
    cursor.execute(query, params)
    candidates = cursor.fetchall() 

    if not candidates:
        conn.close()
        return []

    # 3. Process with the Jellyfish + Fuzz Filter
    id_score_map = pinecone_extract_semantic_scores([row[0] for row in candidates], niche)
    results = []        

    for serial, brand_name, db_class, db_niche in candidates:
        db_name = str(brand_name).upper()
        
        # --- THE JELLYFISH GATEKEEPER ---
        db_phonetic = jellyfish.metaphone(db_name)
        name_sim = fuzz.token_set_ratio(user_input_clean, db_name)
        
        # We only keep it if:
        # A) The Metaphone sounds match (SPRK vs SPRK)
        # B) OR the name similarity is very high (Sparky vs Sparki)
        # This kills "Space" (SPS) and "Spashop" (SPSHP)
        is_phonetic_match = (user_phonetic in db_phonetic) or (db_phonetic in user_phonetic)
        
        if not (is_phonetic_match or name_sim > 75):
            continue 
        # --------------------------------
            
        try:
            db_class_val = int(db_class) if db_class else 0
            user_class_val = int(industry_code) if industry_code else 0
            same_ind = (db_class_val == user_class_val)
        except:
            same_ind = False

        niche_sim = id_score_map.get(str(serial), 0.0) * 100
        signal, final_score = generate_risk_signal(name_sim, same_ind, niche_sim)
    
        results.append({
            "name": brand_name,
            "risk_score": final_score,
            "name_sim": round(name_sim, 1),
            "niche_sim": round(niche_sim, 1),
            "same_ind_label": "YES" if same_ind else "NO",
            "signal": signal,
            "goods_services": db_niche 
        })
            
    conn.close()
    return sorted(results, key=lambda x: x['risk_score'], reverse=True)

if __name__ == "__main__":
    print("--- TRADEMARK RISK ANALYZER ---")
    brand = input("Check brand name: ")
    print("\nTip: Enter what you sell (e.g., 'Potato Chips' or 'Cloud Software')")
    niche = input("Your Niche: ")
    
    print("\nQuick Class Reference:")
    print("9: Software | 25: Clothing | 30: Food | 35: Business | 42: Tech Services")
    class_code = input("Enter Class Code (1-45): ")

