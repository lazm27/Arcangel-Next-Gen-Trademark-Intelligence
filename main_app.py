import streamlit as st
import plotly.graph_objects as go
from search import federal_search 
from commonlaw import common_law_search
from advisor import generate_safe_alternatives
from reporter import generate_pdf_report

# NICE CLASSIFICATION - 13TH EDITION (VERSION 2026)
INDUSTRY_MAP = {
    # GOODS (001 - 034)
    "001": "Industrial Chemicals & Raw Materials",
    "002": "Paints, Varnishes & Anti-corrosion",
    "003": "Cosmetics, Cleaning & Non-medicated Toiletries",
    "004": "Industrial Oils, Lubricants & Fuels",
    "005": "Pharmaceuticals, Medical & Veterinary Preparations",
    "006": "Metal Goods & Unprocessed Metals",
    "007": "Machinery, Motors (Non-Land) & Power Tools",
    "008": "Hand Tools, Cutlery & Side Arms",
    "009": "Technology, Software & Scientific (Excludes Eyewear in 2026)",
    "010": "Medical Apparatus (Includes Eyewear/Lenses as of 2026)",
    "011": "Lighting, Heating & Cooling (Excludes Heated Clothing in 2026)",
    "012": "Vehicles & Locomotion (Includes Emergency/Rescue Vehicles)",
    "013": "Firearms, Ammunition & Explosives",
    "014": "Jewelry, Precious Metals & Watches",
    "015": "Musical Instruments",
    "016": "Paper, Stationery & Printed Matter",
    "017": "Rubber, Plastics & Insulation",
    "018": "Leather Goods, Luggage & Umbrellas",
    "019": "Non-Metallic Building Materials",
    "020": "Furniture, Mirrors & Non-Metal Containers",
    "021": "Housewares, Glass & Kitchen Utensils",
    "022": "Ropes, Tents & Fibers",
    "023": "Yarns & Threads",
    "024": "Textiles & Fabrics",
    "025": "Clothing, Footwear & Headwear (Includes Heated Clothing)",
    "026": "Fancy Goods, Ribbons & Embroidery",
    "027": "Floor Coverings & Wall Hangings",
    "028": "Toys, Games & Sporting Goods",
    "029": "Meats, Dairy & Processed Foods",
    "030": "Staple Foods, Spices & Bakery Goods",
    "031": "Agricultural, Grains & Live Animals",
    "032": "Beers, Soft Drinks & Bottled Water",
    "033": "Wines & Spirits (Excludes Beer)",
    "034": "Tobacco, E-cigarettes & Smokers' Articles",
    
    # SERVICES (035 - 045)
    "035": "Advertising, Business Management & Retail Services",
    "036": "Insurance, Finance & Real Estate",
    "037": "Construction, Repair & Installation Services",
    "038": "Telecommunications",
    "039": "Transport, Storage & Travel Arrangement",
    "040": "Material Treatment & Processing",
    "041": "Education, Training & Entertainment",
    "042": "IT, Software Dev & AI-as-a-Service",
    "043": "Hotels, Restaurants & Hospitality",
    "044": "Medical, Beauty & Agricultural Services",
    "045": "Legal, Security & Personal Social Services"
}

st.set_page_config(page_title="Arcangel Engine", layout="wide")

# --- RESTORED STYLING ---
st.markdown("""
    <style>
    /* 1. ADAPTIVE BACKGROUND & SNAP TO TOP */
    .block-container {
        padding-top: 1.5rem !important;
        margin-top: -20px;
    }
    
    /* 2. MODERN GLASSMORPHISM FOR CARDS */
    [data-testid="stMetric"], .stMetric {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2) !important;
        padding: 20px !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important; /* CENTERS HORIZONTALLY */
        justify-content: center !important; /* CENTERS VERTICALLY */
        text-align: center !important;
    }

    /* 3. HIGH-VIBRANCY GRADIENT BUTTONS */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #3b82f6 0%, #2dd4bf 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.6rem 2rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) scale(1.02);
        box-shadow: 0 10px 20px -10px rgba(59, 130, 246, 0.5) !important;
    }

    /* 4. CLEAN FULL-WIDTH TABS */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: rgba(255, 255, 255, 0.05);
        border-radius: 10px 10px 0 0;
        color: #94a3b8;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(59, 130, 246, 0.1) !important;
        color: #3b82f6 !important;
    }
    </style>
""", unsafe_allow_html=True)

    # 1. HEADER
st.markdown("<div class='hero-text'>", unsafe_allow_html=True)
st.title("🛡️ ARCANGEL UNIFIED SEARCH")
st.caption("Next-Gen Trademark Intelligence & Cross-Platform Risk Assessment")
st.markdown("</div>", unsafe_allow_html=True)
with st.sidebar:
    st.header("Search Parameters")
    brand = st.text_input("Brand Name", placeholder="e.g. Sparky")
    niche = st.text_input("Niche", placeholder="e.g. Software")
    class_code = st.number_input("Class Code", 1, 45, 9)
    run = st.button("🔥 Run Analysis", use_container_width=True, type="primary")
    st.divider()
    st.caption("🛡️ System Status")
    st.success("USPTO Nodes: Active")
    st.success("Neural Engine: Ready")

# --- THE LANDING PAGE (Empty State) ---
if not run:
    # --- CSS FOR FULL-WIDTH TABS & ALIGNMENT ---

    # 2. FULL-WIDTH TABS
    tab1, tab2 = st.tabs(["🚀 ANALYTICS CONSOLE", "🏛️ CLASSIFICATION DIRECTORY"])

    with tab1:
        st.markdown("<br>", unsafe_allow_html=True)
        col_text, col_img = st.columns([1.2, 1], gap="large")
        
        with col_text:
            st.markdown("""
                <h2 style='margin-top: 0;'>Strategic Readiness</h2>
                <p style='font-size: 1.1rem; line-height: 1.6; color: #94a3b8;'>
                    Prepare for filing by executing a high-fidelity audit of your brand's digital and legal footprint. 
                    Our engine scans the <b>USPTO TESS database</b> and <b>Global Web Indexes</b> to detect 
                    conflicts before they become costly litigations.
                </p>
            """, unsafe_allow_html=True)
            
            # IMPROVED INSTRUCTIONS
            st.markdown("### ⚡ Protocol")
            st.success("🛰️ **Define Scope:** Input your target brand name and primary market niche.")
            st.success("⚖️ **Verify Class:** Ensure your Industry Code aligns with Nice 2026 standards.")
            st.success("🔥 **Execute:** Trigger neural matching to identify phonetic and visual overlaps.")
            
            st.info("💡 **Expert Insight:** Adding a generic suffix (e.g., 'Inc' or 'Co') reduces matching accuracy. Use only the core brand name.")

        with col_img:
            # Using a reliable placeholder that won't break
            st.image("https://vethanlaw.com/wp-content/uploads/2017/01/shutterstock_650042056.webp", 
                     caption="Arcangel: AI Brand Protection", 
                     use_container_width=True)
            st.image("https://cdn.lawlytics.com/law-media/uploads/4740/267638/large/3890ebe791554540ba6c2e02d3829d55.jpg?1705013703", 
                     caption="Arcangel: Trademark Clearance", 
                     use_container_width=True)


    with tab2:
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("🏛️ USPTO Nice Classification Directory (2026)")
        st.write("Browse or filter the official list of trademark classes to identify your filing category.")

        # 1. Convert the dictionary into a list of dictionaries for the table
        full_data = [{"Class": k, "Industry Description": v} for k, v in INDUSTRY_MAP.items()]
        
        # 2. Add a Search Box specifically for the table
        search_query = st.text_input("🔍 Filter by keyword (e.g. 'Software', 'Jewelry', 'Service')", placeholder="Type to search...")

        # 3. Filter the data based on the search
        if search_query:
            filtered_data = [row for row in full_data if search_query.lower() in row["Industry Description"].lower()]
        else:
            filtered_data = full_data

        # 4. Display as a PROFESSIONAL DATA FRAME
        # use_container_width makes it span the whole screen
        # hide_index=True removes the ugly row numbers
        st.dataframe(
            filtered_data, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "Class": st.column_config.TextColumn("Class Code", width="small"),
                "Industry Description": st.column_config.TextColumn("Official Description")
            }
        )

        if not filtered_data:
            st.warning("No classification matches found for that keyword.")
        
        st.markdown("---")
        st.caption("Note: For multi-purpose brands, you may need to file in multiple classes.")
elif run and brand:
    st.session_state['ai_advice'] = (
    " 🟢 **Risk Assessment Summary**\n\n"
    "Based on the current federal and common-law search results, the identified "
    "risk level is below the critical threshold for mandatory mitigation.\n\n"
    "At this stage, no immediate conflicts requiring corrective action were detected. "
    "You may proceed with the proposed mark, while remaining mindful that final "
    "registrability is subject to examiner review and professional legal advice."
)
    # 1. Fetch from BOTH engines
    fed_results = federal_search(brand, niche, class_code)
    web_results = common_law_search(brand, niche)
    #web_results = common_law_search(brand, niche, class_code)

    
    # 2. Safety Calculation for Gauge
    highest_fed = fed_results[0]['risk_score'] if fed_results else 0
    highest_web = max([w['match_score'] for w in web_results]) if web_results else 0
    overall_risk = max(highest_fed, highest_web)

    # 3. The Visual Gauge
    # --- THE "PRO" GAUGE ---
    # --- THE "UNBLOCKED" GAUGE ---
    # --- THE "VISIBLE" GAUGE ---
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = overall_risk,
        number = {'font': {'color': "white", 'size': 80}, 'suffix': "%"},
        gauge = {
            # 'range' remains 0-100, but we style the axis to stay inside the box
            'axis': {
                'range': [0, 100], 
                'tickwidth': 1, 
                'tickcolor': "white",
                'tickmode': "array",
                'tickvals': [0, 20, 40, 60, 80, 100],
                # This adds a tiny buffer so 0 and 100 labels don't touch the wall
                'tickfont': {'size': 15} 
            },
            'bar': {'color': "rgba(0,0,0,0)"}, 
            'bgcolor': "#1d232d",
            'borderwidth': 0,
            'steps': [
                {'range': [0, 45], 'color': "#10b981"},
                {'range': [45, 75], 'color': "#f59e0b"},
                {'range': [75, 100], 'color': "#ef4444"}
            ],
            'threshold': {
                'line': {'color': "white", 'width': 6}, # Thicker needle for visibility
                'thickness': 0.85,
                'value': overall_risk
            }
        }
    ))

    fig.update_layout(
        paper_bgcolor = 'rgba(0,0,0,0)',
        plot_bgcolor = 'rgba(0,0,0,0)',
        font = {'color': "white"},
        height = 500, # Increased height to prevent vertical clipping
        # --- CRITICAL FIX: Add larger margins on the Left, Right, and Bottom ---
        margin = dict(l=60, r=60, t=80, b=40) 
    )

    st.plotly_chart(fig, use_container_width=True)

    # 4. Metric Row
    m1, m2, m3 = st.columns(3)
    m1.metric("Federal Matches", len(fed_results))
    m2.metric("Web Conflicts", len(web_results))
    m3.metric("Highest Threat Score", f"{overall_risk}/100")

    st.divider()
    # 5. RESTORED DUAL COLUMNS
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏛️ Federal (USPTO)")
        if not fed_results:
            st.success("No significant federal conflicts found.")
        for r in fed_results[:15]:
            # Expander uses the new SMART signals (Emoji + Label)
            with st.expander(f"{r['signal']} | {r['name']}"):
                st.write(f"**Risk Score:** {r['risk_score']}/100")
                st.write(f"Name Similarity: {r['name_sim']}% | Industry: {r['same_ind_label']}")
                st.caption(f"**Services:** {r['goods_services']}")

    with col2:
        st.subheader("🌐 Common Law (Web)")
        if not web_results:
            st.success("No real-world commercial usage detected.")
        for w in web_results:
            # Common Law results usually use info boxes or colored warnings
            st.info(f"**{w['title']}**\n\nScore: {w['match_score']}\n\n[Visit Website]({w['link']})")
    
    # --- THIS IS THE BEST SPOT ---
    # We run the AI Advisor here so the advice is available for the UI below
    master_conflicts = []
    
    for f in fed_results:
        if f['risk_score'] > 50:
            master_conflicts.append(f"Federal Reg: {f['name']} (Class {class_code})")
            
    for w in web_results:
        if w['match_score'] > 50:
            master_conflicts.append(f"Web/Common Law: {w['title']} ({w['link']})")

    if 'ai_advice' not in st.session_state:
        st.session_state['ai_advice'] = "No high-risk conflicts identified. The proposed mark appears legally strong based on current search parameters."

    # 3. TRIGGER ADVISOR WITH MASTER LIST
    if overall_risk > 60:
        with st.status("🔮 Analyzing Federal & Web conflicts...", expanded=True) as status:
            # We pass the NEW master_conflicts list here
            st.session_state['ai_advice'] = generate_safe_alternatives(brand, niche, master_conflicts)
            status.update(label="Analysis Complete!", state="complete", expanded=False)
        
        st.subheader("🤖 AI Brand Strategy")
        st.info(st.session_state['ai_advice'])
    
    st.divider()

    # --- 6. EXPORT SECTION (Always Visible) ---
    st.subheader("🏁 Finalize & Export")
    col_a, col_b = st.columns([2, 1])

    with col_a:
        st.write("Generate a formal clearance report. This includes Federal USPTO data and Common Law findings for your records.")

    with col_b:
        pdf_bytes = generate_pdf_report(
        brand,
        web_results,
        fed_results,
        st.session_state["ai_advice"]
    )

    st.download_button(
        label="📥 Download PDF Report",
        data=pdf_bytes,
        file_name=f"Arcangel_Report_{brand}.pdf",
        mime="application/pdf"
    )



