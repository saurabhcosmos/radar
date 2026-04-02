"""
Entry point for the UAV Simulation system.
"""

from models import GreenUAV
from simulation import generate_random_waypoints, run_airspace_simulation
from reporting import generate_post_flight_report

if __name__ == "__main__":
    # 1. Setup Mission Data
    print("Generating mission parameters...")
    mission_wps = generate_random_waypoints(5)
    
    # 2. Instantiate Traffic
    traffic = [GreenUAV(f"GRN-{i+1}") for i in range(5)]

    print("Starting Live Pygame Simulation...")
    print("Close the window or wait for the mission to complete to view analytics.")
    
    # 3. Run Simulation
    status, conflicts, final_red, final_traffic = run_airspace_simulation(mission_wps, traffic)
    
    # 4. Generate Reports
    generate_post_flight_report(
        status=status,
        conflicts=conflicts,
        red_uav=final_red,
        traffic_drones=final_traffic,
        scenario_name="Randomized Flight Path Scenario"
    )