"""
Defines the UAV entities, their flight logic, and their rendering behaviors.
"""

import math
import random
import pygame
import numpy as np
from config import *

class UAV:
    """Base class representing a generic Unmanned Aerial Vehicle."""
    
    def __init__(self, drone_id, x, y, z, color, speed):
        self.id = drone_id
        self.x = x
        self.y = y
        self.z = z
        self.color = color
        self.speed = speed
        self.target_x = x
        self.target_y = y
        self.target_z = z
        self.history = []  # Telemetry log: list of (time, x, y, z)

    def log_telemetry(self, current_time):
        """Records the current position of the UAV for post-flight analysis."""
        self.history.append((current_time, self.x, self.y, self.z))

    def move_towards_target(self):
        """Calculates and updates position to move towards the current target."""
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.hypot(dx, dy)

        # XY Plane movement
        if dist > self.speed:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
        
        # Z Plane (Altitude) movement
        if self.z < self.target_z:
            self.z += min(2, self.target_z - self.z)
        elif self.z > self.target_z:
            self.z -= min(2, self.z - self.target_z)

    def apply_repulsion(self, obstacles):
        """Applies a repulsive force if the UAV gets too close to other obstacles."""
        for obs in obstacles:
            if obs is self: 
                continue
            
            dx = self.x - obs.x
            dy = self.y - obs.y
            dist = math.hypot(dx, dy)
            
            if dist < HARD_LIMIT_XY:
                if dist == 0: 
                    dist = 0.1
                force = (HARD_LIMIT_XY - dist) / HARD_LIMIT_XY
                self.x += (dx / dist) * force * (self.speed * 2.5)
                self.y += (dy / dist) * force * (self.speed * 2.5)

    def draw(self, surface, font):
        """Renders the UAV and its altitude tag on the Pygame surface."""
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 5)
        tag = font.render(f"Z:{int(self.z)}", True, self.color)
        surface.blit(tag, (int(self.x) + 10, int(self.y) - 10))


class RedUAV(UAV):
    """Represents the primary mission drone with waypoint navigation and evasion logic."""
    
    def __init__(self, start_pos, waypoints):
        super().__init__("RED-PRIMARY", start_pos[0], start_pos[1], start_pos[2], RED, speed=2.0)
        self.all_waypoints = waypoints
        self.current_wp_index = 0
        self.state = "CLEARED TO NAVIGATE"
        self._lock_next_waypoint()
        
        # Analytics Tracking
        self.conflict_log = []
        self.currently_evading = set()

    def update(self, current_time, obstacles):
        """Updates navigation state, checks for conflicts, and moves the drone."""
        # 1. Waypoint Navigation
        if self.current_wp_index < len(self.all_waypoints):
            dist_to_wp = math.hypot(self.target_x - self.x, self.target_y - self.y)
            if dist_to_wp < 10:
                self.current_wp_index += 1
                self._lock_next_waypoint()
        else:
            self.state = "MISSION COMPLETE"

        # 2. Deconfliction Detection
        conflict_detected = False
        active_threats = set()

        for obs in obstacles:
            dist_xy = math.hypot(obs.x - self.x, obs.y - self.y)
            dist_z = abs(obs.z - self.z)

            if dist_xy < WARNING_RADIUS_XY and dist_z < CONFLICT_RADIUS_Z:
                conflict_detected = True
                active_threats.add(obs.id)
                
                if obs.id not in self.currently_evading:
                    self.conflict_log.append({
                        "time": current_time,
                        "location": (self.x, self.y, self.z),
                        "offending_drone": obs.id
                    })
        
        self.currently_evading = active_threats

        # 3. Handle Evasion State
        if conflict_detected:
            self.state = "EVADING (CLIMB)"
            self.color = YELLOW 
            self.target_z = self.z + 50 
        else:
            if self.state == "EVADING (CLIMB)":
                self.state = "CLEARED TO NAVIGATE"
                self._lock_next_waypoint() 
            self.color = RED

        self.move_towards_target()
        self.apply_repulsion(obstacles)
        self.log_telemetry(current_time)

    def _lock_next_waypoint(self):
        """Sets the target coordinates to the next waypoint in the queue."""
        if self.current_wp_index < len(self.all_waypoints):
            wp = self.all_waypoints[self.current_wp_index]
            self.target_x, self.target_y, self.target_z = wp

    def draw(self, surface, font):
        """Renders the drone, its path, and its upcoming waypoints."""
        for i in range(self.current_wp_index, len(self.all_waypoints)):
            wp = self.all_waypoints[i]
            pygame.draw.line(surface, CYAN, (wp[0]-6, wp[1]-6), (wp[0]+6, wp[1]+6), 2)
            pygame.draw.line(surface, CYAN, (wp[0]-6, wp[1]+6), (wp[0]+6, wp[1]-6), 2)
            wp_text = font.render(f"WP{i+1}", True, CYAN)
            surface.blit(wp_text, (wp[0] - 10, wp[1] + 10))
        super().draw(surface, font)


class GreenUAV(UAV):
    """Represents background traffic drones traversing the airspace."""
    
    def __init__(self, drone_id, start_pos=None, target_pos=None):
        if not start_pos:
            x, y = random.randint(0, WIDTH), random.choice([0, HEIGHT])
            tx, ty = random.randint(0, WIDTH), HEIGHT - y
            z = random.randint(150, 400)
        else:
            x, y, z = start_pos
            tx, ty, _ = target_pos

        super().__init__(drone_id, x, y, z, GREEN, speed=random.uniform(1.0, 2.0))
        self.target_x = tx
        self.target_y = ty
        self.target_z = z

    def update(self, current_time, all_uavs):
        """Updates position and handles respawning upon reaching destination."""
        self.move_towards_target()
        self.apply_repulsion(all_uavs)
        self.log_telemetry(current_time)
        
        # Respawn if reached target 
        if math.hypot(self.target_x - self.x, self.target_y - self.y) < 5:
            # Break trajectory line for clean matplotlib rendering
            self.history.append((current_time, np.nan, np.nan, np.nan)) 
            
            x, y = random.randint(0, WIDTH), random.choice([0, HEIGHT])
            self.x, self.y = x, y
            self.target_x, self.target_y = random.randint(0, WIDTH), HEIGHT - y
            self.z = random.randint(150, 400)
            self.target_z = self.z