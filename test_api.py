import google.generativeai as genai

API_KEY = "AIzaSy-TA-NOUVELLE-CLE"  # colle ta clé ici

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")
response = model.generate_content("Dis bonjour en francais")
print(response.text)