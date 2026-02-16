
from environment import Sector
from simulator import SimulationEngine

def main():
    print("Initializing MG-PRE Physical World Simulation...")
    
    # Instantiate sectors based on requirements
    # Sector A (Ghat): 5,000 m^2
    sector_a = Sector(sector_id="SEC-A", name="Ram Kund - Main Ghat", total_area=5000, max_capacity=20000)
    # Start with some population
    sector_a.current_population = 10000 
    sector_a.inflow_rate = 50
    sector_a.outflow_rate = 40
    
    # Sector B (Transit Corridor): 2,000 m^2
    sector_b = Sector(sector_id="SEC-B", name="Transit Corridor", total_area=2000)
    sector_b.current_population = 500
    
    # Sector C (Holding Area): 10,000 m^2
    sector_c = Sector(sector_id="SEC-C", name="Holding Area", total_area=10000)
    
    sectors = [sector_a, sector_b, sector_c]
    
    # Initialize Simulation Engine
    sim_engine = SimulationEngine(sectors)
    
    # Run Simulation
    sim_engine.start(duration_steps=10)
    
if __name__ == "__main__":
    main()
