# app/utils/resume_parser.py
import re
from PyPDF2 import PdfReader

# Primary skill keywords to look for (extend as needed)
SKILL_KEYWORDS = [
    "python","sql","java","c++","c#","javascript","node.js","react","angular",
    "flask","django","tensorflow","pytorch","pandas","numpy","scikit-learn",
    "spark","aws","gcp","azure","docker","kubernetes","nlp","machine learning",
    "deep learning","tableau","powerbi","excel","r"
]

EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
PHONE_RE = re.compile(r"(\+?\d[\d\-\s\(\)]{7,}\d)")
YEARS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:\+)?\s*(?:years|yrs|year)", re.I)

def extract_text_from_pdf(path):
    """
    Extract text from PDF using PyPDF2. Returns string (may be empty).
    """
    try:
        reader = PdfReader(path)
        texts = []
        for page in reader.pages:
            try:
                t = page.extract_text()
            except Exception:
                t = ""
            if t:
                texts.append(t)
        return "\n".join(texts)
    except Exception:
        return ""

def extract_years_of_experience(text):
    """
    Return maximum years found in resume text as float. If none found, return 0.0
    """
    if not text:
        return 0.0
    matches = YEARS_RE.findall(text)
    nums = []
    for m in matches:
        try:
            nums.append(float(m))
        except Exception:
            continue
    if nums:
        # return the largest found (safe heuristic)
        return round(max(nums), 1)
    # heuristic: look for phrases like "X+ years" etc captured above; otherwise 0.0
    return 0.0

def extract_keywords(text):
    """
    Find skill keywords present in text; return comma-separated lowercase string.
    """
    if not text:
        return ""
    txt = text.lower()
    found = []
    for kw in SKILL_KEYWORDS:
        # word boundary or simple substring match for multi-word keywords
        if re.search(r'\b' + re.escape(kw.lower()) + r'\b', txt):
            found.append(kw.lower())
    # ensure unique and keep original order of SKILL_KEYWORDS
    uniq = []
    for w in found:
        if w not in uniq:
            uniq.append(w)
    return ", ".join(uniq)

def parse_resume(path):
    """
    Parse resume file at `path`.
    Returns: (full_text, metadata_dict)
    metadata_dict: {
        'email': str,
        'phone': str,
        'experience': float,   # years (e.g. 3.0)
        'keywords': str,       # comma-separated string e.g. "python, sql"
        'name': str            # heuristic name (first lines) - may be empty
    }
    """
    text = extract_text_from_pdf(path) or ""
    meta = {}

    # email
    m = EMAIL_RE.search(text)
    meta['email'] = m.group(0) if m else ""

    # phone
    p = PHONE_RE.search(text)
    meta['phone'] = p.group(0) if p else ""

    # experience (years) as float
    meta['experience'] = extract_years_of_experience(text)

    # keywords (comma separated)
    meta['keywords'] = extract_keywords(text)

    # name heuristic: first non-empty line with alphabetic characters and capital letters
    name = ""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for ln in lines[:6]:
        # if line contains letters and some capitalization, treat as candidate name
        if re.search(r'[A-Za-z]', ln) and len(ln.split()) <= 5:
            # avoid lines that look like emails or addresses
            if "@" in ln or any(ch.isdigit() for ch in ln):
                continue
            name = ln
            break
    meta['name'] = name or ""

    return text, meta
