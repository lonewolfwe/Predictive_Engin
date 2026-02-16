
def calculate_risk_score(current_pop, inflow, outflow, area, max_capacity):
    """
    Calculates the Real-Time Risk Score (0-100) based on telemetry data.

    Args:
        current_pop (int): Current number of people in the sector.
        inflow (float): Rate of people entering per minute.
        outflow (float): Rate of people exiting per minute.
        area (float): Total area of the sector in square meters.
        max_capacity (int): Maximum safe capacity of the sector.

    Returns:
        float: Risk Score between 0 and 100.
    """
    if area <= 0:
        return 0.0

    # 1. Base Density Component
    density = current_pop / area
    base_score = 0.0
    
    # "If density >= 4, start with a base score of 70"
    if density >= 4:
        base_score = 70.0
    else:
        # Scale linearly up to 70 for density < 4
        base_score = (density / 4.0) * 70.0

    risk_score = base_score

    # 2. Velocity/Trend Component
    # "If Net Flow is positive and increasing, apply a multiplier"
    # We only have current tick inflow/outflow here. 
    # "Net Flow is positive" check:
    net_flow = inflow - outflow
    
    if net_flow > 0:
        # Requirement: "apply a multiplier to the risk score".
        # Let's say 1.1x.
        risk_score *= 1.1
    
    # 3. Predictive Buffer: Time-to-Critical (TTC)
    # "If current growth continues, how many minutes until max_capacity is reached?"
    # TTC = (Max - Current) / NetFlow
    if net_flow > 0:
        remaining_capacity = max_capacity - current_pop
        if remaining_capacity > 0:
            time_to_critical = remaining_capacity / net_flow # Minutes
            
            # "If TCD < 15 minutes, add 20 points"
            if time_to_critical < 15:
                # Add 20 points
                risk_score += 20
        else:
             # Already at or above capacity
             risk_score += 20 

    # Cap at 100
    risk_score = min(risk_score, 100.0)
    # Floor at 0
    risk_score = max(risk_score, 0.0)

    return risk_score

def get_risk_tier(risk_score):
    """
    Returns the mapped Risk Tier and Color.
    
    Args:
        risk_score (float): The calculated risk score (0-100).
        
    Returns:
        tuple: (tier_name, color_code) - e.g. ("Danger", "RED")
    """
    if risk_score <= 40:
        return "Safe", "GREEN"
    elif risk_score <= 70:
        return "Caution", "YELLOW"
    else:
        return "Danger", "RED"
