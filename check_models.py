import os
from dotenv import load_dotenv
load_dotenv()

# Set API key
import google.generativeai as genai
api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

print("Checking available models for your API key...\n")

try:
    models = genai.list_models()
    
    print("=== AVAILABLE MODELS ===\n")
    available_chat_models = []
    
    for model in models:
        if 'generateContent' in model.supported_generation_methods:
            # Extract just the model name (remove 'models/' prefix)
            model_name = model.name.replace('models/', '')
            available_chat_models.append(model_name)
            print(f"✓ {model_name}")
    
    if available_chat_models:
        print(f"\n=== RECOMMENDED MODEL ===")
        # Prefer 1.5-flash if available, otherwise use first available
        if 'gemini-1.5-flash' in available_chat_models:
            print("Use: gemini-1.5-flash")
        elif 'gemini-1.5-pro' in available_chat_models:
            print("Use: gemini-1.5-pro")
        else:
            print(f"Use: {available_chat_models[0]}")
    else:
        print("\n❌ No models available for generateContent!")
        print("Your API key may not have access or quota is exhausted.")
        
except Exception as e:
    print(f"Error: {e}")
    print("\nTroubleshooting:")
    print("1. Check if GOOGLE_API_KEY is set correctly in .env")
    print("2. Verify the API key is valid at https://aistudio.google.com/app/apikey")
    print("3. Check if you have quota remaining")
