"""
utils/pdf_processor.py
Extraction du texte depuis un fichier PDF uploadé via Streamlit.
Compatible pypdf, PyPDF2 v2.x/v3.x et pdfplumber comme fallback.
"""

import io
import re


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extrait et nettoie le texte d'un PDF Streamlit UploadedFile.
    Essaie plusieurs bibliothèques pour maximiser la compatibilité.
    """
    pdf_bytes = uploaded_file.read()

    # Tentative 1 : pypdf (successeur officiel de PyPDF2)
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
        pages_text = []
        for page in reader.pages:
            try:
                text = page.extract_text()
                if text:
                    pages_text.append(text)
            except Exception:
                continue
        if pages_text:
            return _clean_text("\n\n".join(pages_text))
    except ImportError:
        pass
    except Exception:
        pass

    # Tentative 2 : PyPDF2 (toutes versions)
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        pages_text = []
        for page in reader.pages:
            try:
                text = page.extract_text()
                if text:
                    pages_text.append(text)
            except Exception:
                continue
        if pages_text:
            return _clean_text("\n\n".join(pages_text))
    except ImportError:
        pass
    except Exception:
        pass

    # Tentative 3 : pdfplumber
    try:
        import pdfplumber
        pages_text = []
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                try:
                    text = page.extract_text()
                    if text:
                        pages_text.append(text)
                except Exception:
                    continue
        if pages_text:
            return _clean_text("\n\n".join(pages_text))
    except ImportError:
        pass
    except Exception:
        pass

    raise RuntimeError(
        "Impossible de lire le PDF. Installez l'une de ces bibliothèques :\n"
        "  pip install pypdf\n"
        "  pip install PyPDF2\n"
        "  pip install pdfplumber"
    )


def _clean_text(text: str) -> str:
    """Nettoie le texte extrait du PDF."""
    text = re.sub(r"[^\x20-\x7E\x80-\xFF\n\t]", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
