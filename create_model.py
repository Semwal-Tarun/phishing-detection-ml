import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import warnings
warnings.filterwarnings('ignore')

print("Creating phishing detection model...")

# Set random seed for reproducibility
np.random.seed(42)

# Create realistic synthetic dataset
n_legitimate = 10000  # Smaller dataset for faster training
n_phishing = 8000
total_samples = n_legitimate + n_phishing

print(f"Generating {total_samples} sample URLs...")

# Create feature data
data = {}

# URL-based features with realistic distributions
data['URLLength'] = np.concatenate([
    np.random.normal(40, 20, n_legitimate).astype(int).clip(10, 200),
    np.random.normal(65, 25, n_phishing).astype(int).clip(15, 300)
])

data['DomainLength'] = np.concatenate([
    np.random.normal(15, 8, n_legitimate).astype(int).clip(5, 40),
    np.random.normal(20, 10, n_phishing).astype(int).clip(8, 50)
])

data['IsDomainIP'] = np.concatenate([
    np.random.choice([0, 1], n_legitimate, p=[0.95, 0.05]),
    np.random.choice([0, 1], n_phishing, p=[0.85, 0.15])
])

data['URLSimilarityIndex'] = np.concatenate([
    np.random.uniform(0.1, 0.6, n_legitimate),
    np.random.uniform(0.4, 0.95, n_phishing)
])

data['CharContinuationRate'] = np.concatenate([
    np.random.uniform(0.05, 0.4, n_legitimate),
    np.random.uniform(0.25, 0.8, n_phishing)
])

data['TLDLegitimateProb'] = np.concatenate([
    np.random.uniform(0.5, 0.95, n_legitimate),
    np.random.uniform(0.1, 0.7, n_phishing)
])

data['HasHTTPS'] = np.concatenate([
    np.random.choice([0, 1], n_legitimate, p=[0.3, 0.7]),
    np.random.choice([0, 1], n_phishing, p=[0.6, 0.4])
])

data['SubdomainCount'] = np.concatenate([
    np.random.poisson(1.2, n_legitimate).clip(0, 6),
    np.random.poisson(2.5, n_phishing).clip(0, 8)
])

data['SpecialCharCount'] = np.concatenate([
    np.random.poisson(3, n_legitimate).clip(0, 15),
    np.random.poisson(5, n_phishing).clip(0, 20)
])

data['PathLength'] = np.concatenate([
    np.random.normal(20, 15, n_legitimate).astype(int).clip(0, 80),
    np.random.normal(35, 20, n_phishing).astype(int).clip(0, 120)
])

# Add noise features for realism
data['NoiseFeature1'] = np.random.uniform(0, 1, total_samples)
data['NoiseFeature2'] = np.random.normal(0, 1, total_samples)

# Create labels (1 = Legitimate, 0 = Phishing)
labels = np.concatenate([
    np.ones(n_legitimate),   # Legitimate = 1
    np.zeros(n_phishing)     # Phishing = 0
])

# Add 1% label noise for realism
noise_indices = np.random.choice(total_samples, int(0.01 * total_samples), replace=False)
labels[noise_indices] = 1 - labels[noise_indices]

data['Label'] = labels

# Convert to DataFrame
df = pd.DataFrame(data)
print(f"Dataset created: {len(df)} samples")

df.to_csv('synthetic_phishing_dataset.csv', index=False)
print("✅ Saved synthetic dataset to synthetic_phishing_dataset.csv")


# Prepare features and target
X = df.drop(['Label'], axis=1)
y = df['Label']
feature_names = list(X.columns)

print("Feature names:", feature_names)

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("Training the model...")

# Train Random Forest model
model = RandomForestClassifier(
    n_estimators=50,      # Smaller for faster training
    max_depth=12,         # Reasonable depth
    min_samples_split=10,
    min_samples_leaf=5,
    random_state=42,
    n_jobs=-1            # Use all CPU cores
)

model.fit(X_train, y_train)

# Test the model
from sklearn.metrics import accuracy_score, classification_report

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\n✅ Model trained successfully!")
print(f"📊 Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Phishing', 'Legitimate']))

# Save the model and feature names
print("Saving model files...")
joblib.dump(model, 'phishing_model_realistic.pkl')
joblib.dump(feature_names, 'feature_names.pkl')

print("✅ Files saved:")
print("  - phishing_model_realistic.pkl")
print("  - feature_names.pkl")
print("\n🚀 Ready to run your Flask app!")
print("Run: python run.py")
