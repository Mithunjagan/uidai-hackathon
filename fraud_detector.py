import pandas as pd
import time
import os
from sklearn.ensemble import IsolationForest
import joblib

LOG_FILE = 'logs/live_auth_logs.csv'
MODEL_FILE = 'models/isolation_forest.pkl'
os.makedirs('models', exist_ok=True)

print("🔍 Initializing Fraud Detection Engine...")

# 1. Train a Quick Model on 'Boot' (In real life, load a saved model)
# We need some dummy data to initialize the model structure
dummy_data = pd.DataFrame({
    'response_time_ms': [200, 300, 400, 1200, 50],
    'is_error': [0, 0, 0, 0, 1] 
})
model = IsolationForest(contamination=0.1)
model.fit(dummy_data)

print("✅ Model Loaded. Listening for live transactions...")

def process_new_logs(df_chunk):
    if df_chunk.empty: return

    # Feature Engineering (Simplify for real-time demo)
    # Convert 'error_code' to numerical risk: 000->0, Others->1
    df_chunk['is_error'] = df_chunk['error_code'].apply(lambda x: 0 if str(x) == "000" else 1)
    
    # Predict
    features = df_chunk[['response_time_ms', 'is_error']]
    df_chunk['anomaly_score'] = model.decision_function(features)
    df_chunk['prediction'] = model.predict(features)
    
    # Filter Fraud (-1)
    frauds = df_chunk[df_chunk['prediction'] == -1]
    
    if not frauds.empty:
        print("\n🚨 FRAUD DETECTED 🚨")
        print(frauds[['timestamp', 'ref_key', 'device_id', 'error_code']].to_string(index=False))
        print("-" * 50)
    else:
        print(f"✅ Processed {len(df_chunk)} logs - All Clear")

# Real-time File Watching
try:
    with open(LOG_FILE, 'r') as f:
        # Move to end of file
        f.seek(0, 2)
        
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5) # Sleep briefly
                continue
            
            # Parse line (simple CSV parse)
            parts = line.strip().split(',')
            if len(parts) < 6: continue
            
            # Create DataFrame for single row
            row = pd.DataFrame([parts], columns=['timestamp', 'ref_key', 'device_id', 'auth_status', 'error_code', 'response_time_ms'])
            row['response_time_ms'] = pd.to_numeric(row['response_time_ms'])
            
            process_new_logs(row)

except KeyboardInterrupt:
    print("\n🛑 Detector Stopped.")
except FileNotFoundError:
    print("❌ Log file not found. Run generator.py first!")