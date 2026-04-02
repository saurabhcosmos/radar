"""
Manages the Pygame rendering loop and overall simulation state.
"""

import math
import random
import pygame
from config import *
from models import RedUAV

def generate_random_waypoints(num_waypoints):
    """Generates a list of random (x, y, z) tuples for drone navigation."""
    waypoints = []
    for _ in range(num_waypoints):
        wx = random.randint(150, WIDTH - 150)
        wy = random.randint(150, HEIGHT - 150)
        wz = random.randint(150, 450)
        waypoints.append((wx, wy, wz))
    return waypoints


def run_airspace_simulation(mission_waypoints, traffic_drones):
    """
    Initializes and runs the live 2D Pygame simulation loop.
    Returns mission data needed for post-flight analysis.
    """
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Live Airspace Simulation")
    clock = pygame.time.Clock()
    
    font = pygame.font.SysFont("monospace", 14)
    large_font = pygame.font.SysFont("monospace", 24, bold=True)

    red_uav = RedUAV((100, 700, 200), mission_waypoints)
    radar_angle = 0
    start_ticks = pygame.time.get_ticks()
    running = True

    while running:
        # Event Pump
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Time Management
        current_time = (pygame.time.get_ticks() - start_ticks) / 1000.0
        remaining_sec = MAX_TIME_SEC - current_time

        if remaining_sec <= 0 or red_uav.state == "MISSION COMPLETE":
            running = False

        radar_angle += 0.03
        all_active_uavs = traffic_drones + [red_uav]

        # Physics & State Updates
        for guav in traffic_drones:
            guav.update(current_time, all_active_uavs)
        red_uav.update(current_time, traffic_drones)

        # Rendering
        screen.fill(BLACK)
        
        # Draw Radar Overlay
        for r in range(100, 600, 100):
            pygame.draw.circle(screen, DARK_GREEN, CENTER, r, 1)
        end_x = CENTER[0] + 800 * math.cos(radar_angle)
        end_y = CENTER[1] + 800 * math.sin(radar_angle)
        pygame.draw.line(screen, RADAR_GREEN, CENTER, (end_x, end_y), 2)

        # Draw Drones
        for guav in traffic_drones:
            guav.draw(screen, font)
        red_uav.draw(screen, font)

        # Draw HUD
        time_text = large_font.render(f"TIME REMAINING: {int(remaining_sec)}s", True, WHITE)
        state_text = large_font.render(f"RED UAV STATUS: {red_uav.state}", True, red_uav.color)
        screen.blit(time_text, (20, 20))
        screen.blit(state_text, (20, 50))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    
    # Return resulting data
    status = "Conflict Detected" if len(red_uav.conflict_log) > 0 else "Clear"
    return status, red_uav.conflict_log, red_uav, traffic_drones