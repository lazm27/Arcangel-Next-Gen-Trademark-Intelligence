import sqlite3
import torch
import os
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone, ServerlessSpec
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# ⚙️ CONFIGURATION BLOCK
# ==========================================
CONFIG = {
    "db_path": "trademark_tracker.db",
    "table_name": "trademarks",
    "index_name": "trademark-industry",
    "id_column": "serial_number",
    "search_column": "goods_services",  
    # ADDED 'industry_category' here to the metadata
    "metadata_columns": ["mark_name", "class_code", "industry_category"], 
    "batch_size": 100,
    "offset": 0, 
    "model_name": 'all-MiniLM-L6-v2'
}

# ==========================================
# 🚀 CORE ENGINE
# ==========================================
device = 'mps' if torch.backends.mps.is_available() else 'cpu'
model = SentenceTransformer(CONFIG["model_name"], device=device)
pc = Pinecone(api_key=os.getenv("API_KEY"))

def ensure_index():
    if CONFIG["index_name"] not in [i['name'] for i in pc.list_indexes()]:
        print(f"🆕 Creating new index: {CONFIG['index_name']}")
        pc.create_index(
            name=CONFIG["index_name"],
            dimension=model.get_sentence_embedding_dimension(),
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1")
        )

def run_ingestion():
    ensure_index()
    index = pc.Index(CONFIG["index_name"])
    
    conn = sqlite3.connect(CONFIG["db_path"])
    cursor = conn.cursor()
    
    # Selecting the columns we need
    all_cols = [CONFIG["id_column"], CONFIG["search_column"]] + CONFIG["metadata_columns"]
    query = f"SELECT {', '.join(all_cols)} FROM {CONFIG['table_name']} LIMIT -1 OFFSET {CONFIG['offset']}"
    
    cursor.execute(query)
    rows = cursor.fetchall()
    
    print(f"🔥 Processing {len(rows)} records from '{CONFIG['table_name']}' on {device}...")

    for i in tqdm(range(0, len(rows), CONFIG["batch_size"])):
        chunk = rows[i:i + CONFIG["batch_size"]]
        
        # Batch Encode using your cleaned "Hero Nouns"
        texts = [str(r[1]) if r[1] else "General" for r in chunk]
        embeddings = model.encode(texts) # model.encode handles conversion to list/tensor automatically
        
        upsert_data = []
        for idx, row in enumerate(chunk):
            # Create metadata dict: { 'mark_name': '...', 'class_code': '...', 'industry_category': '...' }
            metadata = {col: str(row[j+2]) if row[j+2] else "N/A" 
                        for j, col in enumerate(CONFIG["metadata_columns"])}
            
            # Add the cleaned text back to metadata so you can display it in results
            metadata["text"] = texts[idx]
            
            upsert_data.append({
                "id": str(row[0]),
                "values": embeddings[idx].tolist(),
                "metadata": metadata
            })
        
        index.upsert(vectors=upsert_data)

    print("✅ Ingestion Complete.")
    conn.close()

if __name__ == "__main__":
    run_ingestion()