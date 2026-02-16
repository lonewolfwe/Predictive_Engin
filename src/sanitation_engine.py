class ToiletCluster:
    """
    Represents a cluster of mobile toilets in a sector.
    """
    def __init__(self, cluster_id, name, sector_id, total_units, usage_rate_per_person=0.1):
        """
        Initializes the ToiletCluster.

        Args:
            cluster_id (str): Unique identifier for the cluster.
            name (str): Name of the cluster.
            sector_id (str): ID of the sector where the cluster is located.
            total_units (int): Number of toilet units.
            usage_rate_per_person (float): Estimated fill increase per person per minute (default 0.1%).
        """
        self.cluster_id = cluster_id
        self.name = name
        self.sector_id = sector_id
        self.total_units = total_units
        self.usage_rate_per_person = usage_rate_per_person
        
        self.current_fill_level = 0.0 # Percentage 0-100
        self.status = "Functional" # Functional, Needs Cleaning, Overflowing
        self.cleaning_accessibility = 1.0 # 1.0 = 100% accessible
        self.last_cleaning_time = 0 # Simulation tick/time

    def update_state(self, sector_population, sector_risk_score, time_step_minutes=1):
        """
        Updates the state of the toilet cluster based on population and risk.

        Args:
            sector_population (int): Current population of the sector.
            sector_risk_score (float): Current risk score of the sector (0-100).
            time_step_minutes (int): Simulation time step in minutes.
        """
        
        # 1. Update Accessibility based on Blockage Logic
        # Rule: If crowd_risk_score > 70, set cleaning_accessibility to 0.1 (10%).
        if sector_risk_score > 70:
            self.cleaning_accessibility = 0.1
        else:
             # Recovery logic? Or stay low? 
             # Prompt implies strict rule: "If > 70...". We should probably reset if it drops?
             # Let's assume it recovers if risk drops, maybe slowly or instantly. 
             # For simplicity, let's say it returns to 1.0 if risk <= 70.
            self.cleaning_accessibility = 1.0

        # 2. Update Fill Level
        # Usage depends on population.
        # Fill Rate = (Population * Usage Rate) / Total Units ? 
        # Actually user spec says: "Estimated usage per minute based on sector population."
        # usage_rate_per_person is a float. Let's assume it adds to the TOTAL fill percentage.
        # A simple linear model:
        # fill_increase = (population * usage_rate_per_person) * time_step_minutes
        # But wait, usage_rate_per_person usually means "probability of use".
        # Let's interpret usage_rate_per_person as "Percent fill added per person per minute".
        # That seems high. 0.005 is suggested in plan.
        # Let's stick to the flexible argument.
        
        # However, total_units should dampen the fill rate.
        # If I have 10 toilets, they fill slower than 1 toilet for same population?
        # Let's assume usage_rate_per_person is aggregate load.
        # Distributed across units: effective_fill_rate = (pop * rate) / total_units
        
        if self.total_units > 0:
            fill_increase = (sector_population * self.usage_rate_per_person * time_step_minutes) / self.total_units
        else:
            fill_increase = 0
            
        self.current_fill_level += fill_increase
        
        # Cap at 100
        if self.current_fill_level >= 100:
            self.current_fill_level = 100
            self.status = "Overflowing"
        elif self.current_fill_level >= 80:
             self.status = "Needs Cleaning"
        else:
             self.status = "Functional"

    def predict_overflow_time(self, sector_population):
        """
        Calculates minutes remaining before fill_level reaches 100%.

        Args:
             sector_population (int): Current sector population.
        
        Returns:
            float: Minutes remaining. Returns infinity if no fill rate.
        """
        if self.current_fill_level >= 100:
            return 0.0
            
        remaining_capacity = 100 - self.current_fill_level
        
        if self.total_units > 0 and sector_population > 0:
            fill_rate_per_minute = (sector_population * self.usage_rate_per_person) / self.total_units
            if fill_rate_per_minute <= 0:
                return float('inf')
            
            minutes_remaining = remaining_capacity / fill_rate_per_minute
            return minutes_remaining
        else:
             return float('inf')

    def get_dispatch_alert(self, sector_population):
        """
        Generates a dispatch order 30 minutes before the predicted overflow.
        
        Returns:
            bool: True if alert is needed.
        """
        predicted_time = self.predict_overflow_time(sector_population)
        if predicted_time <= 30:
            return True
        return False

    def clean(self):
        """
        Simulates cleaning the cluster.
        """
        # Checks if accessible?
        # Logic says dispatch order is GENERATED. 
        # Cleaning action might happen later.
        # We'll just provide a method to reset.
        if self.cleaning_accessibility > 0.5: # Simple check
            self.current_fill_level = 0
            self.status = "Functional"
            return True
        else:
            return False

    def __str__(self):
        return f"Cluster {self.name} (Sec: {self.sector_id}): {self.current_fill_level:.1f}% Full | Status: {self.status} | Access: {self.cleaning_accessibility*100:.0f}%"
