#!/usr/bin/env python3
"""
patch_docx.py
=============
Replaces every [ SCREENSHOT — label ] placeholder in the Word report
with the real image (logo or screenshot).
"""

import io
import os
import re
import time
import requests
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

# ── Paths ─────────────────────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(SCRIPT_DIR, "images")
DIAGRAMS_DIR = os.path.join(SCRIPT_DIR, "diagrams")
INPUT_DOC = os.path.join(SCRIPT_DIR, "Rapport_PFA_Chatify_v2.docx")
OUTPUT_DOC = os.path.join(SCRIPT_DIR, "Rapport_PFA_Chatify_final.docx")

os.makedirs(IMAGES_DIR, exist_ok=True)

# ── Logo download table ───────────────────────────────────────────────────────
LOGO_DOWNLOADS = {
    "logo_react.png": "https://avatars.githubusercontent.com/u/6412038?s=200&v=4",
    "logo_vite.png": "https://avatars.githubusercontent.com/u/65625612?s=200&v=4",
    "logo_tailwind.png": "https://avatars.githubusercontent.com/u/67109815?s=200&v=4",
    "logo_nodejs.png": "https://avatars.githubusercontent.com/u/9950313?s=200&v=4",
    "logo_mongodb.png": "https://avatars.githubusercontent.com/u/45120?s=200&v=4",
    "logo_socketio.png": "https://avatars.githubusercontent.com/u/1963756?s=200&v=4",
    "logo_vscode.png": "https://avatars.githubusercontent.com/u/5047891?s=200&v=4",
    "logo_postman.png": "https://avatars.githubusercontent.com/u/10251060?s=200&v=4",
    "logo_git.png": "https://git-scm.com/images/logo@2x.png",
    "logo_github.png": "https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png",
    "logo_daisyui.png": "https://avatars.githubusercontent.com/u/79791191?s=200&v=4",
    "logo_zustand.png": "https://raw.githubusercontent.com/pmndrs/zustand/main/examples/demo/public/favicon.ico",
    "logo_groq.png": "https://avatars.githubusercontent.com/u/114172073?s=200&v=4",
    "logo_cloudinary.png": "https://avatars.githubusercontent.com/u/1460763?s=200&v=4",
    "logo_resend.png": "https://avatars.githubusercontent.com/u/109700168?s=200&v=4",
    "logo_arcjet.png": "https://avatars.githubusercontent.com/u/121134716?s=200&v=4",
    "logo_express.png": "https://avatars.githubusercontent.com/u/5658226?s=200&v=4",
    "screen_scrum.png": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/58/Scrum_process.svg/1280px-Scrum_process.svg.png",
    "screen_global_uc.png": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1d/Use_case_restaurant_model.svg/1024px-Use_case_restaurant_model.svg.png",
}

LABEL_MAP = {
    "SCRUM Framework Diagram": ("screen_scrum.png", 5.0),
    "Global Use Case Diagram — Chatify System": ("screen_global_uc.png", 5.0),
    "React 19 Logo": ("logo_react.png", 1.8),
    "Vite Logo": ("logo_vite.png", 1.8),
    "Zustand Logo": ("logo_zustand.png", 1.8),
    "Tailwind CSS Logo": ("logo_tailwind.png", 1.8),
    "DaisyUI Logo": ("logo_daisyui.png", 1.8),
    "Node.js v20 Logo": ("logo_nodejs.png", 1.8),
    "Express.js Logo": ("logo_express.png", 1.8),
    "MongoDB + Mongoose Logo": ("logo_mongodb.png", 1.8),
    "Socket.io Logo": ("logo_socketio.png", 1.8),
    "Groq Cloud + Llama 3.1 Logo": ("logo_groq.png", 1.8),
    "Cloudinary Logo": ("logo_cloudinary.png", 1.8),
    "Resend Logo": ("logo_resend.png", 1.8),
    "Arcjet Logo": ("logo_arcjet.png", 1.8),
    "Visual Studio Code Interface": ("logo_vscode.png", 1.8),
    "Postman Interface": ("logo_postman.png", 1.8),
    "Git Interface": ("logo_git.png", 1.8),
    "GitHub Interface": ("logo_github.png", 1.8),
    "Sign Up Interface": ("Signup.png", 5.2),
    "Login Interface": ("Login.png", 5.2),
    "Chat Interface with Sidebar and Message Area": ("Working chatbot and location changing to chat since you started a conversation with it .png", 5.2),
    "Theme Switcher Panel (DaisyUI Themes)": ("Menu.png", 5.2),
    "Main Chat Interface with Real-Time Messaging": ("Working chatbot and location changing to chat since you started a conversation with it .png", 5.2),
    "Online Presence Indicator on Contact List": ("Contacts section.png", 5.2),
    "AI Chatbot Interface": ("Chatbot.png", 5.2),
}

WELCOME_EMAIL_FILE = "Welcome chatify mail.png"
WELCOME_EMAIL_CAPTION = "Fig : Welcome Email sent via Resend upon successful registration"

def download_logos():
    print("\n-- Downloading logos ---------------------------------------------")
    headers = {"User-Agent": "Mozilla/5.0"}
    for fname, url in LOGO_DOWNLOADS.items():
        dest = os.path.join(IMAGES_DIR, fname)
        if os.path.exists(dest) and os.path.getsize(dest) > 200:
            continue
        try:
            resp = requests.get(url, timeout=10, headers=headers)
            if resp.status_code == 200:
                with open(dest, "wb") as f:
                    f.write(resp.content)
                print(f"   [v]  Downloaded {fname}")
        except Exception as e:
            print(f"   [x]  Failed {fname}: {e}")

def patch_document():
    print("\n-- Patching document ---------------------------------------------")
    doc = Document(INPUT_DOC)
    pattern = re.compile(r"\[ SCREENSHOT [—\u2014ù] (.+?) \]")
    
    replaced_count = 0
    login_caption_para = None

    # We iterate over paragraphs and modify them in place. 
    # This is safe as long as we don't change the number of paragraphs in this loop.
    for para in doc.paragraphs:
        text = para.text.strip()
        
        # Track login caption for welcome email injection
        if "Login Interface" in text and text.startswith("Fig"):
            login_caption_para = para

        if "[ SCREENSHOT" in text:
            match = pattern.search(text)
            if match:
                label = match.group(1)
                if label in LABEL_MAP:
                    fname, width_in = LABEL_MAP[label]
                    img_path = os.path.join(IMAGES_DIR, fname)
                    
                    # Fallbacks
                    if not os.path.exists(img_path):
                        img_path = os.path.join(DIAGRAMS_DIR, fname)
                    if not os.path.exists(img_path):
                        if label == "Global Use Case Diagram — Chatify System":
                            img_path = os.path.join(DIAGRAMS_DIR, "s2_uc.png")
                        elif label == "SCRUM Framework Diagram":
                            img_path = os.path.join(DIAGRAMS_DIR, "s1_arch.png")

                    if os.path.exists(img_path):
                        para.text = "" # Clear placeholder text
                        run = para.add_run()
                        run.add_picture(img_path, width=Inches(width_in))
                        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        print(f"   [v]  Replaced: {label}")
                        replaced_count += 1
                    else:
                        print(f"   [x]  Missing: {fname} for {label}")

    # Inject welcome email
    welcome_path = os.path.join(IMAGES_DIR, WELCOME_EMAIL_FILE)
    if login_caption_para and os.path.exists(welcome_path):
        try:
            # Create image paragraph
            from docx.oxml import OxmlElement
            from docx.text.paragraph import Paragraph
            
            # Insert after the login caption
            new_p_img = OxmlElement("w:p")
            login_caption_para._p.addnext(new_p_img)
            img_para = Paragraph(new_p_img, login_caption_para._parent)
            img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            img_para.add_run().add_picture(welcome_path, width=Inches(5.2))
            
            # Insert caption after the image
            new_p_cap = OxmlElement("w:p")
            new_p_img.addnext(new_p_cap)
            cap_para = Paragraph(new_p_cap, login_caption_para._parent)
            cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = cap_para.add_run(WELCOME_EMAIL_CAPTION)
            run.bold = True
            run.font.size = Pt(10)
            
            print("   [v]  Injected Welcome Email")
            replaced_count += 1
        except Exception as e:
            print(f"   [x]  Failed to inject welcome email: {e}")

    doc.save(OUTPUT_DOC)
    print(f"\n   Done! Replaced {replaced_count} items.")
    print(f"   Saved to: {OUTPUT_DOC}")

if __name__ == "__main__":
    download_logos()
    patch_document()
