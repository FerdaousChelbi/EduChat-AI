"""
utils/flashcard_generator.py
Générateur de flashcards pédagogiques question/réponse.
"""

import json
import re
from typing import List, Dict


FC_PROMPT_TEMPLATE = """Tu es un expert en pédagogie universitaire. À partir du texte ci-dessous, génère exactement {n} flashcards de révision en français.

TEXTE SOURCE :
{context}

RÈGLES :
- Chaque flashcard doit couvrir un concept, une définition, un théorème ou une idée clé du texte.
- La question doit être claire et précise.
- La réponse doit être complète, détaillée et pédagogique (au moins 2-3 phrases).
- Variez les types de questions : définitions, exemples, comparaisons, applications.
- Priorisez les concepts les plus importants du document.

RÉPONDS UNIQUEMENT avec un JSON valide, sans markdown, sans texte avant ou après.
Format EXACT attendu :
[
  {{
    "question": "Qu'est-ce que [concept] ?",
    "answer": "Réponse complète et détaillée expliquant le concept avec éventuellement un exemple."
  }}
]
"""


class FlashcardGenerator:
    def __init__(self, llm_client):
        self.llm = llm_client

    def generate(self, context: str, num_cards: int = 10) -> List[Dict]:
        """Génère des flashcards à partir du contexte RAG."""
        prompt = FC_PROMPT_TEMPLATE.format(
            n=num_cards,
            context=context[:8000],
        )
        raw = self.llm.generate_raw(prompt, max_tokens=2000)
        return self._parse_json(raw, num_cards)

    # ──────────────────────────────────────────────────────────────────────────
    def _parse_json(self, raw: str, expected: int) -> List[Dict]:
        raw = re.sub(r"```(?:json)?", "", raw).strip().strip("`").strip()

        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            raw = match.group(0)

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            raw = re.sub(r",\s*([}\]])", r"\1", raw)
            try:
                data = json.loads(raw)
            except Exception:
                raise ValueError("JSON invalide retourné pour les flashcards.")

        valid = [
            {"question": item["question"], "answer": item["answer"]}
            for item in data
            if "question" in item and "answer" in item
        ]

        if not valid:
            raise ValueError("Aucune flashcard valide générée.")

        return valid[:expected]
