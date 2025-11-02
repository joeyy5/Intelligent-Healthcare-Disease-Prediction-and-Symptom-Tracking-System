#!/usr/bin/env python3
"""
Generate a synthetic Kaggle-style dataset with 200 diseases and rich symptoms.

Output: models/dataset.csv

Format: Multi-column symptom dataset with columns:
  Disease, Symptom_1, Symptom_2, ..., Symptom_N

This dataset is for demo/training purposes only and does not represent
medical advice.
"""

import os
import csv
import random
from pathlib import Path

random.seed(42)

# Create output directory
MODELS_DIR = Path('models')
MODELS_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_CSV = MODELS_DIR / 'dataset.csv'

# Build a symptom vocabulary (human-readable tokens)
BASE_SYMPTOMS = [
    'fever','high fever','mild fever','chills','sweating','headache','severe headache',
    'nausea','vomiting','diarrhea','abdominal pain','bloating','gas','constipation',
    'cough','dry cough','productive cough','sore throat','runny nose','sneezing',
    'nasal congestion','post nasal drip','sinus pressure','facial pain','ear pain',
    'shortness of breath','wheezing','chest pain','chest tightness','palpitations',
    'dizziness','lightheadedness','fatigue','weakness','malaise','body aches',
    'joint pain','joint swelling','muscle pain','back pain','neck stiffness',
    'rash','itchy skin','hives','red patches','dry skin','scaling',
    'blurred vision','sensitivity to light','double vision',
    'anxiety','restlessness','irritability','low mood','loss of interest','sleep problems',
    'excessive thirst','frequent urination','increased appetite','weight loss','weight gain',
    'cold intolerance','heat intolerance','hair loss','night sweats','swollen lymph nodes',
    'burning urination','pelvic pain','cloudy urine','blood in urine',
    'heartburn','acid reflux','difficulty swallowing','bitter taste','nausea after meals',
    'tingling','numbness','tremor','balance issues','memory issues','confusion',
    'appetite changes','vomiting blood','black stools','yellowing skin','yellowing eyes',
    'mouth ulcers','gum bleeding','tooth pain','bad breath','dry mouth','hoarseness',
    'eye redness','eye pain','tearing','ear ringing','hearing loss',
    'skin bruising','easy bleeding','leg swelling','varicose veins','calf pain',
    'itchy eyes','sore eyes','puffy eyes','sensitivity to sound',
]

# Normalize to model-friendly tokens (spaces -> underscores)
def norm(s: str) -> str:
    return s.strip().lower().replace(' ', '_').replace('-', '_')

SYMPTOMS = sorted({norm(s) for s in BASE_SYMPTOMS})

# Create 200 synthetic disease names (some human-ish, mostly placeholders)
def make_disease_names(n=200):
    prefixes = ['Acute','Chronic','Idiopathic','Viral','Bacterial','Autoimmune','Allergic','Metabolic','Neurologic','Inflammatory','Obstructive','Ischemic','Functional']
    bases = ['Respiratory','Gastrointestinal','Neuropathy','Dermatitis','Arthropathy','Hepatitis','Nephropathy','Cardiomyopathy','Rhinitis','Sinusitis','Bronchitis','Pneumonitis','Encephalopathy','Myopathy','Colitis','Gastritis','Enteritis','Cystitis','Urticaria','Conjunctivitis','Otitis','Pharyngitis','Laryngitis']
    suffixes = ['Type A','Type B','Syndrome','Disorder','Condition','Complex']
    names = set()
    # Seed with some predefined realistic ones to anchor
    seed = [
        'Influenza','Common Cold','Migraine','Hypertension','Diabetes Mellitus','Asthma','Anxiety Disorder',
        'Major Depression','Gastroenteritis','Sinusitis','Bronchitis','Pneumonia','Urinary Tract Infection',
        'Rheumatoid Arthritis','Allergic Rhinitis','Irritable Bowel Syndrome','Gastroesophageal Reflux Disease',
        'Hypothyroidism','Hyperthyroidism','Chronic Kidney Disease','Heart Failure','Coronary Artery Disease',
        'Dermatitis','Eczema','Psoriasis','Conjunctivitis','Otitis Media','Pharyngitis','Laryngitis'
    ]
    for s in seed:
        names.add(s)
    while len(names) < n:
        name = f"{random.choice(prefixes)} {random.choice(bases)} {random.choice(suffixes)}"
        names.add(name)
    return sorted(list(names))[:n]

DISEASES = make_disease_names(200)

# Associate each disease with a characteristic symptom distribution
def choose_symptoms_for_disease(disease: str, k: int):
    """Pick k symptoms with slight bias depending on disease keywords."""
    pool = SYMPTOMS.copy()
    weights = [1.0] * len(pool)

    key_bias = {
        'Respiratory': ['cough','shortness_of_breath','wheezing','chest_pain','nasal_congestion','sore_throat','runny_nose','sneezing'],
        'Gastro': ['abdominal_pain','bloating','diarrhea','constipation','nausea','vomiting','heartburn','acid_reflux'],
        'Neuro': ['severe_headache','headache','dizziness','tingling','numbness','sensitivity_to_light','confusion'],
        'Cardio': ['chest_pain','palpitations','shortness_of_breath','leg_swelling','fatigue'],
        'Allergic': ['itchy_eyes','sneezing','runny_nose','hives','rash'],
        'Renal': ['cloudy_urine','blood_in_urine','burning_urination','pelvic_pain'],
        'Endo': ['excessive_thirst','frequent_urination','weight_loss','weight_gain','cold_intolerance','heat_intolerance','fatigue'],
        'Derm': ['itchy_skin','red_patches','dry_skin','scaling','hives','rash'],
    }

    dk = disease.lower()
    prefer = []
    if 'respir' in dk or 'bronch' in dk or 'pneum' in dk or 'asthma' in dk:
        prefer += key_bias['Respiratory']
    if 'gastro' in dk or 'colitis' in dk or 'enteritis' in dk or 'gastr' in dk:
        prefer += key_bias['Gastro']
    if 'neuro' in dk or 'migraine' in dk or 'encephal' in dk:
        prefer += key_bias['Neuro']
    if 'cardio' in dk or 'coronary' in dk or 'heart' in dk:
        prefer += key_bias['Cardio']
    if 'allerg' in dk or 'urticaria' in dk or 'rhinitis' in dk:
        prefer += key_bias['Allergic']
    if 'neph' in dk or 'cystitis' in dk or 'kidney' in dk:
        prefer += key_bias['Renal']
    if 'thyroid' in dk or 'diabetes' in dk or 'metabolic' in dk:
        prefer += key_bias['Endo']
    if 'derm' in dk or 'eczema' in dk or 'psoriasis' in dk:
        prefer += key_bias['Derm']

    prefer = [p for p in map(norm, prefer) if p in pool]
    for i, s in enumerate(pool):
        if s in prefer:
            weights[i] = 3.0

    # Sample without replacement using weights
    chosen = []
    local_pool = pool[:]
    local_weights = weights[:]
    for _ in range(k):
        total = sum(local_weights)
        if total <= 0 or not local_pool:
            break
        r = random.uniform(0, total)
        upto = 0.0
        for i, w in enumerate(local_weights):
            upto += w
            if upto >= r:
                chosen.append(local_pool[i])
                # remove chosen
                del local_pool[i]
                del local_weights[i]
                break
    return chosen

def main():
    # We will create multiple rows per disease for variety
    rows_per_disease = 10  # adjust if file size is too big
    min_syms, max_syms = 3, 7

    fieldnames = ['Disease'] + [f'Symptom_{i}' for i in range(1, 8)]

    count = 0
    with OUTPUT_CSV.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for disease in DISEASES:
            for _ in range(rows_per_disease):
                k = random.randint(min_syms, max_syms)
                syms = choose_symptoms_for_disease(disease, k)
                row = {'Disease': disease}
                for i in range(1, 8):
                    row[f'Symptom_{i}'] = syms[i-1].replace('_',' ') if i <= len(syms) else ''
                writer.writerow(row)
                count += 1

    print(f"Wrote {count} rows for {len(DISEASES)} diseases -> {OUTPUT_CSV}")

if __name__ == '__main__':
    main()


