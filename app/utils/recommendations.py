DISEASE_RECOMMENDATIONS = {
    'Diabetes': {
        'precautions': ['Monitor blood glucose regularly', 'Avoid high sugar foods', 'Keep hydration levels stable'],
        'diet': ['High-fiber foods', 'Lean proteins', 'Complex carbohydrates'],
        'exercise': ['30 minutes brisk walking', 'Light strength training 3x/week'],
        'consult': 'Consult an endocrinologist if persistent high glucose symptoms appear.'
    },
    'Heart Disease': {
        'precautions': ['Track blood pressure', 'Avoid smoking and high sodium intake', 'Manage stress daily'],
        'diet': ['DASH-style diet', 'Omega-3 rich foods', 'Limit saturated fats'],
        'exercise': ['150 min/week moderate cardio', 'Guided cardiac-safe workouts'],
        'consult': 'Consult a cardiologist for chest pain, breathlessness, or fatigue.'
    },
    'Liver Disease': {
        'precautions': ['Avoid alcohol', 'Limit self-medication', 'Get periodic liver function tests'],
        'diet': ['Low-fat meals', 'Fresh fruits and vegetables', 'Adequate hydration'],
        'exercise': ['Low-impact exercises', 'Daily stretching and walking'],
        'consult': 'Consult a hepatologist if jaundice or persistent abdominal discomfort appears.'
    },
    'Kidney Disease': {
        'precautions': ['Control blood pressure and sugar', 'Reduce excessive salt', 'Stay hydrated'],
        'diet': ['Renal-friendly low sodium diet', 'Controlled protein intake', 'Avoid processed foods'],
        'exercise': ['Regular low-intensity cardio', 'Weight management activities'],
        'consult': 'Consult a nephrologist for swelling, reduced urine, or persistent fatigue.'
    },
    'Parkinsons Disease': {
        'precautions': ['Track tremor progression', 'Home fall prevention', 'Neurological follow-up'],
        'diet': ['Balanced anti-inflammatory meals', 'Adequate hydration', 'Fiber-rich foods'],
        'exercise': ['Balance and coordination therapy', 'Physiotherapy routines'],
        'consult': 'Consult a neurologist with movement disorder expertise for early symptoms.'
    },
    'Breast Cancer': {
        'precautions': ['Self-exam monthly', 'Routine screening by age/risk', 'Track unusual lumps/discharge'],
        'diet': ['Antioxidant-rich foods', 'Lean proteins', 'Limit ultra-processed foods'],
        'exercise': ['150 min/week mixed cardio', 'Strength training twice weekly'],
        'consult': 'Consult an oncologist or breast specialist immediately for suspicious changes.'
    },
    'Pneumonia': {
        'precautions': ['Hydrate well', 'Monitor oxygen symptoms', 'Practice respiratory hygiene'],
        'diet': ['Warm fluids', 'Vitamin-rich soups', 'Protein-rich soft meals'],
        'exercise': ['Breathing exercises after recovery phase', 'Avoid overexertion while symptomatic'],
        'consult': 'Consult a pulmonologist/physician for fever, persistent cough, or breathing difficulty.'
    }
}


def map_risk(confidence: float) -> str:
    if confidence < 0.45:
        return 'Low'
    if confidence < 0.70:
        return 'Medium'
    return 'High'


def get_recommendations(disease_name: str):
    return DISEASE_RECOMMENDATIONS.get(
        disease_name,
        {
            'precautions': ['Maintain regular health checkups', 'Track symptoms consistently'],
            'diet': ['Balanced diet with hydration'],
            'exercise': ['Regular moderate exercise'],
            'consult': 'Consult a medical professional for accurate diagnosis.'
        }
    )
