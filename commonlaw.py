import requests
import json
import os
from rapidfuzz import fuzz
from dotenv import load_dotenv 
import tldextract
from urllib.parse import urlparse
from sentence_transformers import SentenceTransformer, util
from nltk import word_tokenize, pos_tag
from nltk.probability import FreqDist

# Initialize the model once outside your function
science_model = SentenceTransformer('all-MiniLM-L6-v2')

load_dotenv()

    
def common_law_search(brand, niche):
    url = "https://google.serper.dev/search"
    brand_upper = brand.strip().upper()
    
    # 1. THE SEARCH QUERY (Kept your advanced filters)
    query = f'"{brand}" {niche} -site:linkedin.com -site:facebook.com -site:instagram.com -site:twitter.com -site:pinterest.com -site:youtube.com -site:imdb.com' 
    
    payload = json.dumps({
        "q": query,
        "num": 20 
    })
    
    headers = {
        'X-API-KEY': os.getenv("SERPER_API_KEY"),
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(url, headers=headers, data=payload)
        response.raise_for_status()
        search_data = response.json()
        raw_results = search_data.get('organic', [])
        print(f"\n--- DEBUG: RAW SEARCH RESULTS ({len(raw_results)} found) ---")
        for i, item in enumerate(raw_results, 1):
            print(f"{i}. {item.get('link')}") # Debug: Print the organic results
            print(f"   Title: {item.get('title')}")
            print(f"   Snippet: {item.get('snippet')}\n")
        brand_upper = brand.strip().upper()
        niche_upper = niche.strip().upper()
        
        refined_results = []
        seen_domains = set()
        
        for item in search_data.get('organic', []):
            link = item.get('link', '')
            title = item.get('title', '').upper()
            snippet = item.get('snippet', '').upper()
            
            # 1. DOMAIN EXTRACTOR
            ext = tldextract.extract(link)
            domain_brand = ext.domain.upper() # e.g., "RARECARAT"
            # We use a fallback just in case the URL is unusual (like an IP address)
            root_domain = (ext.top_domain_under_public_suffix or ext.domain).lower()
            
            if root_domain in seen_domains: continue

            # --- 🔥 THE IDENTITY LOCK 🔥 ---
            # If "CARAT" is not in "RARECARAT" (domain) and not in the Title, 
            # it's just a general jewelry site like Tiffany. Skip it.
            brand_upper = brand_upper.replace(" ", "").replace("-", "")
            domain_brand = domain_brand.replace(" ", "").replace("-", "")
            
            if brand_upper not in domain_brand:
                continue

            # --- THE TITLE OVERRIDE LOGIC (CLEAN) ---
            raw_title = item.get('title', '')

            if domain_brand.upper() in raw_title.upper():
                display_title = raw_title
            else:
                display_title = domain_brand

 
            # 2. BRAND SIMILARITY
            name_score = max(
                fuzz.ratio(brand_upper, domain_brand),
                fuzz.partial_ratio(brand_upper, domain_brand),
                fuzz.token_set_ratio(brand_upper, domain_brand)
            )


            # --- 1. Tokenize and POS-tag ---
            text_blob = f"{title} {snippet}"
            tokens = [w.lower() for w in word_tokenize(text_blob) if w.isalpha()]
            tagged = pos_tag(tokens)

            # --- 2. Extract nouns excluding the brand ---
            nouns = [word for word, pos in tagged if pos.startswith('NN') and word.upper() != brand_upper]

            if nouns:
                fdist = FreqDist(nouns)
                top_words = [word for word, _ in fdist.most_common(5)]  # pick top 5 nouns

                # --- 3. Compute niche similarity using top nouns ---
                niche_embedding = science_model.encode(niche, convert_to_tensor=True)
                similarity_scores = []
                for word in top_words:
                    word_embedding = science_model.encode(word, convert_to_tensor=True)
                    score = util.cos_sim(niche_embedding, word_embedding).item() * 100
                    similarity_scores.append(score)

                niche_match = max(similarity_scores)
            else:
                niche_match = 0

            # Hard pass if niche completely irrelevant
            if niche_match < 30:
                continue


            # 4. FINAL WEIGHTED CALCULATION
            final_score = (name_score * 0.8) + (niche_match * 0.2)
            
            # 5. THE THRESHOLD
            if final_score < 40: # Lowered slightly because the Lock (above) does the heavy lifting
                continue

            # 6. URL CLEANING
            parsed = urlparse(link)
            # Reconstructs only the scheme (https) and the main domain (netloc)
            clean_url = f"{parsed.scheme}://{parsed.netloc}/"
            
            seen_domains.add(root_domain)
            
            refined_results.append({
                "title": display_title,
                "link": clean_url,
                "match_score": round(final_score, 1),
                "status": "🔴 CRITICAL" if final_score > 85 else "🟠 HIGH" if final_score > 70 else "🟡 MEDIUM",
                "snippet": item.get('snippet')
            })

        sorted_results = sorted(refined_results, key=lambda x: x['match_score'], reverse=True)
        return sorted_results
    
    except Exception as e:
        print(f"Web Search Error: {e}")
        return []
    
results = common_law_search(" Kane  ", " Diamond Rings  ")
if not results:
    print("No relevant web results found.")
else:
    links = [item['link'] for item in results]
    for link in links:
        print(link)