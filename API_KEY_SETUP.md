# 🔑 How to Get Real AI Responses

## Step 1: Get a Groq API Key (Recommended)
1. Go to https://console.groq.com/keys
2. Create an API key
3. Copy the full key (starts with gsk_)

## Step 2: Add Your API Key to .env
Set:
```env
GROQ_API_KEY=gsk-your-actual-key-here
DEMO_MODE=false
```

## Optional: OpenRouter Fallback
If you also want OpenRouter as fallback:
```env
OPENROUTER_API_KEY=sk-or-your-openrouter-key
```

## Step 3: Restart the Flask Server
The app will automatically use Groq first. If Groq key is unavailable, it falls back to OpenRouter. If neither key is usable or DEMO_MODE=true, demo responses are used.

## Current Provider Priority
1. Groq (GROQ_API_KEY)
2. OpenRouter (OPENROUTER_API_KEY)
3. Demo mode
