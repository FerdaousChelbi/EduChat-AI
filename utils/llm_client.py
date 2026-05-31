"""
utils/llm_client.py
Client Groq API pour le chatbot pédagogique.
"""

import os
import streamlit as st
from groq import Groq
from typing import List, Dict

MODEL_NAME        = "llama-3.3-70b-versatile"
MAX_TOKENS        = 2048
MAX_CONTEXT_CHARS = 12_000

SYSTEM_PROMPT = """Tu es EduChat AI, un assistant pédagogique universitaire.

RÈGLES :
1. Réponds TOUJOURS en français.
2. Longueur : 3 à 6 paragraphes maximum — ni trop court, ni trop long.
3. PAS d'introduction générale ("Dans ce contexte...", "Pour comprendre...").
4. PAS de conclusion ou résumé final ("En résumé...", "En conclusion...").
5. Va directement au contenu : définition, explication, exemple concret si utile.
6. Utilise des titres en gras (**Titre**) uniquement si la réponse couvre plusieurs points distincts.
7. Utilise le contexte extrait du PDF comme source principale.
8. Si le contexte ne suffit pas, complète avec tes connaissances en le précisant brièvement.
9. Ton académique mais direct et accessible.
"""


class LLMClient:
    """Wrapper du client Groq."""

    def __init__(self):
        api_key = st.secrets.get("GROQ_API_KEY", None)
        if not api_key:
            api_key = os.getenv("GROQ_API_KEY", "")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY manquante. Ajoutez-la dans .streamlit/secrets.toml")
        self.client = Groq(api_key=api_key)

    def chat(self, question: str, context: str, history: List[Dict] = None) -> str:
        if history is None:
            history = []

        if len(context) > MAX_CONTEXT_CHARS:
            context = context[:MAX_CONTEXT_CHARS] + "\n\n[…contexte tronqué…]"

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        recent_history = history[-12:] if len(history) > 12 else history
        for msg in recent_history:
            messages.append({"role": msg["role"], "content": msg["content"]})

        user_content = f"""Contexte extrait du document PDF :
{context}

---

Question : {question}"""

        messages.append({"role": "user", "content": user_content})

        try:
            response = self.client.chat.completions.create(
                model=MODEL_NAME,
                max_tokens=MAX_TOKENS,
                messages=messages,
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"Erreur API Groq : {e}")

    def generate_raw(self, prompt: str, max_tokens: int = 2000) -> str:
        try:
            response = self.client.chat.completions.create(
                model=MODEL_NAME,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"Erreur génération : {e}")
