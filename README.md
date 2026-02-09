# 🛡️ Arcangel: Next-Gen Trademark Intelligence Engine

Arcangel is a high-fidelity trademark clearance platform designed to bridge the gap between **Federal USPTO records** and **Common Law web presence**. It utilizes a "Hybrid-Engine" approach to detect phonetic, semantic, and visual brand conflicts before they reach the litigation stage.

---

## 🚀 Key Features

### 1. **Triple-Layer Conflict Detection**
* **Federal Search (SQL):** Direct interrogation of the USPTO database for exact and near-match registrations.
* **Semantic Vector Search:** Uses Pinecone and Sentence-Transformers to find "conceptually similar" brands that traditional keyword searches miss.
* **Phonetic Matching:** Employs the `Jellyfish` library to identify "Sound-Alike" risks (e.g., "Spark" vs. "Sparq").

### 2. **Neural Web Indexing**
* Real-time "Common Law" search via **Serper API**. 
* Scans live commercial activity across the web to detect brands that are "In Use" but not yet registered.

### 3. **Adaptive UI/UX**
* **System-Aware Theme:** Automatically transitions between Light and Dark modes based on user OS settings.
* **Risk Visualization:** A dynamic Plotly-powered gauge that synthesizes search data into a 0-100% "Threat Score."

---

## 🛠️ Tech Stack

- **Frontend:** [Streamlit](https://streamlit.io/) (Adaptive Dashboard)
- **Search Logic:** Python, Jellyfish (Phonetic), RapidFuzz (String Similarity)
- **Vector Database:** [Pinecone](https://www.pinecone.io/)
- **Large Language Model:** Gemini-1.5-Flash (via Google AI Studio)
- **Data Source:** 10.5GB USPTO XML Metadata (Pre-processed via custom parser)

---

## 📦 Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/lazm27/Arcangel-Next-Gen-Trademark-Intelligence.git](https://github.com/lazm27/Arcangel-Next-Gen-Trademark-Intelligence.git)
cd Arcangel-Next-Gen-Trademark-Intelligence
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory and add your API credentials.
This file is ignored by Git for security.

```env
SERPER_API_KEY=your_serper_key_here
PINECONE_API_KEY=your_pinecone_key_here
GEMINI_API_KEY=your_gemini_key_here
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
streamlit run main_app.py
```

---

## Project Structure

* `main_app.py` — UI orchestration and application state
* `search.py` — USPTO trademark search logic (federal search logic)
* `commonlaw.py` — Web-based common law search
* `advisor.py` — AI-generated analysis and guidance
* `data_preprocessing/` — USPTO XML parsing and normalization scripts

---

## Disclaimer

This tool is intended for preliminary trademark intelligence and risk assessment only.
It does **not** constitute legal advice. Consult a qualified trademark attorney before making filing decisions.

```

