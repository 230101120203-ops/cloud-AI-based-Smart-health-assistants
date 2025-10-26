from flask import Flask, render_template, request, jsonify
import joblib
import os
import re
import numpy as np

app = Flask(__name__)

# Load model and vectorizer
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
VECTORIZER_PATH = os.path.join(os.path.dirname(__file__), "vectorizer.joblib")

model = None
vec = None

# Initialize model
def load_model():
    global model, vec
    try:
        if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
            model = joblib.load(MODEL_PATH)
            vec = joblib.load(VECTORIZER_PATH)
            print("✅ Model and vectorizer loaded successfully")
        else:
            print("❌ Model files not found. Running training...")
            # Train model if files don't exist
            from train_model import build_dataset
            import pandas as pd
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.feature_extraction import DictVectorizer
            from sklearn.model_selection import train_test_split
            
            X, y = build_dataset(2000)
            vec = DictVectorizer(sparse=False)
            X_vec = vec.fit_transform(X.to_dict(orient="records"))
            
            X_train, X_test, y_train, y_test = train_test_split(
                X_vec, y, test_size=0.2, random_state=42, stratify=y
            )
            
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)
            
            joblib.dump(model, MODEL_PATH)
            joblib.dump(vec, VECTORIZER_PATH)
            print("✅ Model trained and saved successfully")
    except Exception as e:
        print(f"❌ Error loading model: {e}")

# Load model on startup
load_model()

SYMPTOMS = [
    "fever", "cough", "fatigue", "headache", "body_pain",
    "rash", "sneezing", "nausea", "vomiting", "joint_pain", "sore_throat", "diarrhea"
]

PRECAUTIONS = {
    "Common Cold": [
        "Get plenty of rest", 
        "Drink lots of fluids", 
        "Use saline nasal drops",
        "Gargle with warm salt water"
    ],
    "Flu": [
        "Consult doctor for proper diagnosis",
        "Rest and stay hydrated",
        "Take prescribed antiviral medication",
        "Use fever reducers as directed"
    ],
    "Dengue": [
        "⚠️ Seek immediate medical attention",
        "Stay well hydrated",
        "Monitor platelet count regularly",
        "Avoid self-medication"
    ],
    "Malaria": [
        "Get blood test immediately",
        "Complete prescribed antimalarial course",
        "Use mosquito nets and repellents",
        "Rest and maintain fluid intake"
    ],
    "Allergy": [
        "Identify and avoid allergens",
        "Use prescribed antihistamines",
        "Keep living areas clean",
        "Consider allergy testing"
    ],
    "Gastroenteritis": [
        "Drink oral rehydration solution",
        "Avoid solid foods initially",
        "Rest and avoid dehydration",
        "Eat bland foods when better"
    ],
    "Strep Throat": [
        "Complete antibiotic course if prescribed",
        "Gargle with warm salt water",
        "Drink warm liquids",
        "Get proper rest"
    ]
}

DISEASE_DESCRIPTIONS = {
    "Common Cold": "Viral infection of the nose and throat",
    "Flu": "Influenza viral infection affecting respiratory system",
    "Dengue": "Mosquito-borne viral disease causing high fever",
    "Malaria": "Parasitic disease transmitted through mosquito bites",
    "Allergy": "Immune system reaction to normally harmless substances",
    "Gastroenteritis": "Inflammation of stomach and intestines",
    "Strep Throat": "Bacterial infection causing throat pain and inflammation"
}

def extract_symptoms_from_text(text):
    """Extract symptoms from user text"""
    text = text.lower()
    found = []
    for symptom in SYMPTOMS:
        symptom_pattern = symptom.replace('_', ' ')
        if (symptom_pattern in text or symptom in text) and \
           (re.search(r'\b' + re.escape(symptom_pattern) + r'\b', text) or 
            re.search(r'\b' + re.escape(symptom) + r'\b', text)):
            found.append(symptom)
    return list(set(found))

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat_api():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                "type": "error",
                "message": "Please describe your symptoms in the chat."
            })
        
        # Extract symptoms from text only
        detected_symptoms = extract_symptoms_from_text(user_message)
        
        response_data = process_symptoms(detected_symptoms, user_message)
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({
            "type": "error",
            "message": f"An error occurred: {str(e)}"
        }), 500

def process_symptoms(symptoms, user_message):
    """Process symptoms and return predictions"""
    
    # Handle greetings
    lower_message = user_message.lower()
    if any(word in lower_message for word in ['hello', 'hi', 'hey', 'namaste']):
        return {
            "type": "greeting",
            "message": "👋 Hello! I'm your Health Assistant. Please describe your symptoms (e.g., 'I have fever and headache since morning').",
            "symptoms_detected": []
        }
    
    # Handle thanks
    if any(word in lower_message for word in ['thank', 'thanks']):
        return {
            "type": "thanks",
            "message": "You're welcome! 😊 I hope you feel better soon. Let me know if you have any other questions.",
            "symptoms_detected": []
        }
    
    # Handle goodbye
    if any(word in lower_message for word in ['bye', 'goodbye', 'see you']):
        return {
            "type": "goodbye",
            "message": "👋 Take care! Remember to consult a doctor if symptoms persist or worsen.",
            "symptoms_detected": []
        }
    
    # If no symptoms detected
    if not symptoms:
        return {
            "type": "no_symptoms",
            "message": "I couldn't identify specific symptoms from your description.",
            "suggested_phrases": [
                "I have fever and body pain since yesterday",
                "Feeling tired with cough and sneezing",
                "Headache with nausea and vomiting since morning",
                "Sore throat and runny nose for 2 days",
                "Fever with joint pain and rash"
            ]
        }
    
    # Get predictions from model
    if model and vec:
        try:
            # Create feature vector
            features = {symptom: 1 if symptom in symptoms else 0 for symptom in SYMPTOMS}
            feature_vector = vec.transform([features])
            
            # Get predictions
            probabilities = model.predict_proba(feature_vector)[0]
            predictions = list(zip(model.classes_, probabilities))
            predictions.sort(key=lambda x: x[1], reverse=True)
            
            # Format top 3 predictions
            top_predictions = []
            for disease, prob in predictions[:3]:
                probability_percent = round(prob * 100, 1)
                top_predictions.append({
                    "disease": disease,
                    "probability": probability_percent,
                    "description": DISEASE_DESCRIPTIONS.get(disease, ""),
                    "precautions": PRECAUTIONS.get(disease, []),
                    "severity": "high" if disease in ["Dengue", "Malaria"] else "medium" if disease in ["Flu", "Strep Throat"] else "low"
                })
            
            return {
                "type": "diagnosis",
                "symptoms_detected": symptoms,
                "predictions": top_predictions,
                "message": f"Based on your symptoms: {', '.join([s.replace('_', ' ').title() for s in symptoms])}",
                "disclaimer": "⚠️ This is an AI-assisted suggestion. Please consult a healthcare professional for proper diagnosis and treatment."
            }
            
        except Exception as e:
            print(f"Model prediction error: {e}")
            return {
                "type": "error",
                "message": "I encountered an error while analyzing your symptoms. Please try again.",
                "symptoms_detected": symptoms
            }
    
    else:
        # Fallback response if model isn't loaded
        return {
            "type": "fallback",
            "symptoms_detected": symptoms,
            "message": f"I detected these symptoms: {', '.join([s.replace('_', ' ').title() for s in symptoms])}.",
            "general_advice": [
                "Rest well and stay hydrated",
                "Monitor your temperature regularly",
                "Seek medical help if symptoms worsen",
                "Avoid self-medication without proper diagnosis"
            ]
        }

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None,
        "symptoms_available": len(SYMPTOMS),
        "diseases_covered": len(PRECAUTIONS)
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)