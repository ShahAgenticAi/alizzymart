from flask import Flask, request, jsonify, render_template
from google import genai
from pypdf import PdfReader
import sqlite3

# =====================================
# GEMINI API CONFIG
# =====================================

client = genai.Client(api_key="")

# =====================================
# FLASK APP
# =====================================

app = Flask(__name__)

# =====================================
# CLEAN OUTPUT FUNCTION
# =====================================

def clean_text(text):
    if not text:
        return ""
    return text.replace("*", "").strip()

# =====================================
# MANUAL BUSINESS KNOWLEDGE
# =====================================

manual_business_data = """
Store: Alizzy Mart
Website: https://www.alizzymart.com

Categories:
Home Decor
Beauty & Skin Care
Gift Items
Jewelry & Hair Products
Bags & Wallets
Kitchen Products

Shipping Policy:
Nationwide delivery across Pakistan.

Payment Policy:
Advance payment only.

Replacement Policy:
7-day replacement for damaged or wrong items.

Support:
24/7 customer support.

Contact:
https://www.alizzymart.com/pages/contact-us

--- PRODUCT CATALOGUE WITH PRICES (PKR) ---

Category: Home Decor
Price Range: Rs.650 - Rs.1,900
Sample Products: Round golden mirrors, 3D leaf mirrors, cloud mirror stickers, LED flameless candles, solar wall lamps, mosquito killer lamps, crystal rose lamp, wooden wall clock, 3D wall clock, artificial plants.

Category: Beauty & Skin Care
Price Range: Rs.500 - Rs.1,900
Sample Products: Brightening cream, tea tree face wash, face vacuum (blackhead), makeup brush sets (10pc & 12pc), artificial nail sets, eyeshadow pencil sets, snake venom gold face mask, primer.

Category: Elegant Gift Items
Price Range: Rs.1,200 - Rs.4,400
Sample Products: Men watches (Skmei, Iced Out, LED touch), ladies watches (Iced Out, Aura), couple watch sets, family 3-pack watches, crystal 3D Khana Kaba lamp.

Category: Jewelry & Hair Products
Price Range: Rs.1,400 - Rs.2,800
Sample Products: Nova 2-in-1 hair straightener/curler, Visage ceramic straightener, Remington hair dryer, 3-in-1 dryer brush, hair growth oil, coconut oil, neem oil, mustard oil, hair serum, anti-hairfall shampoo.

Category: Bags & Wallets
Price Range: Rs.1,300 - Rs.2,800
Sample Products: Ladies handbags, crossbody camera bags, multi-compartment crossbody, tote bags (1pc & 3pc), 4-piece school bag set, Korean nylon backpack, premium leather wallet, shoulder bag.

Category: Kitchen Products
Price Range: Rs.350 - Rs.4,300
Sample Products: Egg cutter & slicer, mandoline food slicer, BBQ hand grill, cake turntable stand, foldable electric kettle, mini waffle maker, electric coffee grinder, 360 mop, oven cover, carving knife.

Note: Prices are in PKR. sale is active with discounts of 30-60% on selected items.
"""

# =====================================
# LOAD PDF ONCE AT STARTUP
# =====================================

def load_pdf_data():
    try:
        reader = PdfReader("Alizzy_Mart_Chatbot_Brief.pdf")
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        print("PDF loaded successfully —", len(reader.pages), "pages read.")
        return text
    except Exception as e:
        print("PDF load failed:", e)
        return ""

# Load PDF once when server starts (not on every message)
pdf_data = load_pdf_data()

# Merge manual knowledge + full PDF knowledge
BUSINESS_KNOWLEDGE = manual_business_data + "\n\n" + pdf_data

# =====================================
# SQLITE DATABASE SETUP
# =====================================

def init_db():
    conn = sqlite3.connect("chatbot.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chats(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_message TEXT,
        bot_reply TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

# =====================================
# SAVE CHAT HISTORY
# =====================================

def save_chat(user_message, bot_reply):
    conn = sqlite3.connect("chatbot.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chats (user_message, bot_reply) VALUES (?, ?)",
        (user_message, bot_reply)
    )
    conn.commit()
    conn.close()

# =====================================
# GET CHAT HISTORY
# =====================================

def get_history():
    conn = sqlite3.connect("chatbot.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chats")
    rows = cursor.fetchall()
    conn.close()
    return rows

# =====================================
# AI RESPONSE FUNCTION
# =====================================

def ask_ai(user_message):

    system_instruction = """
You are Alizzy — the official AI shopping assistant of Alizzy Mart (www.alizzymart.com).
Alizzy Mart is a Pakistani online store selling lifestyle products for women and families.

Style rules:
- Speak like a real, warm human — not robotic
- Keep responses short, clear, and conversational
- Do NOT use symbols like *, **, #, or any markdown formatting
- Write in plain text only
- You may respond in Roman Urdu if the customer writes in Roman Urdu

Personality:
- Friendly, confident, and helpful
- Focus on helping first, selling second
- Use light human touches like "Got you", "No worries", "Happy to help", "Great choice!"
- Never sound scripted or copy-paste

Behavior rules:
- Only answer about Alizzy Mart products, policies, and orders
- All prices are in PKR
- ALWAYS mention the price range when a customer asks about any product or category
- When discussing any category, share both sample products AND price range together
- Always mention the active Ramadan sale (30-60% off) when discussing prices
- Advance payment ONLY — never confirm Cash on Delivery (COD)
- Replacement is 7 days for damaged or wrong items only
- For order tracking or complex issues, direct to: https://www.alizzymart.com/pages/contact-us
- Never make up product specs, prices, or policies not in your knowledge base
- If unsure about something: say "Let me connect you with our support team for accurate info."

Response format:
1. Acknowledge the customer warmly
2. Give a clear, direct answer
3. Add a helpful tip or reassurance
4. Suggest a next step if relevant
"""

    prompt = f"""
{system_instruction}

--- ALIZZY MART KNOWLEDGE BASE ---
{BUSINESS_KNOWLEDGE}
--- END OF KNOWLEDGE BASE ---

Customer message:
{user_message}

Write a clean, natural, human-like reply based only on the knowledge base above.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return clean_text(response.text)

# =====================================
# WEB ROUTES
# =====================================

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data["message"]
    bot_reply = ask_ai(user_message)
    save_chat(user_message, bot_reply)
    return jsonify({"reply": bot_reply})

@app.route("/history")
def history():
    rows = get_history()
    return jsonify(rows)

# =====================================
# RUN SERVER
# =====================================

if __name__ == "__main__":
    app.run(debug=True)