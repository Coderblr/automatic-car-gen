import os
import requests
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_API_BASE = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com")

AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
AZURE_OPENAI_VERSION = os.getenv("AZURE_OPENAI_VERSION", "2023-05-15")

def generate_ai_text(prompt, max_tokens=100):
    """
    Generates realistic banking text using either Azure OpenAI or DeepSeek.
    """
    # Try Azure OpenAI first if configured
    if AZURE_OPENAI_KEY and AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_DEPLOYMENT:
        try:
            url = f"{AZURE_OPENAI_ENDPOINT.rstrip('/')}/openai/deployments/{AZURE_OPENAI_DEPLOYMENT}/chat/completions?api-version={AZURE_OPENAI_VERSION}"
            headers = {
                "Content-Type": "application/json",
                "api-key": AZURE_OPENAI_KEY
            }
            payload = {
                "messages": [
                    {"role": "system", "content": "You are a professional banking system data generator. Provide realistic, concise data."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content'].strip()
        except Exception as e:
            print(f"Azure OpenAI Error: {e}")

    # Fallback to DeepSeek
    if DEEPSEEK_API_KEY and DEEPSEEK_API_KEY != "your_deepseek_api_key_here":
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
            }
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "You are a professional banking system data generator. Provide realistic, concise data."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            response = requests.post(f"{DEEPSEEK_API_BASE}/chat/completions", json=payload, headers=headers, timeout=10)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content'].strip()
        except Exception as e:
            print(f"DeepSeek API Error: {e}")
            
    return "AI_GENERATION_DISABLED_OR_FAILED"

def get_banking_remark_prompt():
    return "Generate a realistic banking account remark (e.g., 'Account opened with initial deposit', 'Address updated per customer request')."

def get_decision_text_prompt():
    return "Generate a realistic credit decision or sanction comment for a loan application (e.g., 'Loan approved based on strong credit history', 'Sanctioned with 10% interest rate')."

def get_banking_narrative_prompt():
    return "Generate a short banking transaction narrative (e.g., 'ATM Withdrawal - New York', 'Salary Credit - May 2024')."
