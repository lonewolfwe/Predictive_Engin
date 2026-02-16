
import time
import csv
import os
import random
from datetime import datetime
from src.risk_engine import calculate_risk_score, get_risk_tier
from src.environment import Sector

class SimulationEngine:
    def __init__(self, sectors, data_file="data/raw_telemetry.csv"):
        self.sectors = sectors
        self.data_file = data_file
        self.running = False
        self.tick_count = 0
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        
        # Initialize CSV with header if it doesn't exist or we want to overwrite
        # For this task, we'll overwrite to ensure schema compliance
        try:
            with open(self.data_file, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["timestamp", "sector_id", "current_pop", "inflow", "outflow", "density", "risk_score", "risk_tier"])
        except Exception as e:
            print(f"Error creating CSV file: {e}")
            
        print(f"Simulation initialized. Logging to {self.data_file}")

    def start(self, duration_steps=10):
        self.running = True
        print(f"Starting simulation for {duration_steps} ticks...")
        
        for _ in range(duration_steps):
            self.tick()
            time.sleep(1) # simulate 1 second per tick for demo
            
        self.running = False
        print("Simulation complete.")

    def tick(self, verbose=True):
        self.tick_count += 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        for sector in self.sectors:
            # 1. Simulate Crowd Flow (Simple Random Logic for Demo)
            # In a real engine, this would come from sensors or complex agents
            # Let's make stats fluctuate to trigger risk tiers
            
            # Fluctuate inflow/outflow slightly
            # If tick > 5, spike inflow for Sector A to trigger warning
            if self.tick_count > 3 and sector.name.startswith("Ram Kund"):
                 sector.inflow_rate = random.randint(50, 80)
                 sector.outflow_rate = random.randint(10, 30)
            else:
                 sector.inflow_rate = max(0, sector.inflow_rate + random.randint(-5, 5))
                 sector.outflow_rate = max(0, sector.outflow_rate + random.randint(-5, 5))

            # Update Population
            net_change = sector.inflow_rate - sector.outflow_rate
            # Check if sector has update_population method, else set directly
            if hasattr(sector, 'update_population'):
                 sector.update_population(net_change)
            else:
                 sector.current_population = max(0, sector.current_population + net_change)
            
            # 2. Calculate Risk
            risk_score = calculate_risk_score(
                sector.current_population,
                sector.inflow_rate,
                sector.outflow_rate,
                sector.total_area,
                sector.max_capacity
            )
            
            # 3. Determine Tier and Log Transition
            tier_name, tier_color = get_risk_tier(risk_score)
            
            # Store on sector for Dashboard access
            sector.risk_score = risk_score
            sector.risk_tier = tier_name
            sector.risk_color = tier_color

            # Check for transition (need state tracking? For now just log current status if high)
            # Requirement: "Print a log entry every time a Sector transitions..."
            # We haven't stored previous tier. Let's add it to sector or a dict in Engine.
            # Using a dynamic attribute for now
            prev_tier = getattr(sector, 'last_risk_tier', "Safe")
            
            if prev_tier != tier_name:
                if verbose:
                    print(f"WARNING: Sector {sector.name} has moved from {prev_tier.upper()} to {tier_color} ({tier_name}) - Score: {risk_score:.1f}")
                sector.last_risk_tier = tier_name
            
            # 4. Log to CSV
            try:
                with open(self.data_file, mode='a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        timestamp,
                        sector.sector_id, # Use sector_id
                        sector.current_population,
                        sector.inflow_rate,
                        sector.outflow_rate,
                        f"{sector.get_density():.4f}",
                        f"{risk_score:.2f}",
                        tier_name
                    ])
            except Exception as e:
                if verbose:
                    print(f"Error writing to CSV: {e}")

            # Debug print
            if verbose:
                print(f"[Tick {self.tick_count}] {sector.name}: Pop={sector.current_population}, Density={sector.get_density():.2f}, Risk={risk_score:.1f} ({tier_name})")

