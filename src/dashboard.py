import os
import time

class Dashboard:
    def __init__(self):
        self.alerts = []

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def add_alert(self, alert):
        if alert and alert not in self.alerts:
            self.alerts.insert(0, alert)
            if len(self.alerts) > 5:
                self.alerts.pop()

    def get_color_code(self, color_name):
        # Basic ANSI colors
        if color_name == "RED":
            return "\033[91m"
        elif color_name == "YELLOW":
            return "\033[93m"
        elif color_name == "GREEN":
            return "\033[92m"
        else:
            return "\033[0m"

    def update(self, simulation_time, sectors, new_alert=None):
        if new_alert:
            self.add_alert(new_alert)

        self.clear_screen()
        RESET = "\033[0m"
        BOLD = "\033[1m"
        
        # Header
        print("="*60)
        print(f"{BOLD}   MG-PRE: Mass Gathering Predictive Risk Engine   {RESET}")
        print("="*60)
        print(f"System Time: {simulation_time}")
        print("-" * 60)
        
        # Sector Table Headers
        print(f"{'Sector Name':<20} | {'Density (p/m^2)':<15} | {'Risk Score':<10} | {'Status':<10}")
        print("-" * 60)

        # Sector Rows
        for sector in sectors:
            risk_score = getattr(sector, 'risk_score', 0)
            status = getattr(sector, 'risk_tier', 'Safe')
            color = getattr(sector, 'risk_color', 'GREEN')
            density = sector.get_density()
            
            color_code = self.get_color_code(color)
            
            # Trend arrow (simplified, assume rising if risk > 0 for demo visual)
            trend = "^" if risk_score > 20 else "-"
            
            row_str = f"{sector.name:<20} | {density:<15.2f} | {risk_score:<10.2f} | {color_code}{status} {trend}{RESET}"
            print(row_str)

        print("-" * 60)
        print("\n" + f"{BOLD}*** ALERT FEED (Live Interventions) ***{RESET}")
        if not self.alerts:
            print("No active interventions.")
        else:
            for i, alert in enumerate(self.alerts):
                # Highlights "ACTION"
                formatted_alert = alert.replace("ACTION:", f"{self.get_color_code('RED')}ACTION:{RESET}")
                print(f"{i+1}. {formatted_alert}")
        
        print("\n" + "="*60)
        print("Press Ctrl+C to stop simulation.")
