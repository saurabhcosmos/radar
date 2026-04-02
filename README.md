# UAV Airspace Simulation

A Python-based, live simulation of Unmanned Aerial Vehicle (UAV) airspace traffic. This project features real-time 2D rendering, autonomous conflict detection and evasion, and post-flight 3D telemetry analytics.

## Features

* **Real-Time 2D Simulation:** Built with Pygame, featuring a radar-style UI to track drone movements live.
* **Autonomous Navigation:** The primary "Red" UAV follows a series of assigned waypoints.
* **Dynamic Traffic:** Background "Green" traffic drones traverse the airspace and respawn upon reaching their destinations.
* **Conflict Detection & Resolution:** The primary UAV detects incursions based on defined XYZ thresholds, logs the event, and executes a climb maneuver to evade.
* **Post-Flight 3D Analytics:** Automatically generates an interactive 3D Matplotlib plot showing drone trajectories, assigned waypoints, and highlighted conflict zones after the simulation ends.
* **Modular Architecture:** Clean, object-oriented design split across multiple files for easy maintenance and expansion.

## Project Structure

The codebase is divided into five distinct modules:

* `main.py`: The entry point. It sets up the simulation parameters, initializes the drones, and triggers both the live simulation and the post-flight report.
* `config.py`: Stores all global constants, including simulation rules (max time, conflict radii) and the color palette.
* `models.py`: Contains the object-oriented logic for the drones (`UAV` base class, `RedUAV` for the primary mission drone, and `GreenUAV` for background traffic).
* `simulation.py`: Handles the Pygame rendering loop, HUD updates, and overall simulation state.
* `reporting.py`: Manages the generation of the Matplotlib 3D post-flight telemetry report.

## Requirements

This project requires Python 3.x and the following libraries:

* `pygame`
* `matplotlib`
* `numpy`

You can install the necessary dependencies using pip:

```bash
pip install pygame matplotlib numpy
