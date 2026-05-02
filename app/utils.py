import os
import requests
import json
from datetime import datetime
from flask import current_app
from flask_mail import Message
from app.extensions import mail


# --------------------------------------------------
# DEMO MODE (Mock AI for testing without API key)
# --------------------------------------------------
def call_llm_demo(prompt_text):
    """Generate intelligent demo responses based on user input."""
    import re
    
    lower_prompt = prompt_text.lower()
    
    # Extract context from prompt
    has_location = "current location:" in lower_prompt and "not shared" not in lower_prompt.split("current location:")[-1][:50]
    has_budget = any(word in lower_prompt for word in ["3000", "budget", "expensive", "cheap", "affordable"])
    has_beach = any(word in lower_prompt for word in ["beach", "coastal", "sea", "ocean"])
    has_history = "recent chat context:" in lower_prompt and "none" not in lower_prompt.split("recent chat context:")[-1][:100]
    
    # Smart demo responses
    if "suggest me some nearby places" in lower_prompt or "nearby places" in lower_prompt:
        if has_location:
            return "Based on your location, here are some great nearby beach spots:\n• Local beach resort - 15 mins away (₹800-1200/day)\n• Hidden cove - 45 mins drive, quieter vibe\n• Popular water sports hub - 30 mins away\nAll fit well with your 3000 budget! Which interests you most?"
        else:
            return "I'd love to suggest nearby beaches for you! Could you share your location so I can find gem spots close to where you are?"
    
    elif "weekend trip" in lower_prompt or "plan a trip" in lower_prompt:
        if has_location and has_beach:
            return "Nice! For a beach weekend trip with 3000 budget, I'd suggest:\n• 2-3 days nearby\n• Stay close to avoid travel costs\n• Budget: ₹1000-1200 stay, ₹500-800 food/activities\nWant help picking specific places around you?"
        elif has_beach:
            return "Beach trip sounds awesome! 🏖️ To give you the best tips, could you share your current location? Then I can find nearby beaches and budget-friendly spots."
        else:
            return "Great idea! To plan your weekend:\n1. Tell me which type of place you like (beach, mountains, city)\n2. Share your budget (sounds like 3000?)\n3. Let me know your location\nThen I'll craft the perfect itinerary!"
    
    elif has_budget and "3000" in lower_prompt:
        if has_beach:
            return "Perfect! ₹3000 is good for a beach getaway! That gives you room for decent stays and activities. Are you looking for nearby beaches, or willing to travel a bit further?"
        else:
            return "₹3000 is a solid budget! Tell me what travel style appeals to you—relaxing beach retreat, adventure hiking, city exploration? Then I can suggest the best spots within your budget."
    
    elif "location" in lower_prompt or "shared" in lower_prompt:
        if has_location:
            return "Great! I've got your location. Now I can suggest actual nearby spots! Tell me: more interested in beaches, food joints, adventure activities, or quiet relaxation spots?"
        else:
            return "Smart move sharing your location! Now I can suggest nearby places that are actually close and convenient. What are you interested in most?"
    
    elif "destination" in lower_prompt or "where to go" in lower_prompt:
        return "Tell me:\n• Budget? (Like the 3000 you mentioned?)\n• How many days?\n• Your vibe? (Relaxed beach, adventure, cultural, food-focused)\n• Where are you coming from?\nI'll narrow down perfect spots!"
    
    elif "how many days" in lower_prompt or "days" in lower_prompt:
        if has_beach:
            return "For a beach trip:\n- 2 days: Nearby beach + water activities\n- 3 days: Two beach spots or beach + adventure\n- 4+ days: Get off the beaten path\nHow long are you planning for?"
        else:
            return "Days matter for itinerary! Are you thinking:\n- Quick weekend (2-3 days)?\n- Full week?\n- Just a day trip?\nLet me know and I'll plan accordingly!"
    
    else:
        # Fallback for other questions
        if has_budget or has_beach or has_location:
            return "Got it! Based on what you've shared (beach vibes, 3000 budget), here are some ideas. Want me to dig deeper into a specific aspect—accommodations, activities, food spots, or travel logistics?"
        else:
            return "Interesting! Help me understand better:\n• What type of place interests you? (Beach, mountains, city, etc.)\n• What's your budget looking like?\n• How many days do you have?\nThen I can give you solid suggestions!"


# --------------------------------------------------
# EMAIL FUNCTION (GMAIL + FLASK-MAIL)
# --------------------------------------------------
def send_email(subject, recipients, body):
    try:
        msg = Message(
            subject=subject,
            recipients=recipients,
            body=body
        )
        mail.send(msg)
        print("✅ EMAIL SENT TO:", recipients)
        return True
    except Exception as e:
        print("❌ EMAIL FAILED:", e)
        return False


# --------------------------------------------------
# AI (GROQ / OPENROUTER)
# --------------------------------------------------
def call_llm_api(prompt_text):
    groq_api_key = os.getenv("GROQ_API_KEY")
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    demo_mode = os.getenv("DEMO_MODE", "false").lower() == "true"

    groq_ready = bool(groq_api_key and not groq_api_key.startswith("demo-mode"))
    openrouter_ready = bool(openrouter_api_key and not openrouter_api_key.startswith("demo-mode"))

    # Use demo mode if explicitly enabled or if no usable provider key exists.
    if demo_mode or (not groq_ready and not openrouter_ready):
        print("🎭 DEMO MODE: Using intelligent mock responses")
        return call_llm_demo(prompt_text)

    provider_errors = []

    if groq_ready:
        try:
            headers = {
                "Authorization": f"Bearer {groq_api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "user", "content": prompt_text}],
                "temperature": 0.7,
                "max_tokens": 800
            }

            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )

            print("AI STATUS (GROQ):", response.status_code)
            print("AI RAW RESPONSE (GROQ):", response.text)

            response.raise_for_status()
            data = response.json()
            if "choices" in data and data["choices"]:
                return data["choices"][0]["message"]["content"].strip()
            raise ValueError("GROQ returned empty choices")
        except Exception as e:
            provider_errors.append(f"GROQ: {e}")

    if openrouter_ready:
        try:
            headers = {
                "Authorization": f"Bearer {openrouter_api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": "mistralai/mistral-7b-instruct",
                "messages": [{"role": "user", "content": prompt_text}],
                "temperature": 0.7,
                "max_tokens": 800
            }

            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )

            print("AI STATUS (OPENROUTER):", response.status_code)
            print("AI RAW RESPONSE (OPENROUTER):", response.text)

            response.raise_for_status()
            data = response.json()
            if "choices" in data and data["choices"]:
                return data["choices"][0]["message"]["content"].strip()
            raise ValueError("OPENROUTER returned empty choices")
        except Exception as e:
            provider_errors.append(f"OPENROUTER: {e}")

    if provider_errors:
        print("❌ AI PROVIDER ERRORS:", " | ".join(provider_errors))

    # Dynamic fallback avoids repetitive fixed replies when live providers fail.
    print("🎭 FALLBACK MODE: Using intelligent demo responses")
    return call_llm_demo(prompt_text)


# --------------------------------------------------
# WEATHER (OPENWEATHER)
# --------------------------------------------------
def get_weather(destination, start_date=None, end_date=None):
    api_key = current_app.config.get("OPENWEATHER_API_KEY")
    if not api_key:
        return None

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={destination}&appid={api_key}&units=metric"
    )

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        return {
            "temp": round(data["main"]["temp"]),
            "feels_like": round(data["main"]["feels_like"]),
            "condition": data["weather"][0]["description"].title(),
            "humidity": data["main"]["humidity"],
            "wind": round(data["wind"]["speed"] * 3.6)  # m/s → km/h
        }

    except Exception as e:
        print("❌ WEATHER ERROR:", e)
        return None
