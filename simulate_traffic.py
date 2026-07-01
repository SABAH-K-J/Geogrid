import time
import random
import requests
import concurrent.futures
import sys

# Configuration
API_URL = "http://localhost:8000/update-location"
NUM_DRIVERS = 500  # That's a lot of traffic!
CITY_LAT = 37.7749 # San Francisco
CITY_LNG = -122.4194

print(f"Initializing {NUM_DRIVERS} drivers in San Francisco...")

# 1. Create drivers with random starting positions
drivers = []
for i in range(NUM_DRIVERS):
    drivers.append({
        "id": i,
        "lat": CITY_LAT + random.uniform(-0.05, 0.05),
        "lng": CITY_LNG + random.uniform(-0.05, 0.05),
        "direction_lat": random.uniform(-0.0001, 0.0001),
        "direction_lng": random.uniform(-0.0001, 0.0001)
    })

def move_and_update(driver):
    # Move the driver slightly (Random Walk)
    driver["lat"] += driver["direction_lat"]
    driver["lng"] += driver["direction_lng"]
    
    # 5% chance to change direction (so they don't just fly off the map)
    if random.random() < 0.05:
        driver["direction_lat"] = random.uniform(-0.0001, 0.0001)
        driver["direction_lng"] = random.uniform(-0.0001, 0.0001)

    try:
        # Send Data to your API
        resp = requests.post(API_URL, params={
            "driver_id": driver["id"],
            "lat": driver["lat"],
            "lng": driver["lng"]
        }, timeout=0.5)
        return resp.status_code
    except:
        return 0

# 2. Main Loop
while True:
    start_time = time.time()
    
    # Use ThreadPool to blast requests in parallel (simulating real world)
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        results = list(executor.map(move_and_update, drivers))
    
    # Calc stats
    success = results.count(200)
    duration = time.time() - start_time
    
    sys.stdout.write(f"\rUpdates: {success}/{NUM_DRIVERS} | Time: {duration:.2f}s | RPS: {int(success/duration)}")
    sys.stdout.flush()
    
    time.sleep(0.5) # Wait half a second before next batch