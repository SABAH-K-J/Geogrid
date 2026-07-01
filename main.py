from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import redis
import os
import asyncio
import models
from models import SessionLocal, engine
from sqlalchemy import text

models.Base.metadata.create_all(bind=engine)
def sync_redis_to_postgres():
    """
    Background Task: Move data from RAM (Redis) to Disk (Postgres)
    """
    db = SessionLocal()
    try:
        # 1. Get ALL drivers from Redis (Simulate a "Dump")
        # We search a massive radius (1000km) to ensure we catch everyone
        drivers_data = r.georadius("drivers_loc", -122.4194, 37.7749, 1000, unit="km", withcoord=True)
        
        print(f"💾 SYNC: Saving {len(drivers_data)} drivers to DB...")
        
        for member, (lng, lat) in drivers_data:
            driver_id = int(member)
            
            # 2. Check if driver exists
            driver = db.query(models.Driver).filter(models.Driver.id == driver_id).first()
            
            # 3. Create WKT (Well-Known Text) Point for PostGIS
            # format: POINT(lng lat)
            location_wkt = f"POINT({lng} {lat})"
            
            if not driver:
                # Create new
                driver = models.Driver(id=driver_id, name=f"Driver {driver_id}", status="ACTIVE")
                driver.location = location_wkt
                db.add(driver)
            else:
                # Update existing
                driver.location = location_wkt
                
        db.commit()
    except Exception as e:
        print(f"❌ Sync Error: {e}")
        db.rollback()
    finally:
        db.close()

app = FastAPI()


# Enable CORS (Still needed for the HTTP parts)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", 6379))
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)

@app.on_event("startup")
async def startup_event():
    # Run the sync loop in the background
    asyncio.create_task(run_periodic_sync())

async def run_periodic_sync():
    while True:
        # Run the blocking DB code in a separate thread so we don't freeze the map
        await asyncio.to_thread(sync_redis_to_postgres)
        
        # Wait 10 seconds before next sync
        await asyncio.sleep(10)
# --- 1. The Connection Manager ---
# This class manages all active WebSocket connections (users looking at the map)
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        # Send the update to EVERYONE connected
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

@app.get("/")
def read_root():
    return {"message": "GeoGrid Real-Time Dispatch 🚀"}

# --- 2. The WebSocket Endpoint ---
# The frontend connects here: ws://localhost:8000/ws
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # We just listen. We don't expect the frontend to send us anything,
            # but we need this loop to keep the connection alive.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# --- 3. The Update Endpoint (Now with Broadcast) ---
@app.post("/update-location")
async def update_location(driver_id: int, lat: float, lng: float):
    # A. Save to Redis (The Speed Layer)
    r.geoadd("drivers_loc", (lng, lat, str(driver_id)))
    
    # B. Push to WebSockets (The Real-Time Layer)
    # We construct a message and send it to the ConnectionManager
    update_msg = {
        "id": driver_id,
        "lat": lat,
        "lng": lng
    }
    await manager.broadcast(update_msg)
    
    return {"status": "updated"}

# (Keep the HTTP endpoints for initial load)
@app.get("/map-data")
def get_map_data():
    results = r.georadius("drivers_loc", -122.4194, 37.7749, 50, unit="km", withcoord=True)
    features = []
    for member, (lng, lat) in results:
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lng, lat]},
            "properties": {"driver_id": int(member)}
        })
    return {"type": "FeatureCollection", "features": features}