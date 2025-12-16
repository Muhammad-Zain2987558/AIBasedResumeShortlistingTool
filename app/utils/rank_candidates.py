# app/utils/rank_candidates.py
import os
import math
import re
from collections import Counter
from .resume_parser import parse_resume

WORD_RE = re.compile(r"\b[a-zA-Z0-9+#.+-]{2,}\b")

def tokenize(text):
    if not text:
        return []
    return WORD_RE.findall(text.lower())

def build_tfidf(docs):
    """
    docs: list of strings
    returns list of normalized dicts (word -> tf-idf value)
    """
    tokenized = [tokenize(d) for d in docs]
    df = Counter()
    for toks in tokenized:
        df.update(set(toks))
    N = len(docs)
    idf = {w: math.log((N + 1) / (1 + df[w])) + 1.0 for w in df}
    vecs = []
    for toks in tokenized:
        tf = Counter(toks)
        total = sum(tf.values()) if tf else 1
        vec = {}
        for w, f in tf.items():
            vec[w] = (f / total) * idf.get(w, 0.0)
        # normalize
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        for k in vec:
            vec[k] /= norm
        vecs.append(vec)
    return vecs

def cosine_sim_dict(a, b):
    """
    Cosine similarity for sparse dict vectors (normalized).
    """
    if not a or not b:
        return 0.0
    # iterate smaller dict
    if len(a) > len(b):
        a, b = b, a
    s = 0.0
    for k, v in a.items():
        s += v * b.get(k, 0.0)
    # because vectors are normalized, s is cosine value
    return max(0.0, float(s))

def rank_resumes(file_paths, job_description):
    """
    file_paths: list of file paths to resumes
    job_description: string
    returns list of dicts:
      {
        'filename', 'name', 'email', 'phone',
        'skills' (string), 'experience' (float), 'keywords' (string), 'score' (float)
      }
    """
    parsed = []
    docs = []
    for p in file_paths:
        text, meta = parse_resume(p)
        parsed.append((p, text, meta))
        docs.append(text or "")

    # Build tfidf for job_desc + resumes
    all_docs = [job_description or ""] + docs
    tfidf = build_tfidf(all_docs)
    job_vec = tfidf[0]
    results = []
    for i, (path, text, meta) in enumerate(parsed, start=1):
        resume_vec = tfidf[i]
        sim = cosine_sim_dict(job_vec, resume_vec)  # 0..1
        score = round(float(sim * 100.0), 2)
        results.append({
            "filename": os.path.basename(path),
            "name": meta.get("name", ""),
            "email": meta.get("email", ""),
            "phone": meta.get("phone", ""),
            "skills": meta.get("keywords", "") or "",   # we store keywords in skills for backward compatibility
            "experience": float(meta.get("experience", 0.0)) if meta.get("experience") is not None else 0.0,
            "keywords": meta.get("keywords", ""),
            "score": score,
            "text": text
        })
    # sort desc by score
    results.sort(key=lambda x: x["score"], reverse=True)
    return results
