import numpy as np
from atcint.config import load_config
from atcint.world import simulate_world
import pytest
from atcint.world import heading_to_velocity, create_aircraft

def test_seed_output_dtsm():
	cfg = load_config("configs/baseline.yaml")
	rng1 = np.random.default_rng(1)
	rng2 = np.random.default_rng(1)
	result1 = simulate_world(cfg, rng1)
	result2 = simulate_world(cfg, rng1) 
	assert result1 == result2

def test_head_to_velo():
	speed = 200

	vx, vy = heading_to_velocity(0, speed)
	assert vx == pytest.approx(0)
	assert vy == pytest.approx(speed)

	vx, vy = heading_to_velocity(90, speed)
	assert vx == pytest.approx(speed)
	assert vy == pytest.approx(0)

	vx, vy = heading_to_velocity(180, speed)
	assert vx == pytest.approx(0)
	assert vy == pytest.approx(-speed)

	vx, vy = heading_to_velocity(270, speed)
	assert vx == pytest.approx(-speed)
	assert vy == pytest.approx(0)

def test_aircraft_spawn_inside_sector():
	cfg = load_config("configs/baseline.yaml")
	rng = np.random.default_rng(3)
	sector_m = cfg["sector_km"] * 1000

	for ac_id in range(cfg["n_aircraft"]):
		aircraft = create_aircraft(ac_id, cfg, rng)
		assert 0 <= aircraft.x <= sector_m
		assert 0 <= aircraft.y <= sector_m
