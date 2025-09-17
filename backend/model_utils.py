import torch
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import spacy
from collections import defaultdict

# Load spaCy for NER
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading en_core_web_sm model...")
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Tiny sentence-transformer for demo
CAND_ENCODER = SentenceTransformer('all-MiniLM-L6-v2')
JOB_ENCODER = SentenceTransformer('all-MiniLM-L6-v2')

FAISS_INDEX = None
ID_TO_META = {}
VECTOR_DIM = 384  # all-MiniLM-L6-v2 dimension

def load_models():
    global FAISS_INDEX
    d = CAND_ENCODER.get_sentence_embedding_dimension()
    if FAISS_INDEX is None:
        FAISS_INDEX = faiss.IndexFlatIP(d)
    return {'cand_encoder': CAND_ENCODER, 'job_encoder': JOB_ENCODER, 'faiss': FAISS_INDEX}

def extract_entities(text):
    """Extract skills, education, and experience using spaCy NER"""
    doc = nlp(text)
    
    skills = set()
    education = []
    experience = []
    organizations = set()
    
    for ent in doc.ents:
        if ent.label_ in ['ORG', 'PRODUCT']:
            organizations.add(ent.text)
        elif ent.label_ == 'DATE' and any(char.isdigit() for char in ent.text):
            # Simple heuristic for experience dates
            experience.append(ent.text)
    
    # Simple keyword matching for skills (in a real system, use a skills ontology)
    skill_keywords = ['python', 'java', 'sql', 'machine learning', 'ai', 'product management', 
                     'analytics', 'data analysis', 'communication', 'leadership', 'agile', 'scrum']
    
    for word in text.lower().split():
        if word in skill_keywords:
            skills.add(word)
    
    return {
        'skills': list(skills),
        'education': education,
        'experience': experience,
        'organizations': list(organizations)
    }

def encode_profile(source, as_vector=False):
    # source: either raw text or canonical JSON
    if isinstance(source, str):
        # Parse the raw text
        entities = extract_entities(source)
        text = ' '.join([source] + entities['skills'] + entities['education'])
    else:
        # Already parsed
        text = ' '.join([source.get('name', '')] + source.get('skills', []) + [source.get('education', '')])
    
    vec = CAND_ENCODER.encode([text], normalize_embeddings=True)[0]
    if as_vector:
        return vec.astype('float32')
    
    # Return canonical profile format
    if isinstance(source, str):
        return {
            'text': text,
            'skills': entities['skills'],
            'education': entities['education'],
            'experience': entities['experience'],
            'organizations': entities['organizations'],
            'vector_len': len(vec)
        }
    else:
        return source

def encode_job(job):
    text = job.get('title', '') + ' ' + ' '.join(job.get('required_skills', []))
    vec = JOB_ENCODER.encode([text], normalize_embeddings=True)[0]
    return vec.astype('float32')

def upsert_profile(profile_id, vec, meta):
    global FAISS_INDEX, ID_TO_META
    FAISS_INDEX.add(np.expand_dims(vec, axis=0))
    idx = FAISS_INDEX.ntotal - 1
    ID_TO_META[idx] = {'profile_id': profile_id, 'meta': meta}

def faiss_search(job_vec, topk=50):
    D, I = FAISS_INDEX.search(np.expand_dims(job_vec, axis=0), topk)
    results = []
    for score, idx in zip(D[0], I[0]):
        if idx == -1: 
            continue
        m = ID_TO_META.get(idx, {})
        results.append({
            'profile_id': m.get('profile_id'), 
            'score': float(score),
            'meta': m.get('meta', {})
        })
    return results