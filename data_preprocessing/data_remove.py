import sqlite3
import nltk
from collections import Counter
import re

# Download the "brains" - Now including punkt_tab for newer NLTK versions
nltk.download('punkt')
nltk.download('punkt_tab')  # <--- THE FIX
nltk.download('averaged_perceptron_tagger_eng') # Note: use 'averaged_perceptron_tagger_eng' for newer versions too

def get_hero_nouns(text):
    if not text:
        return None
    
    # 1. NUKE BOILERPLATE: Cut anything after "The mark consists of" or "The wording"
    # This also helps keep it as NULL if nothing else exists
    text = re.split(r"(?i)the mark consists of", text)[0]
    text = re.split(r"(?i)the wording", text)[0].strip()
    
    if len(text) < 3:
        return None

    # 2. NLP Part-of-Speech Tagging
    tokens = nltk.word_tokenize(text)
    tagged = nltk.pos_tag(tokens)
    
    # 3. Filter for Nouns Only (NN, NNS, NNP)
    # This automatically kills "namely", "including", "specifically"
    nouns = [word.lower() for word, pos in tagged if pos.startswith('NN')]
    
    # 4. Filter out generic "filler" nouns that often sneak in
    filler = {'use', 'field', 'purpose', 'parts', 'type', 'mark', 'font', 'stylized'}
    clean_nouns = [n for n in nouns if n not in filler and len(n) > 2]
    
    # 5. Frequency Count: The most repeated words are the "core" products
    counts = Counter(clean_nouns)
    hero_list = [word.title() for word, count in counts.most_common(3)]
    
    return ", ".join(hero_list) if hero_list else None

def update_database():
    db_path = "trademark_tracker.db" # <--- Change to your actual file
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Get all records to process
    cursor.execute("SELECT serial_number, goods_services FROM trademarks")
    rows = cursor.fetchall()
    print(f"🔄 Processing {len(rows)} records...")

    # Prepare data for bulk update
    update_payload = []
    null_count = 0
    
    for sn, raw_text in rows:
        cleaned_nouns = get_hero_nouns(raw_text)
        if cleaned_nouns is None:
            null_count += 1
        update_payload.append((cleaned_nouns, sn))

    # 🚀 BULK UPDATE: Much faster than a loop
    cursor.executemany("UPDATE trademarks SET goods_services = ? WHERE serial_number = ?", update_payload)
    
    conn.commit()
    conn.close()
    
    print("--- Cleanup Complete ---")
    print(f"✅ Total Processed: {len(rows)}")
    print(f"🗑️ Set to NULL (Boilerplate only): {null_count}")
    print(f"💎 High-Signal Nouns saved: {len(rows) - null_count}")

if __name__ == "__main__":
    update_database()