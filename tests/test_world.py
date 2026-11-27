import numpy as np
from atcint.config import load_config
from atcint.world import simulate_world
import pytest
from atcint.world import heading_to_velocity, create_aircraft

def test_same_seed_gives_same_world():
	cfg = load_config("configs/baseline.yaml")
	rng_a = np.random.default_rng(2)
	rng_b = np.random.default_rng(2)
	result_a = simulate_world(cfg, rng_a)
	result_b = simulate_world(cfg, rng_b)
	assert result_a == result_b

def test_different_seeds_give_different_worlds():
	cfg = load_config("configs/baseline.yaml")
	result_a = simulate_world(cfg, np.random.default_rng(2))
	result_b = simulate_world(cfg, np.random.default_rng(3))
	assert result_a != result_b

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
