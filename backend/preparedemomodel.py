import random
import numpy as np
from model_utils import CAND_ENCODER, JOB_ENCODER, FAISS_INDEX, upsert_profile, encode_profile

def create_synthetic_data():
    """Create synthetic profiles and jobs for demo"""
    print("Creating synthetic data...")
    
    # Sample data
    first_names = ["Alex", "Taylor", "Jordan", "Morgan", "Casey", "Jamie", "Riley", "Quinn"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
    skills_pool = ["python", "java", "sql", "machine learning", "data analysis", "product management", 
                  "communication", "leadership", "agile", "scrum", "presentation", "strategic planning"]
    districts = ["D1", "D2", "D3", "D4"]
    categories = ["GEN", "OBC", "SC", "ST"]
    educations = ["BTech Computer Science", "MBA", "BS Data Science", "MS Business Analytics", 
                 "BCom", "BA Economics", "BTech Electrical Engineering"]
    
    # Create synthetic profiles
    SAMPLE_PROFILES = []
    for i in range(200):
        first = random.choice(first_names)
        last = random.choice(last_names)
        skills = random.sample(skills_pool, k=3)
        district = random.choice(districts)
        category = random.choice(categories)
        education = random.choice(educations)
        
        profile = {
            'profile_id': f'u{i}',
            'name': f'{first} {last}',
            'skills': skills,
            'district': district,
            'category': category,
            'education': education
        }
        SAMPLE_PROFILES.append(profile)
    
    # Index profiles
    for p in SAMPLE_PROFILES:
        vec = encode_profile(p, as_vector=True)
        upsert_profile(p['profile_id'], vec, {
            'district': p['district'],
            'category': p['category'],
            'skills': p['skills'],
            'education': p['education']
        })
    
    print(f"Created {len(SAMPLE_PROFILES)} synthetic profiles")
    print(f"FAISS index now has {FAISS_INDEX.ntotal} vectors")
    
    # Create sample jobs
    SAMPLE_JOBS = [
        {
            'job_id': 'j_pm_intern',
            'title': 'Product Management Intern',
            'required_skills': ['product management', 'communication', 'analytics']
        },
        {
            'job_id': 'j_data_intern',
            'title': 'Data Science Intern',
            'required_skills': ['python', 'machine learning', 'data analysis']
        },
        {
            'job_id': 'j_tech_intern',
            'title': 'Software Engineering Intern',
            'required_skills': ['python', 'java', 'sql']
        }
    ]
    
    return SAMPLE_PROFILES, SAMPLE_JOBS

if __name__ == '__main__':
    profiles, jobs = create_synthetic_data()
    print("Demo data preparation complete!")
    print("Sample jobs created:")
    for job in jobs:
        print(f"  - {job['title']} ({job['job_id']})")