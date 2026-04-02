"""
Handles the generation of 3D post-flight telemetry reports using Matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

def generate_post_flight_report(status, conflicts, red_uav, traffic_drones, scenario_name):
    """
    Prints a console summary and generates a 3D plot of the flight paths.
    """
    print(f"\n{'='*40}")
    print(f" POST-FLIGHT REPORT: {scenario_name}")
    print(f"{'='*40}")
    print(f"Mission Status: {status}")
    
    if conflicts:
        print("\n[!] CONFLICTS DETECTED:")
        for i, c in enumerate(conflicts):
            print(f"  Event {i+1}:")
            print(f"    - Time: {c['time']:.1f} seconds into flight")
            print(f"    - Location (X,Y,Z): ({int(c['location'][0])}, {int(c['location'][1])}, {int(c['location'][2])})")
            print(f"    - Offending Drone: {c['offending_drone']}")
    else:
        print("\n[✓] Mission completed with zero airspace incursions.")

    # --- Matplotlib Visualization ---
    fig = plt.figure(figsize=(10, 8), dpi=100) 
    ax = fig.add_subplot(111, projection='3d')
    ax.set_title(f"Telemetry Replay: {scenario_name}", fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('X Coordinate', fontweight='bold')
    ax.set_ylabel('Y Coordinate', fontweight='bold')
    ax.set_zlabel('Altitude (Z)', fontweight='bold')
    
    # 1. Plot Red UAV Path
    if red_uav.history:
        _, rx, ry, rz = zip(*red_uav.history)
        ax.plot(rx, ry, rz, color='red', linewidth=3, label='Red UAV Trajectory')
        
        wx, wy, wz = zip(*red_uav.all_waypoints)
        ax.scatter(wx, wy, wz, color='cyan', s=100, marker='X', label='Assigned Waypoints')

    # 2. Plot Traffic Paths
    for drone in traffic_drones:
        if drone.history:
            _, dx, dy, dz = zip(*drone.history)
            ax.plot(dx, dy, dz, color='green', linewidth=1.5, linestyle='--', alpha=0.6)
            
            valid_x = [x for x in dx if not np.isnan(x)]
            valid_y = [y for y in dy if not np.isnan(y)]
            valid_z = [z for z in dz if not np.isnan(z)]
            
            if valid_x:
                ax.text(valid_x[-1], valid_y[-1], valid_z[-1], f" {drone.id}", color='green', fontsize=9, 
                        bbox=dict(facecolor='white', alpha=0.6, edgecolor='none', pad=1))

    # 3. Highlight Conflict Zones
    if conflicts:
        unique_conflicts = {}
        for c in conflicts:
            if c['offending_drone'] not in unique_conflicts:
                unique_conflicts[c['offending_drone']] = c

        for c in unique_conflicts.values():
            cx, cy, cz = c['location']
            ax.scatter(cx, cy, cz, color='orange', s=500, alpha=0.5, label='Conflict Event')
            ax.text(cx, cy, cz + 30, f"⚠️ vs {c['offending_drone']}", color='black', weight='bold', 
                    fontsize=9, bbox=dict(facecolor='yellow', alpha=0.8, edgecolor='black', boxstyle='round,pad=0.3'))

    # Clean up legend
    handles, labels = ax.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    ax.legend(by_label.values(), by_label.keys(), loc='upper left', framealpha=0.9)
    
    plt.tight_layout()
    plt.show()