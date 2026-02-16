import http.server
import socketserver
import json
import threading
import time
import sys
import os

# Add project root to sys.path to allow imports from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.environment import Sector
from src.simulator import SimulationEngine
from src.intervention_agent import InterventionManager

# Configuration
PORT = 8000
sectors = [
    Sector("SEC-01", "Ram Kund (Main Ghat)", 5000, lat=20.0059, lon=73.7911),
    Sector("SEC-02", "Sita Gufaa Entry", 3500, lat=20.0020, lon=73.7950),
    Sector("SEC-03", "Tapovan Transit Camp", 8000, lat=19.9950, lon=73.8000),
    Sector("SEC-04", "Panchvati Market", 6000, lat=20.0080, lon=73.7930),
]

# Global State
state = {
    "engine": SimulationEngine(sectors, data_file="data/dashboard_telemetry.csv"),
    "intervention_manager": InterventionManager(),
    "running": False,
    "speed": 1.0
}

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Construct Status JSON
            engine = state["engine"]
            current_sectors = engine.sectors
            
            # Interventions
            interventions = []
            for s in current_sectors:
                rec = state["intervention_manager"].get_recommendation(s, s.risk_score, current_sectors)
                if rec:
                    interventions.append(rec)
            
            data = {
                "running": state["running"],
                "speed": state["speed"],
                "tick": engine.tick_count,
                "metrics": {
                    "total_pop": sum(s.current_population for s in current_sectors),
                    "active_alerts": sum(1 for s in current_sectors if s.risk_score > 70),
                    "max_density_sector": max(current_sectors, key=lambda s: s.get_density()).name,
                    "max_density_val": max(current_sectors, key=lambda s: s.get_density()).get_density()
                },
                "sectors": [{
                    "id": s.sector_id,
                    "name": s.name,
                    "pop": s.current_population,
                    "risk": s.risk_score,
                    "density": s.get_density(),
                    "tier": s.risk_tier if hasattr(s, 'risk_tier') else "Safe",
                    "lat": s.lat,
                    "lon": s.lon
                } for s in current_sectors],
                "interventions": interventions
            }
            
            self.wfile.write(json.dumps(data).encode())
        
        elif self.path == '/':
            # Serve dashboard.html
            self.path = '/src/dashboard.html'
            return http.server.SimpleHTTPRequestHandler.do_GET(self)
        else:
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self):
        if self.path == '/api/control':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            command = json.loads(post_data)
            
            if "action" in command:
                if command["action"] == "start":
                    state["running"] = True
                elif command["action"] == "pause":
                    state["running"] = False
                elif command["action"] == "speed":
                    state["speed"] = float(command.get("value", 1.0))
            
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())

# Simulation Loop in Background Thread
def simulation_loop():
    print("Simulation Loop Started...")
    while True:
        if state["running"]:
            state["engine"].tick(verbose=False)
            time.sleep(1.0 / state["speed"])
        else:
            time.sleep(0.5)

if __name__ == "__main__":
    # Start Simulation Thread
    sim_thread = threading.Thread(target=simulation_loop, daemon=True)
    sim_thread.start()
    
    # Start HTTP Server
    print(f"Starting Dashboard Server at http://localhost:{PORT}")
    with socketserver.TCPServer(("", PORT), DashboardHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
