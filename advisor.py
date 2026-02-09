# advisor.py
from google import genai
import os
from dotenv import load_dotenv
load_dotenv()
import time

def generate_safe_alternatives(original_name, niche, found_conflicts):
    client = genai.Client()
    #blocked_list = [item['title'] for item in found_conflicts]
    
    prompt = f"""
        Suggest 5 unique trademark alternatives for the brand '{original_name}' in the '{niche}' industry.

        CRITICAL REQUIREMENTS:
        1. Do NOT suggest names that are similar to any of the following existing brands: {found_conflicts if found_conflicts else 'None'}.
        2. Ensure each suggestion is **truly unique** by checking online for existing brands in the '{niche}' space.
        3. The suggestions should have **some connection to the original name** in style, feel, or meaning, but not be similar in spelling or sound. For example, if the original name is 'Kane' or 'Cane', you could suggest 'Sparkane' or similar conceptual variations.
        4. Focus on creative naming strategies:
        - Portmanteaus (blended words)
        - Abstract, Latin-inspired, or invented words
        - Modern, minimalist, or stylistic variations

        5. Provide a **brief explanation** for each suggestion describing why it fits the brand style or the niche.

        – Similar-Sounding Variations:
        - Generate **up to 5 names** that **sound similar to the original brand** (like minor variations or including part of the original word) while remaining unique.
        - Only include this section if it’s relevant and meaningful. For example, if the original name is 'Kane', you might suggest 'SparkCane' or 'Kain' here, but only if they are not already existing brands in the same industry.

        OPTIONAL SECTION:
        If you have ideas for alternative names that are **not related to the original name** but are still relevant, unique, and available in the '{niche}' space, list them under a heading: "Other Unique Suggestions". Include explanations for these as well.

        Make sure the suggestions are meaningful, relevant to the '{niche}' industry, and not generic or random words like 'Elixir' unless they genuinely convey the brand’s essence.
    """

    # --- RETRY LOGIC ---
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3-flash-preview", 
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "503" in str(e) or "overloaded" in str(e):
                print(f"⚠️ Server busy (Attempt {attempt+1}/3). Retrying in 2s...")
                time.sleep(2)
                continue
            else:
                return f"Error: {str(e)}" # Catch other errors
                
    return "AI Advisor is currently overwhelmed. Please try again in a few minutes."