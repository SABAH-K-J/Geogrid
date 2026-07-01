# GeoGrid: Real-Time Fleet Dispatch System 🌍

GeoGrid is a high-performance, real-time fleet location tracking and dispatch visualization system. It demonstrates a multi-tiered data architecture designed for handling high-frequency telemetry data using an in-memory datastore and asynchronous persistence.

## 🏗️ Architecture

```mermaid
graph TD
    A[Traffic Simulator] -->|HTTP POST| B("FastAPI Server")
    B -->|geoadd| C[("Redis")]
    C -->|async sync| D[("PostgreSQL/PostGIS")]
    B -->|WebSocket| E["Web Client (Leaflet.js)"]
```

- **FastAPI:** Handles HTTP endpoints for data ingestion and WebSocket connections for real-time streaming.
- **Redis (Speed Layer):** Uses Redis geospatial indexing (`geoadd`, `georadius`) for rapid write operations and in-memory location tracking.
- **PostgreSQL + PostGIS (Persistent Layer):** A background asynchronous task (`asyncio`) periodically synchronizes the location states from Redis to Postgres for long-term storage.
- **Leaflet.js:** Visualizes the driver locations in real-time on the browser.

## 🚀 Getting Started

### Prerequisites
- Docker
- Docker Compose

### Running the Application

1. **Clone the repository** (if applicable):
   ```bash
   git clone <your-repo-url>
   cd GeoGrid
   ```

2. **Start the services** using Docker Compose:
   ```bash
   docker-compose up --build -d
   ```
   *This spins up PostgreSQL, Redis, and the FastAPI application.*

3. **View the Map:**
   Open `map.html` in your web browser. It will connect directly to the WebSocket server to display live updates.

4. **Simulate Traffic:**
   To see the system in action, start the traffic simulator in a separate terminal:
   ```bash
   # Ensure you have the requirements installed locally or run this inside a Python container
   pip install -r requirements.txt
   python simulate_traffic.py
   ```

## 🛠️ Environment Variables

The application respects the following environment variables (with defaults configured for the `docker-compose` environment):

- `DATABASE_URL`: Connection string for PostgreSQL (default: `postgresql://user:password@db/geogrid`)
- `REDIS_HOST`: Redis host name (default: `redis`)
- `REDIS_PORT`: Redis port (default: `6379`)

## 📜 License
MIT License
