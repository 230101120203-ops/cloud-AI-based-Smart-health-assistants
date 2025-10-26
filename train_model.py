import random
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import os
import numpy as np

SYMPTOMS = [
    "fever", "cough", "fatigue", "headache", "body_pain",
    "rash", "sneezing", "nausea", "vomiting", "joint_pain", "sore_throat", "diarrhea"
]

DISEASES = [
    "Common Cold", "Flu", "Dengue", "Malaria", 
    "Allergy", "Gastroenteritis", "Strep Throat"
]

def generate_sample():
    """Generate a sample data point for training with improved symptom patterns"""
    sample = {symptom: 0 for symptom in SYMPTOMS}
    disease = random.choice(DISEASES)
    
    # Enhanced disease-specific symptom patterns based on real medical knowledge
    if disease == "Common Cold":
        # Common cold: respiratory symptoms, mild fever
        core_symptoms = ["cough", "sneezing", "sore_throat"]
        common_symptoms = ["headache", "fatigue"]
        
        for symptom in core_symptoms:
            if random.random() < 0.9:  # 90% chance for core symptoms
                sample[symptom] = 1
        for symptom in common_symptoms:
            if random.random() < 0.6:  # 60% chance for common symptoms
                sample[symptom] = 1
        if random.random() < 0.4:  # 40% chance for mild fever
            sample["fever"] = 1
            
    elif disease == "Flu":
        # Flu: high fever, body pain, respiratory symptoms
        core_symptoms = ["fever", "cough", "fatigue", "body_pain", "headache"]
        common_symptoms = ["sore_throat", "nausea"]
        
        for symptom in core_symptoms:
            if random.random() < 0.85:  # 85% chance for core symptoms
                sample[symptom] = 1
        for symptom in common_symptoms:
            if random.random() < 0.5:  # 50% chance for common symptoms
                sample[symptom] = 1
                
    elif disease == "Dengue":
        # Dengue: high fever, severe body pain, rash, bleeding tendencies
        core_symptoms = ["fever", "headache", "body_pain", "joint_pain"]
        common_symptoms = ["rash", "nausea", "vomiting"]
        
        for symptom in core_symptoms:
            if random.random() < 0.95:  # 95% chance for core symptoms
                sample[symptom] = 1
        for symptom in common_symptoms:
            if random.random() < 0.7:  # 70% chance for common symptoms
                sample[symptom] = 1
            
    elif disease == "Malaria":
        # Malaria: cyclical fever, chills, fatigue
        core_symptoms = ["fever", "headache", "fatigue", "body_pain"]
        common_symptoms = ["nausea", "vomiting", "diarrhea"]
        
        for symptom in core_symptoms:
            if random.random() < 0.9:  # 90% chance for core symptoms
                sample[symptom] = 1
        for symptom in common_symptoms:
            if random.random() < 0.6:  # 60% chance for common symptoms
                sample[symptom] = 1
            
    elif disease == "Allergy":
        # Allergy: respiratory and skin symptoms, no fever
        core_symptoms = ["sneezing", "rash"]
        common_symptoms = ["cough", "headache", "fatigue"]
        
        for symptom in core_symptoms:
            if random.random() < 0.8:  # 80% chance for core symptoms
                sample[symptom] = 1
        for symptom in common_symptoms:
            if random.random() < 0.5:  # 50% chance for common symptoms
                sample[symptom] = 1
        # Allergies typically don't cause fever
        sample["fever"] = 0
            
    elif disease == "Gastroenteritis":
        # Gastroenteritis: digestive symptoms, dehydration
        core_symptoms = ["nausea", "vomiting", "diarrhea"]
        common_symptoms = ["fatigue", "body_pain", "headache"]
        
        for symptom in core_symptoms:
            if random.random() < 0.95:  # 95% chance for core symptoms
                sample[symptom] = 1
        for symptom in common_symptoms:
            if random.random() < 0.6:  # 60% chance for common symptoms
                sample[symptom] = 1
        if random.random() < 0.3:  # 30% chance for fever
            sample["fever"] = 1
                
    elif disease == "Strep Throat":
        # Strep Throat: throat pain, fever, no cough
        core_symptoms = ["sore_throat", "fever", "headache"]
        common_symptoms = ["fatigue", "body_pain", "nausea"]
        
        for symptom in core_symptoms:
            if random.random() < 0.9:  # 90% chance for core symptoms
                sample[symptom] = 1
        for symptom in common_symptoms:
            if random.random() < 0.4:  # 40% chance for common symptoms
                sample[symptom] = 1
        # Strep throat typically doesn't cause cough
        sample["cough"] = 0
    
    # Add realistic noise (symptoms that might occasionally appear)
    for symptom in SYMPTOMS:
        if sample[symptom] == 0 and random.random() < 0.05:  # 5% chance for unexpected symptoms
            sample[symptom] = 1
        elif sample[symptom] == 1 and random.random() < 0.02:  # 2% chance to miss expected symptoms
            sample[symptom] = 0
            
    return sample, disease

def build_dataset(n_samples=3000):
    """Build the training dataset with balanced classes"""
    print("🏗️ Building training dataset...")
    X, y = [], []
    
    # Ensure balanced dataset
    samples_per_disease = n_samples // len(DISEASES)
    
    for disease in DISEASES:
        for i in range(samples_per_disease):
            features, _ = generate_sample()
            # Override the disease to ensure balance
            X.append(features)
            y.append(disease)
            
            if (i + 1) % 100 == 0:
                print(f"Generated {i + 1}/{samples_per_disease} samples for {disease}...")
    
    # Add some extra random samples if needed
    remaining = n_samples - len(X)
    for i in range(remaining):
        features, disease = generate_sample()
        X.append(features)
        y.append(disease)
    
    return pd.DataFrame(X), pd.Series(y)

def print_confusion_matrix(y_true, y_pred, labels):
    """Print a formatted confusion matrix"""
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    print("\n🎯 Confusion Matrix:")
    print(" " * 12 + "".join([f"{label:^12}" for label in labels]))
    for i, label in enumerate(labels):
        print(f"{label:12}" + "".join([f"{cm[i][j]:^12}" for j in range(len(labels))]))

def main():
    """Main training function"""
    print("🚀 Starting model training...")
    print("=" * 50)
    
    # Build dataset
    X, y = build_dataset(3500)
    
    print("\n📊 Dataset Overview:")
    print(f"Total samples: {len(X)}")
    print(f"Number of symptoms: {len(SYMPTOMS)}")
    print(f"Diseases covered: {', '.join(DISEASES)}")
    
    print("\n📈 Disease Distribution:")
    disease_counts = y.value_counts()
    for disease, count in disease_counts.items():
        percentage = (count / len(y)) * 100
        print(f"  {disease:<15}: {count:>4} samples ({percentage:5.1f}%)")
    
    # Prepare features
    print("\n🔄 Preparing features...")
    vectorizer = DictVectorizer(sparse=False)
    X_vectorized = vectorizer.fit_transform(X.to_dict('records'))
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_vectorized, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n📝 Data Split:")
    print(f"  Training set: {X_train.shape[0]:>4} samples ({len(X_train)/len(X)*100:.1f}%)")
    print(f"  Test set:     {X_test.shape[0]:>4} samples ({len(X_test)/len(X)*100:.1f}%)")
    
    # Train model with optimized parameters
    print("\n🎯 Training Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        max_features='sqrt',
        bootstrap=True,
        random_state=42,
        n_jobs=-1,
        verbose=1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    print("\n📊 Model Evaluation:")
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"✅ Accuracy: {accuracy:.2%}")
    print(f"🎯 Precision (Weighted): {classification_report(y_test, y_pred, target_names=DISEASES, output_dict=True)['weighted avg']['precision']:.2%}")
    print(f"🎯 Recall (Weighted): {classification_report(y_test, y_pred, target_names=DISEASES, output_dict=True)['weighted avg']['recall']:.2%}")
    print(f"🎯 F1-Score (Weighted): {classification_report(y_test, y_pred, target_names=DISEASES, output_dict=True)['weighted avg']['f1-score']:.2%}")
    
    print("\n📋 Detailed Classification Report:")
    print(classification_report(y_test, y_pred, target_names=DISEASES))
    
    # Confusion Matrix
    print_confusion_matrix(y_test, y_pred, DISEASES)
    
    # Save model and vectorizer
    model_path = "model.joblib"
    vectorizer_path = "vectorizer.joblib"
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    
    print(f"\n💾 Model saved: {model_path}")
    print(f"💾 Vectorizer saved: {vectorizer_path}")
    
    # Feature importance analysis
    feature_importance = pd.DataFrame({
        'symptom': SYMPTOMS,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n🔍 Feature Importance Analysis:")
    print("+" + "-"*30 + "+")
    print("| Symptom            | Importance |")
    print("+" + "-"*30 + "+")
    for _, row in feature_importance.head(10).iterrows():
        print(f"| {row['symptom']:<18} | {row['importance']:>9.3f} |")
    print("+" + "-"*30 + "+")
    
    # Model insights
    print("\n💡 Model Insights:")
    print(f"  • Number of trees: {model.n_estimators}")
    print(f"  • Max depth: {model.max_depth}")
    print(f"  • Most important symptom: {feature_importance.iloc[0]['symptom']}")
    print(f"  • Least important symptom: {feature_importance.iloc[-1]['symptom']}")
    
    return model, vectorizer, accuracy

if __name__ == "__main__":
    try:
        model, vectorizer, accuracy = main()
        print("\n" + "="*50)
        print(f"🎉 Training completed successfully!")
        print(f"📊 Final Accuracy: {accuracy:.2%}")
        print("="*50)
        
        # Check file sizes
        if os.path.exists("model.joblib") and os.path.exists("vectorizer.joblib"):
            model_size = os.path.getsize("model.joblib") / 1024 / 1024
            vectorizer_size = os.path.getsize("vectorizer.joblib") / 1024 / 1024
            print(f"📁 Model file size: {model_size:.2f} MB")
            print(f"📁 Vectorizer file size: {vectorizer_size:.2f} MB")
            
    except Exception as e:
        print(f"\n❌ Training failed with error: {e}")
        raise