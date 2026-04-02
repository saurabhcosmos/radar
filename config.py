"""
Configuration parameters and constants for the UAV Airspace Simulation.
"""

# --- Screen & Grid Configuration ---
WIDTH = 800
HEIGHT = 800
CENTER = (WIDTH // 2, HEIGHT // 2)

# --- Simulation Physics & Rules ---
MAX_TIME_SEC = 90          # Maximum duration of the simulation
WARNING_RADIUS_XY = 80     # Radius to trigger evasion logic
HARD_LIMIT_XY = 40         # Minimum distance before repulsion force is applied
CONFLICT_RADIUS_Z = 100    # Vertical distance threshold for conflicts

# --- Color Palette (RGB) ---
BLACK = (0, 0, 0)
RADAR_GREEN = (0, 200, 0)
DARK_GREEN = (0, 50, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)