from flask import Flask, request, jsonify
from flask_cors import CORS
import os, json, numpy as np
from alocattor import greedy_allocate
from model_utils import load_models, encode_profile, encode_job, faiss_search, upsert_profile

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Load models and FAISS index
MODELS = load_models()

# Simple in-memory metadata store (demo)
PROFILES = {}  # profile_id -> metadata
JOBS = {}

@app.route('/api/v1/upload_resume', methods=['POST'])
def upload_resume():
    try:
        # Accepts text or file
        if request.files.get('file'):
            text = request.files['file'].read().decode('utf-8')
        else:
            text = request.form.get('text', '')
        
        # Optional fields
        profile_id = request.form.get('profile_id') or f'u_{len(PROFILES)+1}'
        
        # Parse minimal fields via encode_profile which also returns canonical JSON
        canonical = encode_profile(text)
        canonical['profile_id'] = profile_id
        PROFILES[profile_id] = canonical
        
        return jsonify(canonical)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/index_profile', methods=['POST'])
def index_profile():
    try:
        profile_id = request.json['profile_id']
        profile = PROFILES.get(profile_id)
        if not profile:
            return jsonify({'error': 'unknown profile'}), 404
        
        vec = encode_profile(profile, as_vector=True)
        upsert_profile(profile_id, vec, profile)
        return jsonify({'ok': True, 'profile_id': profile_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/create_job', methods=['POST'])
def create_job():
    try:
        job = request.json
        job_id = job.get('job_id') or f'j_{len(JOBS)+1}'
        JOBS[job_id] = job
        JOBS[job_id]['job_id'] = job_id
        return jsonify(JOBS[job_id])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/retrieve_matches', methods=['GET'])
def retrieve_matches():
    try:
        job_id = request.args.get('job_id')
        topk = int(request.args.get('topk', 50))
        job = JOBS.get(job_id)
        if not job: 
            return jsonify({'error': 'unknown job'}), 404
        
        job_vec = encode_job(job)
        hits = faiss_search(job_vec, topk)
        # hits = list of (profile_id, distance)
        return jsonify({'hits': hits})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/allocate', methods=['POST'])
def allocate():
    try:
        payload = request.json
        # payload: {pairs: [{profile_id, job_id, score, explain}], quotas: {district: n, category: n}, cap_per_job}
        assignments, explain = greedy_allocate(
            payload['pairs'], 
            payload.get('quotas', {}), 
            payload.get('cap_per_job', {})
        )
        return jsonify({'assignments': assignments, 'explain': explain})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'profiles_count': len(PROFILES), 'jobs_count': len(JOBS)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)