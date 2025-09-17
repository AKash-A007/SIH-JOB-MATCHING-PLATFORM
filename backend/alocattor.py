from collections import defaultdict

def greedy_allocate(pairs, quotas, cap_per_job):
    """
    pairs: list of {profile_id, job_id, score, meta: {district, category, evidence}}
    quotas: {districts: {D1: int, D2: int}, categories: {GEN: int, OBC: int}}
    cap_per_job: {job_id: cap}

    Returns: assignments list of {profile_id, job_id, score, reason}
    """
    # sort pairs by descending score
    pairs_sorted = sorted(pairs, key=lambda x: x['score'], reverse=True)
    assigned_profiles = set()
    job_remaining = defaultdict(lambda: 9999)
    job_remaining.update(cap_per_job or {})
    
    # track quotas fulfilled
    district_fulfilled = defaultdict(int)
    category_fulfilled = defaultdict(int)
    
    # Initialize quotas
    district_quotas = quotas.get('districts', {})
    category_quotas = quotas.get('categories', {})
    
    assignments = []
    explain = []

    # First pass: assign based on quotas
    for p in pairs_sorted:
        pid = p['profile_id']
        jid = p['job_id']
        meta = p.get('meta', {})
        district = meta.get('district')
        category = meta.get('category')
        
        if pid in assigned_profiles:
            continue
        if job_remaining.get(jid, 0) <= 0:
            continue
            
        # Check if this candidate helps fulfill quotas
        district_needed = (district and 
                          district_quotas.get(district, 0) > district_fulfilled.get(district, 0))
        category_needed = (category and 
                          category_quotas.get(category, 0) > category_fulfilled.get(category, 0))
        
        # Assign if either quota slot needed OR not blocking quotas
        assign = False
        reason = ''
        
        if district_needed or category_needed:
            assign = True
            reason_parts = []
            if district_needed:
                reason_parts.append(f'district {district}')
                district_fulfilled[district] += 1
            if category_needed:
                reason_parts.append(f'category {category}')
                category_fulfilled[category] += 1
            reason = f'Fills quota for {", ".join(reason_parts)}'
        else:
            # If no quotas needed, assign normally
            assign = True
            reason = 'High score match'

        if assign:
            assignments.append({
                'profile_id': pid,
                'job_id': jid,
                'score': p['score'],
                'reason': reason,
                'evidence': meta.get('evidence', [])
            })
            assigned_profiles.add(pid)
            job_remaining[jid] -= 1

    # Post-process: produce simple fairness summary
    fairness_summary = {
        'district_fulfilled': dict(district_fulfilled),
        'category_fulfilled': dict(category_fulfilled),
        'total_assigned': len(assignments)
    }
    return assignments, fairness_summary