"""
utils/quiz_generator.py
Générateur de QCM intelligent à partir d'un contexte RAG.
"""

import json
import re
from typing import List, Dict


QUIZ_PROMPT_TEMPLATE = """Tu es un professeur universitaire expert. À partir du texte ci-dessous, génère exactement {n} questions de QCM (Questionnaire à Choix Multiples) en français.

TEXTE SOURCE :
{context}

RÈGLES :
- Chaque question doit porter sur un concept important du texte.
- Chaque question a exactement 4 options (A, B, C, D).
- Une seule réponse correcte par question.
- Les distracteurs (mauvaises réponses) doivent être plausibles et éducatifs.
- Fournis une explication détaillée pour chaque bonne réponse.
- Les questions doivent varier en difficulté.

RÉPONDS UNIQUEMENT avec un JSON valide, sans markdown, sans commentaires, sans texte avant ou après.
Format EXACT attendu :
[
  {{
    "question": "Texte de la question ?",
    "options": ["A. Option 1", "B. Option 2", "C. Option 3", "D. Option 4"],
    "correct_answer": "A. Option 1",
    "explanation": "Explication détaillée de pourquoi cette réponse est correcte."
  }}
]
"""


class QuizGenerator:
    def __init__(self, llm_client):
        self.llm = llm_client

    def generate(self, context: str, num_questions: int = 5) -> List[Dict]:
        """Génère un quiz QCM à partir du contexte RAG."""
        prompt = QUIZ_PROMPT_TEMPLATE.format(
            n=num_questions,
            context=context[:8000],  # limite de sécurité
        )

        raw = self.llm.generate_raw(prompt, max_tokens=2000)
        return self._parse_json(raw, num_questions)

    # ──────────────────────────────────────────────────────────────────────────
    def _parse_json(self, raw: str, expected: int) -> List[Dict]:
        """Parse robuste du JSON retourné par le LLM."""
        # Nettoyer les éventuels blocs markdown
        raw = re.sub(r"```(?:json)?", "", raw).strip()
        raw = raw.strip("`").strip()

        # Extraire le tableau JSON
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            raw = match.group(0)

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # Tentative de réparation basique
            raw = self._attempt_repair(raw)
            try:
                data = json.loads(raw)
            except Exception:
                raise ValueError("Le modèle n'a pas retourné un JSON valide pour le quiz.")

        # Validation et nettoyage
        valid = []
        for item in data:
            if all(k in item for k in ("question", "options", "correct_answer")):
                if "explanation" not in item:
                    item["explanation"] = "Voir le cours pour plus de détails."
                valid.append(item)

        if not valid:
            raise ValueError("Aucune question valide générée.")

        return valid[:expected]

    @staticmethod
    def _attempt_repair(raw: str) -> str:
        """Tente de réparer un JSON partiellement cassé."""
        # Supprimer les virgules traînantes
        raw = re.sub(r",\s*([}\]])", r"\1", raw)
        # Fermer les tableaux non fermés
        open_b  = raw.count("[")
        close_b = raw.count("]")
        raw += "]" * (open_b - close_b)
        return raw
