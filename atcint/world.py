# This is the "truth generator". It turns the config seed into the exact positions and velocities of all the aircraft in the simulation. 
# It is a deterministic function, so the same seed will always produce the same world.
#Everything after it (sensors, trackers etc) depend on it and nothing in it depends on them. It knows nothing about them. 

from dataclasses import dataclass

from atcint.models import TruthPoint

@dataclass
class AircraftState:
	ac_id: int
	x: float
	y: float
	speed: float
	heading: float
	turn_remaining: float
	turn_dir: int	

def heading_to_velocity(heading: float, speed: float) -> tuple[float, float]:
	"""Convert heading and speed to x and y velocity components."""
	import math
	rad = math.radians(heading)
	vx = speed * math.sin(rad)
	vy = speed * math.cos(rad)
	return vx, vy

def create_aircraft(ac_id: int, config, rng) -> AircraftState:
	"""Create an AircraftState instance."""
	
	sector_m = config['sector_km'] * 1000
	x =  rng.uniform(0, sector_m)
	y =  rng.uniform(0, sector_m)
	speed = rng.uniform(config['speed_mps'][0], config['speed_mps'][1])
	heading = rng.uniform(0, 360)

	return AircraftState( ac_id=ac_id, x=x, y=y, speed=speed, heading=heading, turn_remaining=0.0, turn_dir=0)

def update_heading(state: AircraftState, config, rng):
	"""Update the heading of an aircraft based on its turn state."""
	if state.turn_remaining > 0:
		step = min(config['turn_rate_deg_s'], state.turn_remaining)
		state.heading = (state.heading + step * state.turn_dir) % 360
		state.turn_remaining -= step
	else:
		prob_per_second = config['heading_change_prob_per_min'] / 60
		if rng.random() < prob_per_second:
			state.turn_dir = rng.choice([-1, 1])
			state.turn_remaining = rng.uniform(config['min_turn_deg'], config['max_turn_deg'])

def step_aircraft(state: AircraftState, t: float, config, rng):
	"""Update the position and heading of an aircraft for one time step."""
	update_heading(state, config, rng)
	vx, vy = heading_to_velocity(state.heading, state.speed)
	point = TruthPoint(t=t, ac_id=state.ac_id, x=state.x, y=state.y, vx=vx, vy=vy)
	state.x += vx * config['dt_s']
	state.y += vy * config['dt_s']
	return point

def simulate_world(config, rng):
	"""Simulate the world based on the configuration and random number generator."""
	aircraft_list = []
	truth_points = []


	for ac_id in range(config['n_aircraft']):
		aircraft = create_aircraft(ac_id, config, rng)
		aircraft_list.append(aircraft)


	for t in range(0, config['duration_s'] + 1):
			for aircraft in aircraft_list:
				point = step_aircraft(aircraft, t, config, rng)
				truth_points.append(point)
	
	return truth_points




