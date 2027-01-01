import os
import feedparser
import requests
from google import genai

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

client = genai.Client(api_key=GEMINI_API_KEY)

SITES = [
    "https://opportunitiescorners.com",
    "scholarshipscorner.website",
    "https://scholarshipsads.com",
    "https://scholars4dev.com",
    "https://youthop.com",
    "www.studyabroad.pk",
    "brightscholarship.com",
    "globalscholarships.com",
    "scholarshiproar.com",
    "www.eduvision.edu.pk"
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
    api_url = "https://" + "api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
    requests.post(api_url, data={"chat_id": CHAT_ID, "text": message})

def main():
    articles = []
    for domain in SITES:
        try:
            feed_url = "https://" + domain + "/feed/"
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:5]:
                articles.append(f"Title: {entry.title}\nLink: {entry.link}\nSummary: {entry.get('summary', '')[:200]}")
        except Exception:
            continue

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
        send_telegram("✅ Daily Check Done (10 Sites): No new matching Bachelor's scholarships today.")

if __name__ == "__main__":
    main()
