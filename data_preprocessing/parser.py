from lxml import etree
import sqlite3
import os

# ==========================================
# 1. INDUSTRY CATEGORY MAPPING (Nice Class)
# ==========================================
INDUSTRY_MAP = {
    "001": "Chemicals", "002": "Paints & Varnishes", "003": "Cosmetics & Cleaning Preparations",
    "004": "Lubricants & Fuels", "005": "Pharmaceuticals", "006": "Metal Goods",
    "007": "Machinery", "008": "Hand Tools", "009": "Electronics, Software & Scientific Apparatus",
    "010": "Medical Apparatus", "011": "Environmental Control (Heating/Cooling)", "012": "Vehicles",
    "013": "Firearms & Explosives", "014": "Jewelry & Precious Metals", "015": "Musical Instruments",
    "016": "Paper Goods & Printed Matter", "017": "Rubber & Plastic Goods", "018": "Leather Goods",
    "019": "Non-Metallic Building Materials", "020": "Furniture", "021": "Housewares & Glass",
    "022": "Cordage & Fibers", "023": "Yarns & Threads", "024": "Fabrics",
    "025": "Clothing & Apparel", "026": "Fancy Goods (Ribbons/Embroidery)", "027": "Floor Coverings",
    "028": "Toys & Sporting Goods", "029": "Meats & Processed Foods", "030": "Staple Foods (Coffee/Bread/Spices)",
    "031": "Natural Agricultural Products", "032": "Light Beverages (Beer/Soda/Water)", 
    "033": "Wines & Spirits", "034": "Smokers' Articles",
    "035": "Advertising & Business Services", "036": "Insurance & Financial Services",
    "037": "Building Construction & Repair", "038": "Telecommunications", "039": "Transportation & Storage",
    "040": "Treatment of Materials", "041": "Education & Entertainment", 
    "042": "Science, Technology & Software Development", "043": "Hotels & Restaurants",
    "044": "Medical, Beauty & Agricultural Services", "045": "Personal, Social & Legal Services"
}

STATUS_LOOKUP = {
    "630": "New Application", "641": "Office Action Issued", "680": "Approved for Publication",
    "686": "Published for Opposition", "700": "REGISTERED", "602": "Abandoned",
}

# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================
def get_industry_name(class_code):
    """Maps numerical codes to human-readable industry names."""
    if not class_code: return "Unknown"
    clean_code = str(class_code).strip().zfill(3)
    
    # Handle specific USPTO edge cases
    extras = {"00A": "Certification Mark (Goods)", "00B": "Certification Mark (Services)", "200": "Membership Mark"}
    return extras.get(clean_code, INDUSTRY_MAP.get(clean_code, "Miscellaneous Industry"))

# ==========================================
# 3. DATABASE OPERATIONS
# ==========================================
def setup_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trademarks (
            serial_number TEXT PRIMARY KEY,
            mark_name TEXT,
            status_code TEXT,
            status_meaning TEXT,
            filing_date TEXT,
            attorney_name TEXT,
            class_code TEXT,
            industry_category TEXT,
            goods_services TEXT,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    return conn

def save_to_db(cursor, data):
    meaning = STATUS_LOOKUP.get(data['status'], f"Unknown ({data['status']})")
    industry_cat = get_industry_name(data['class_code'])
    
    cursor.execute('''
        INSERT OR REPLACE INTO trademarks 
        (serial_number, mark_name, status_code, status_meaning, 
         filing_date, attorney_name, class_code, industry_category, goods_services)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['serial'], data['name'], data['status'], meaning, 
        data['filing_date'], data['attorney'], data['class_code'], 
        industry_cat, data['goods_services']
    ))

# ==========================================
# 4. XML PARSER (HIGH PERFORMANCE)
# ==========================================
def parse_trademarks(xml_file, db_path):
    conn = setup_db(db_path)
    cursor = conn.cursor()
    
    # Use iterparse to handle massive files without crashing RAM
    context = etree.iterparse(xml_file, events=("end",), tag="case-file")
    count = 0
    
    print(f"Starting parse of {xml_file}...")
    
    for event, elem in context:
        serial = elem.findtext("serial-number")
        name = elem.findtext(".//mark-identification")
        status = elem.findtext(".//status-code")
        filing_date = elem.findtext(".//filing-date")
        attorney = elem.findtext(".//attorney-name")
        
        # Pulling Class Code (Priority-code is most accurate)
        class_code = elem.findtext(".//primary-code") or elem.findtext(".//international-code")

        # Extract messy Goods/Services text
        gs_text = elem.findtext(".//case-file-statements/case-file-statement/text")
        if not gs_text:
            texts = elem.xpath(".//case-file-statement/text/text()")
            gs_text = " ".join(texts) if texts else "No description provided"

        # Filter out 'Dead' marks to keep DB clean
        dead_codes = ['602', '606', '610', '400']
        if name and status and (status not in dead_codes):
            save_to_db(cursor, {
                'serial': serial, 'name': name, 'status': status,
                'filing_date': filing_date, 'attorney': attorney,
                'class_code': class_code, 'goods_services': " ".join(gs_text.split())
            })
            count += 1
            if count % 1000 == 0:
                conn.commit()
                print(f"Processed {count} marks...")

        # Memory Cleanup (Crucial for lxml)
        elem.clear()
        while elem.getprevious() is not None:
            del elem.getparent()[0]

    conn.commit()
    conn.close()
    print(f"Finished! Successfully saved {count} active trademarks.")

# RUN
if __name__ == "__main__":
    DATA_FILE = "dataset/part_86.xml"
    DB_FILE = "trademark_tracker.db"
    if os.path.exists(DATA_FILE):
        parse_trademarks(DATA_FILE, DB_FILE)
    else:
        print(f"Error: {DATA_FILE} not found.")