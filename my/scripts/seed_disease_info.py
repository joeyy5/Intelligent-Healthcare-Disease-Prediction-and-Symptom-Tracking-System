#!/usr/bin/env python3
"""
Seed data/disease_info.json with descriptions for all diseases known to the model.
Reads models/encoders.pkl to get disease list, merges into existing JSON,
and writes template descriptions for any missing entries.
"""
import os
import json
import pickle
from pathlib import Path

ENCODERS_PATH = Path('models/encoders.pkl')
INFO_PATH = Path('data/disease_info.json')
INFO_PATH.parent.mkdir(parents=True, exist_ok=True)

def keyword_template(name: str) -> dict:
    n = (name or '').lower()
    overview = "A medical condition that may require professional evaluation and care."
    causes = "Varies by individual; may involve multiple contributing factors."
    risks = "Age, personal and family history, lifestyle factors."
    prevention = "Healthy habits, regular checkups, and managing known triggers."

    def set_all(o,c,r,p):
        nonlocal overview, causes, risks, prevention
        overview, causes, risks, prevention = o, c, r, p

    if any(k in n for k in ['tension', 'headache']):
        set_all(
            "A primary headache characterized by a dull, pressing pain on both sides of the head.",
            "Muscle tension, stress, posture, and sleep disturbances.",
            "Stress, prolonged screen time, poor sleep, dehydration.",
            "Stress management, posture breaks, hydration, regular sleep."
        )
    elif any(k in n for k in ['ibs', 'irritable bowel']):
        set_all(
            "A functional gastrointestinal disorder causing abdominal pain with altered bowel habits.",
            "Gut-brain interaction, visceral hypersensitivity, diet triggers.",
            "Female sex, stress, infections, family history.",
            "Low-FODMAP diet trial, stress reduction, gradual fiber as tolerated."
        )
    elif any(k in n for k in ['flu', 'influenza']):
        set_all(
            "A contagious respiratory illness that can cause fever, aches, cough, and fatigue.",
            "Influenza viruses (A/B).",
            "Young/elderly age, pregnancy, chronic illness, unvaccinated status.",
            "Annual vaccination, hand hygiene, and limiting exposure."
        )
    elif any(k in n for k in ['respir', 'bronch', 'pneum', 'asthma']):
        set_all(
            "A respiratory condition affecting the airways and breathing.",
            "Viral/bacterial infections, allergens, inflammation.",
            "Smoking, pollution, viral seasons, underlying lung disease.",
            "Avoid smoke/exposures, vaccinations, controller therapies when indicated."
        )
    elif any(k in n for k in ['gastro', 'colitis', 'enteritis', 'gastr', 'reflux', 'gerd']):
        set_all(
            "A gastrointestinal condition impacting digestion and the digestive tract.",
            "Infection, inflammation, acid exposure, motility patterns.",
            "Diet triggers, NSAIDs, infections, stress.",
            "Dietary modification, smaller meals, trigger avoidance, medical review as needed."
        )
    elif any(k in n for k in ['uti', 'cystitis', 'kidney', 'nephro', 'renal']):
        set_all(
            "An infection or condition involving the urinary tract or kidneys.",
            "Bacterial ascent from urethra, stones, dehydration.",
            "Female sex, sexual activity, urinary retention, prior UTIs.",
            "Hydration, timely voiding, hygiene; seek care for persistent symptoms."
        )
    elif any(k in n for k in ['dermatitis', 'eczema', 'psoriasis', 'derm']):
        set_all(
            "A skin condition that may involve inflammation, itching, or rashes.",
            "Barrier dysfunction, immune dysregulation, triggers (soaps, allergens).",
            "Atopy, dry skin, irritant exposures, family history.",
            "Gentle skincare, fragrance-free emollients, trigger avoidance."
        )
    elif any(k in n for k in ['conjunctivitis', 'otitis', 'pharyngitis', 'laryngitis']):
        set_all(
            "An ENT condition involving the eyes, ears, or throat, often infectious or inflammatory.",
            "Viral/bacterial infection, allergens, irritants.",
            "Seasonal exposure, close contact, smoke, allergens.",
            "Hygiene, avoid eye/ear touching, evaluate persistent or severe cases."
        )
    elif any(k in n for k in ['coronary', 'heart failure', 'cardio', 'hypertension']):
        set_all(
            "A cardiovascular condition affecting heart or blood vessels.",
            "Atherosclerosis, hypertension, structural heart disease.",
            "Age, smoking, diabetes, high cholesterol, family history.",
            "BP and lipid control, exercise, heart-healthy diet, no smoking."
        )
    elif any(k in n for k in ['thyroid', 'diabetes', 'endocrine', 'metabolic']):
        set_all(
            "An endocrine/metabolic condition influencing hormones or glucose regulation.",
            "Autoimmunity, insulin resistance, hormonal dysregulation.",
            "Family history, obesity, inactivity, some medications.",
            "Balanced diet, regular activity, weight management, routine screening."
        )
    elif any(k in n for k in ['anxiety', 'depress', 'panic', 'mental']):
        set_all(
            "A mental health condition affecting mood, thoughts, or behavior.",
            "Biopsychosocial factors including stress and neurochemistry.",
            "Personal/family history, stressors, medical comorbidities.",
            "Sleep hygiene, support systems, therapy; seek professional care if persistent."
        )

    return {
        "overview": overview,
        "causes": causes,
        "risks": risks,
        "prevention": prevention
    }

def main():
    if not ENCODERS_PATH.exists():
        print("encoders.pkl not found. Train the model first.")
        return 1
    with open(ENCODERS_PATH, 'rb') as f:
        enc = pickle.load(f)
    disease_list = enc.get('disease_list') or []

    existing = {}
    if INFO_PATH.exists():
        try:
            with open(INFO_PATH, 'r', encoding='utf-8') as f:
                existing = json.load(f) or {}
        except Exception:
            existing = {}

    updated = dict(existing)
    added = 0
    for d in disease_list:
        if d not in updated:
            updated[d] = keyword_template(d)
            added += 1

    with open(INFO_PATH, 'w', encoding='utf-8') as f:
        json.dump(updated, f, ensure_ascii=False, indent=2)

    print(f"Seeded {added} new disease descriptions. Total: {len(updated)} -> {INFO_PATH}")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())


