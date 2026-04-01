import requests
import time

API_URL = "http://localhost:8000/api/telemetry"

# Initial "Seed" Data for 3 Satellites in LEO (Low Earth Orbit)
# Positions in km (approx 500km altitude), Velocities in km/s
initial_satellites = {
    "objects": [
        {
            "id": "AETHER-01",
            "x": 6878.0, "y": 0.0, "z": 0.0,
            "vx": 0.0, "vy": 7.6, "vz": 0.0
        },
        {
            "id": "AETHER-02",
            "x": 0.0, "y": 6878.0, "z": 0.0,
            "vx": -7.6, "vy": 0.0, "vz": 0.0
        },
        {
            "id": "AETHER-03",
            "x": 4863.0, "y": 4863.0, "z": 0.0,
            "vx": -5.3, "vy": 5.3, "vz": 0.0
        }
    ]
}

def seed():
    print("🛰️ Seeding Project AETHER with initial telemetry...")
    try:
        response = requests.post(API_URL, json=initial_satellites)
        if response.status_code == 200:
            print("✅ Success: 3 Satellites deployed to orbit.")
        else:
            print(f"❌ Failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: Backend not reachable. {e}")

if __name__ == "__main__":
    seed()