from fpdf import FPDF
import re

from streamlit import pdf

# -------------------- HARD UNICODE KILL SWITCH --------------------
def force_latin(text):
    if not text:
        return ""
    return (
        text
        .replace("—", "-")
        .replace("–", "-")
        .replace("’", "'")
        .replace("‘", "'")
        .replace("“", '"')
        .replace("”", '"')
        .replace("•", "-")
        .encode("latin-1", "ignore")
        .decode("latin-1")
    )

def clean_ai_markdown(text):
    if not text:
        return ""
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)   # remove **bold**
    text = re.sub(r"#+\s*", "", text)              # remove ### headers
    text = text.replace("* ", "- ")
    return force_latin(text)

# -------------------- PDF TEMPLATE --------------------
class ArcangelReport(FPDF):
    def header(self):
        self.set_fill_color(29, 35, 45)
        self.rect(0, 0, 210, 35, "F")
        self.set_font("Helvetica", "B", 22)
        self.set_text_color(255, 255, 255)
        self.set_y(10)
        self.cell(0, 10, "ARCANGEL ENGINE", 0, 1, "C")
        self.set_font("Helvetica", "", 10)
        self.cell(0, 5, "Unified Trademark Clearance Report", 0, 1, "C")
        self.ln(20)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(130, 130, 130)
        self.cell(0, 10, f"Confidential Analysis - Page {self.page_no()}", 0, 0, "C")

# -------------------- MAIN GENERATOR --------------------
def generate_pdf_report(brand, web_results, fed_results, ai_advice):
    pdf = ArcangelReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # ---------------- EXECUTIVE SUMMARY ----------------
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, force_latin(f"Trademark Clearance Analysis: {brand.upper()}"), 0, 1)

    all_scores = (
        [w.get("match_score", 0) for w in web_results] +
        [f.get("risk_score", 0) for f in fed_results]
    )
    max_risk = int(max(all_scores)) if all_scores else 0

    pdf.set_fill_color(240, 240, 240)
    pdf.cell(0, 12, f"OVERALL THREAT SCORE: {max_risk}%", 0, 1, fill=True)
    pdf.ln(8)

    # ---------------- FEDERAL (HIGHEST RISK FIRST) ----------------
    if fed_results:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "HIGHEST RISK - FEDERAL (USPTO)", 0, 1)
        pdf.ln(3)

        fed_sorted = sorted(fed_results, key=lambda x: x.get("risk_score", 0), reverse=True)

        for res in fed_sorted[:8]:
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(
                0,
                7,
                force_latin(f"{res.get('name','Unknown')} - Risk {int(res.get('risk_score',0))}%"),
                0,
                1
            )

            pdf.set_font("Helvetica", "", 9)
            pdf.cell(
                0,
                5,
                force_latin(
                    f"Class: {res.get('class_code','N/A')} | Status: {res.get('status','N/A')}"
                ),
                0,
                1
            )

            services = res.get("goods_services")
            if services:
                pdf.multi_cell(0, 5, force_latin(f"Services: {services}"))

            pdf.ln(4)

    # ---------------- COMMON LAW ----------------
    if web_results:
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "COMMON LAW - REAL WORLD USAGE", 0, 1)
        pdf.ln(3)

        web_sorted = sorted(web_results, key=lambda x: x.get("match_score", 0), reverse=True)

        for res in web_sorted[:8]:
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(
                0,
                7,
                force_latin(f"{res.get('title','Unknown')} - {int(res.get('match_score',0))}% Match"),
                0,
                1
            )

            pdf.set_font("Helvetica", "", 9)
            pdf.multi_cell(
                0,
                5,
                force_latin(f"Source: {res.get('link','')}")
            )
            pdf.ln(3)

    # ---------------- AI STRATEGY (LAST) ----------------
    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_fill_color(230, 240, 255)
    pdf.cell(0, 10, "AI BRAND STRATEGY & SAFE ALTERNATIVES", 0, 1, fill=True)
    pdf.ln(3)

    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, clean_ai_markdown(ai_advice))

    pdf.ln(10)
    pdf.set_font('Helvetica', 'I', 9)
    pdf.set_text_color(128, 128, 128)
    pdf.multi_cell(0, 5, "Disclaimer: This is not legal advice; consult a trademark attorney for final clearance.")


    # ---------------- RETURN BYTES (STREAMLIT SAFE) ----------------
    return pdf.output(dest="S").encode("latin-1")
