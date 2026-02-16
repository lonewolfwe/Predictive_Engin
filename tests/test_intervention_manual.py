import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from environment import Sector
from intervention_agent import InterventionManager

def test_interventions():
    print("Testing Intervention Logic...")
    manager = InterventionManager()
    
    # Setup Sectors
    sector_a = Sector("A", "Sector A", 1000, 4000) # Area 1000, Cap 4000
    sector_b = Sector("B", "Sector B", 1000, 4000)
    
    all_sectors = [sector_a, sector_b]
    
    # Test Case 1: High Risk, High Density -> ACTION A (Gating)
    print("\nTest Case 1: High Risk (80), High Density (3.6) -> Expect GATING")
    sector_a.current_population = 3600 # Density 3.6
    risk_score = 80
    rec = manager.get_recommendation(sector_a, risk_score, all_sectors)
    print(f"Recommendation: {rec}")
    assert "CLOSE ENTRY GATES" in rec
    
    # Test Case 2: High Risk (70), Low Density -> ACTION B (Reroute)
    print("\nTest Case 2: Medium Risk (70), Low Density (Reroute) -> Expect REROUTE")
    sector_a.current_population = 2000 # Density 2.0
    # Ensure Sector B is safe for reroute (<30% cap)
    sector_b.current_population = 500 # 500/4000 = 12.5%
    
    rec = manager.get_recommendation(sector_a, 70, all_sectors)
    print(f"Recommendation: {rec}")
    assert "REROUTE FLOW" in rec
    
    # Test Case 3: High Risk, Spiking Flow -> ACTION C (Rapid Response)
    print("\nTest Case 3: Spiking Flow -> Expect RAPID RESPONSE")
    sector_a.inflow_rate = 100
    sector_a.outflow_rate = 10 # Spiking > 1.5x
    
    rec = manager.get_recommendation(sector_a, 65, all_sectors)
    print(f"Recommendation: {rec}")
    assert "DEPLOY RAPID RESPONSE TEAM" in rec
    
    print("\nVerification Complete!")

if __name__ == "__main__":
    test_interventions()
