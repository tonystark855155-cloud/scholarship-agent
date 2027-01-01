import os
import feedparser
import requests
from google import genai

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

client = genai.Client(api_key=GEMINI_API_KEY)

DOMAINS = [
    "opportunitiescorners.com",
    "scholarshipscorner.website",
    "scholarshipsads.com",
    "scholars4dev.com",
    "youthop.com",
    "studyabroad.pk",
    "brightscholarship.com",
    "globalscholarships.com",
    "scholarshiproar.com",
    "eduvision.edu.pk"
]

USER_PROFILE = """
- Nationality: Pakistani
- Current Qualification: FSc / Intermediate (72% marks)
- Applying For: Bachelor's (Undergraduate - 1st Semester)
- Field: Computer Science / IT
- Budget: Needs Fully Funded scholarship (Tuition + Stipend/Hostel), ideally no heavy bank statement or need-based (like Italy DSU, Hungary Stipendium Hungaricum, Turkey, Romania, China, etc.).
- Note: Do NOT include Master's or PhD only scholarships.
"""

def send_telegram(message):
    base = "".join(["ht", "tps://", "api.", "tele", "gram.org/", "bot"])
    api_url = base + TELEGRAM_TOKEN + "/sendMessage"
    for i in range(0, len(message), 4000):
        chunk = message[i:i+4000]
        r = requests.post(api_url, data={"chat_id": CHAT_ID, "text": chunk})
        print("Telegram status:", r.status_code, r.text)

def main():
    articles = []
    headers = {"User-Agent": "Mozilla/5.0"}
    for d in DOMAINS:
        for prefix in ["https://www.", "https://"]:
            try:
                resp = requests.get(prefix + d + "/feed/", headers=headers, timeout=10)
                if resp.status_code == 200:
                    feed = feedparser.parse(resp.text)
                    if feed.entries:
                        for entry in feed.entries[:5]:
                            articles.append(f"Title: {entry.title}\nLink: {entry.link}\nSummary: {entry.get('summary', '')[:200]}")
                        break
            except Exception:
                continue

    if not articles:
        send_telegram("⚠️ Warning: Could not fetch posts from websites today.")
        return

    combined_text = "\n\n---\n\n".join(articles)

    prompt = f"""
    You are an expert scholarship advisor. Filter the following latest scholarship posts for this student:
    {USER_PROFILE}

    Rules:
    1. Pick ONLY scholarships open for Undergraduate/Bachelor's students from Pakistan that are Fully Funded or Need-Based.
    2. Ignore Master's-only, PhD-only, short summer camps/conferences, or non-eligible countries.
    3. For each matching scholarship, output:
       - Scholarship Name & Country
       - Why it matches (1 short line)
       - Link
    4. If NO scholarships match today, reply strictly with: NONE

    Posts:
    {combined_text}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    result = response.text.strip()
    if result and result != "NONE":
        send_telegram(f"🎓 New Matching Scholarships Found!\n\n{result}")
    else:
        send_telegram(f"✅ Daily Check Done ({len(articles)} posts scanned): No new matching Bachelor's scholarships today.")

if __name__ == "__main__":
    main()
