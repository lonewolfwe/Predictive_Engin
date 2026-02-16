import time
import sys
from datetime import datetime, timedelta
from src.simulator import SimulationEngine
from src.environment import Sector
from src.intervention_agent import InterventionManager
from src.dashboard import Dashboard

def run_demo():
    # 1. Setup Environment
    sectors = [
        Sector("SEC-001", "Ram Kund (River)", 5000, max_capacity=20000),
        Sector("SEC-002", "Main Gate", 2000, max_capacity=8000),
        Sector("SEC-003", "Temple Lane", 1500, max_capacity=6000),
        Sector("SEC-004", "Market Chowk", 3000, max_capacity=10000)
    ]

    # Initialize Components
    engine = SimulationEngine(sectors, data_file="data/demo_telemetry.csv")
    intervention_manager = InterventionManager(log_file_path="data/demo_interventions.txt")
    dashboard = Dashboard()

    # Time Simulation
    # Start at 04:00 AM (Peak Bathing Time approach)
    sim_time = datetime.strptime("2026-02-14 04:00:00", "%Y-%m-%d %H:%M:%S")

    try:
        while True:
            # Advance time
            sim_time += timedelta(minutes=5) # Each tick is 5 'minutes'
            formatted_time = sim_time.strftime("%I:%M %p")

            # Tick Engine (Data Update)
            engine.tick(verbose=False)

            # Check for Interventions logic
            new_alert = None
            for sector in sectors:
                risk_score = getattr(sector, 'risk_score', 0)
                rec = intervention_manager.get_recommendation(sector, risk_score, sectors)
                if rec:
                    new_alert = f"[{sector.name}] {rec}"
                    # In a real app we might handle multiple alerts per tick, here just one for display is fine or queue them
                    dashboard.add_alert(new_alert) 

            # Update Dashboard
            dashboard.update(formatted_time, sectors)

            # Control Speed
            time.sleep(1.0) # 1 real second = 5 sim minutes

    except KeyboardInterrupt:
        print("\nSimulation stopped by user.")
        print("MVP COMPLETE: Predictive Risk Engine is live.")
        sys.exit(0)

if __name__ == "__main__":
    run_demo()
