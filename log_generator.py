import time
import random
import csv
import os
from datetime import datetime

# Setup
LOG_FILE = 'logs/live_auth_logs.csv'
os.makedirs('logs', exist_ok=True)

# Headers
headers = ['timestamp', 'ref_key', 'device_id', 'auth_status', 'error_code', 'response_time_ms']

# Initialize File with Headers if it doesn't exist
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)

def generate_log():
    # Simulate 95% Normal, 5% Fraud
    is_fraud = random.random() > 0.95
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if is_fraud:
        # Fraud Pattern: High Velocity / Replay Attack
        ref_key = f"REF-{random.randint(1000, 1005)}" # Same 5 users
        device_id = f"DEV-{random.randint(900, 905)}" # Suspicious devices
        auth_status = "FAIL"
        error_code = "300" # Biometric Mismatch
        response_time = random.randint(50, 100) # Unusually fast
    else:
        # Normal Pattern
        ref_key = f"REF-{random.randint(1000, 9999)}"
        device_id = f"DEV-{random.randint(1000, 5000)}"
        auth_status = "SUCCESS"
        error_code = "000"
        response_time = random.randint(200, 1500) # Normal latency

    return [timestamp, ref_key, device_id, auth_status, error_code, response_time]

print(f"🚀 AUA Simulation Started. Writing to {LOG_FILE}...")
print("Press Ctrl+C to stop.")

try:
    while True:
        with open(LOG_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            # Burst of traffic (1-5 logs at a time)
            for _ in range(random.randint(1, 5)):
                writer.writerow(generate_log())
        
        time.sleep(1) # Wait 1 second before next burst
except KeyboardInterrupt:
    print("\n🛑 Simulation Stopped.")