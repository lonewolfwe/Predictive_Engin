from datetime import datetime

class InterventionManager:
    """
    Analyzes sector data and risk scores to provide actionable intervention recommendations.
    """
    def __init__(self, log_file_path="data/intervention_logs.txt"):
        self.log_file_path = log_file_path

    def get_recommendation(self, sector, risk_score, all_sectors):
        """
        Generates a recommendation based on risk score and sector data.
        
        Args:
            sector (Sector): The target sector.
            risk_score (float): The calculated risk score (0-100).
            all_sectors (list): List of all Sector objects for context (e.g., adjacent sectors).
            
        Returns:
            str: Recommendation string, or None if no action needed.
        """
        if risk_score <= 60:
            return None
        
        recommendation = ""
        density = sector.get_density()
        
        # Action A: Gating
        if risk_score > 75 and density > 3.5:
            recommendation = f"ACTION: CLOSE ENTRY GATES at {sector.name}"
            
        # Action B: Rerouting (Yellow/Red corresponds generally to > 60 risk in this context)
        # We need a way to determine adjacent sectors. For this task, we'll assume linear adjacency in the list
        # or just pick a random 'other' sector that isn't the current one.
        # Smart Conflict Resolution: Don't reroute to a sector that is also high risk (Yellow/Red).
        elif risk_score > 60:
            best_target = None
            for other_sector in all_sectors:
                if other_sector.sector_id == sector.sector_id:
                    continue
                
                # Check capacity of adjacent sector (assuming 'adjacent' means any other for now or we logic it)
                # Adjacent sector must have < 30% capacity filled to be a valid target
                capacity_percentage = (other_sector.current_population / other_sector.max_capacity) * 100
                
                # Check if target is not 'Yellow' (Risk > 60). Ideally we'd calculate its risk, 
                # but we might only have access to its raw state here. 
                # Let's approx risk by density < 50% max capacity as 'Green' enough for reroute target
                
                if capacity_percentage < 30:
                    best_target = other_sector
                    break
            
            if best_target:
                recommendation = f"ACTION: REROUTE FLOW from {sector.name} to {best_target.name}"
            else:
                 recommendation = f"ACTION: HOLD FLOW at {sector.name} (No suitable reroute targets)"

        # Action C: Personnel Deployment (Density Spiking)
        # We need historical data to determine 'spiking'. 
        # For this simplified version, let's assume if inflow is significantly higher than outflow it's spiking.
        if sector.inflow_rate > sector.outflow_rate * 1.5:
             if recommendation:
                 recommendation += " AND "
             recommendation += f"ACTION: DEPLOY RAPID RESPONSE TEAM to Choke Point {sector.name}"
             
        if recommendation:
            self._log_intervention(recommendation)
            return recommendation
            
        return None

    def _log_intervention(self, message):
        """
        Logs the intervention message to a file.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open(self.log_file_path, "a") as f:
                f.write(f"[{timestamp}] {message}\n")
        except Exception as e:
            print(f"Error logging intervention: {e}")
