
class Sector:
    """
    Represents a physical sector in the crowd simulation.
    """
    def __init__(self, sector_id, name, total_area, max_capacity=None, inflow_rate=0.0, outflow_rate=0.0, lat=0.0, lon=0.0):
        """
        initializes the sector.
        
        Args:
            sector_id (str): Unique identifier for the sector.
            name (str): Name of the sector.
            total_area (float): Total area in square meters.
            max_capacity (int): Maximum capacity (default calculates based on 4 persons/m^2).
            inflow_rate (float): People entering per minute.
            outflow_rate (float): People exiting per minute.
            lat (float): Latitude coordinate.
            lon (float): Longitude coordinate.
        """
        self.sector_id = sector_id
        self.name = name
        self.total_area = total_area
        # If max_capacity is not provided, calculate based on safety standard of 4 persons/m^2
        if max_capacity is None:
            self.max_capacity = int(total_area * 4)
        else:
            self.max_capacity = max_capacity
        
        self.current_population = 0
        self.inflow_rate = inflow_rate
        self.outflow_rate = outflow_rate
        self.lat = lat
        self.lon = lon

    def update_population(self, change):
        """
        Updates the population of the sector.
        Args:
            change (int): The number of people to add (positive) or remove (negative).
        """
        self.current_population += change
        if self.current_population < 0:
            self.current_population = 0

    def get_density(self):
        """
        Calculates the current population density.

        Returns:
            float: Current density (persons/m^2).
        """
        if self.total_area == 0:
            return 0.0
        return self.current_population / self.total_area

    def __str__(self):
        return (f"Sector(ID: {self.sector_id}, Name: {self.name}, Area: {self.total_area} m^2, "
                f"Capacity: {self.max_capacity}, Population: {self.current_population}, "
                f"Density: {self.get_density():.2f} p/m^2)")
