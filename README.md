<div align="center">

<img src="assets/chat_icon.png" width="80" />

# EduChat AI
### Assistant Pédagogique Intelligent

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3-F55036?style=flat)
![RAG](https://img.shields.io/badge/RAG-Sentence_Transformers-8A5DC7?style=flat)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

**Importez un PDF → Posez des questions → Générez des Quiz & Flashcards**

</div>

---

## Aperçu

| Chat Intelligent | Quiz Automatique | Flashcards IA |
|:---:|:---:|:---:|
| <img src="assets/chat_icon.png" width="60"/> | <img src="assets/quiz_icon.png" width="60"/> | <img src="assets/flash_icon.png" width="60"/> |
| Posez des questions sur votre cours | QCM avec correction et explications | Cartes de révision interactives |

| ![Home](screenshots/home.png) | ![Chat](screenshots/chat.png) |
| ![Quiz](screenshots/quiz.png) | ![Flashcards](screenshots/flashcards.png) |
---

## Démo
[![Voir la démo](screenshots/home.png)](https://www.loom.com/share/d05c1421f5aa4179aeff213acbdc5ab6)


## Fonctionnalités

- **Chat RAG** — réponses contextuelles basées sur votre document PDF
- **Quiz QCM** — génération automatique de 3 à 10 questions avec explications
- **Flashcards** — cartes question/réponse sur les concepts clés
- **Recherche sémantique** — embeddings via Sentence Transformers (all-MiniLM-L6-v2)
- **Interface sombre** — thème lavande moderne

---

## Architecture

```
educhat-ai/
├── app.py                      # Application Streamlit principale
├── utils/
│   ├── llm_client.py           # Client Groq (LLaMA 3.3)
│   ├── rag_engine.py           # Moteur RAG : chunking + embeddings + cosinus
│   ├── pdf_processor.py        # Extraction texte PDF
│   ├── quiz_generator.py       # Générateur de QCM (JSON)
│   ├── flashcard_generator.py  # Générateur de flashcards (JSON)
│   └── session_manager.py      # Gestion session Streamlit
├── assets/
│   ├── style.css               # Thème CSS personnalisé
│   ├── chat_icon.png
│   ├── quiz_icon.png
│   └── flash_icon.png
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
└── requirements.txt
```

### Pipeline RAG

```
PDF → Extraction texte → Chunking (600 mots, overlap 150)
    → Embeddings (all-MiniLM-L6-v2) → Stockage numpy
         ↓
Question → Embedding → Similarité cosinus → Top-k chunks
        → Contexte + Question → Groq LLaMA 3.3 → Réponse
```

---

## Installation

```bash
# 1. Cloner
git clone https://github.com/VOTRE_USERNAME/educhat-ai.git
cd educhat-ai

# 2. Environnement virtuel
python -m venv venv
source venv/bin/activate      # Windows : venv\Scripts\activate

# 3. Dépendances
pip install -r requirements.txt

# 4. Clé API
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Éditez secrets.toml et ajoutez votre clé Groq :
# GROQ_API_KEY = "gsk_..."

# 5. Lancer
streamlit run app.py
```

> Obtenez une clé Groq gratuite sur [console.groq.com](https://console.groq.com)

---

## Utilisation

1. Ouvrir `http://localhost:8501`
2. Importer un PDF depuis la barre latérale
3. Onglet **Chat** — poser des questions sur le document
4. Onglet **Quiz** — choisir le nombre de questions et générer
5. Onglet **Flashcards** — générer et parcourir les cartes

---

## Dépendances

```
streamlit>=1.35.0
groq>=0.9.0
sentence-transformers>=2.7.0
pypdf>=4.0.0
numpy>=1.26.0
```

---

## Auteure

**Ferdaous Chelbi** — Projet IA Générative