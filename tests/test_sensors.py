import numpy as np
from atcint.config import load_config
from atcint.world import simulate_world
from atcint.rng import make_streams
from atcint.sensors import simulate_sensor

def make_truth(cfg, streams):
	return simulate_world(cfg, streams["world"])

def test_report_count():
	cfg = load_config("configs/baseline.yaml")
	streams = make_streams(5)
	truth = make_truth(cfg, streams)

	radar = simulate_sensor(truth, "radar", cfg["radar"]["period_s"], cfg["radar"]["pos_noise_m"], streams["radar"])
	adsb = simulate_sensor(truth, "adsb", cfg["adsb"]["period_s"], cfg["adsb"]["pos_noise_m"], streams["adsb"])

	expected_radar = cfg["n_aircraft"] * (cfg["duration_s"] // cfg["radar"]["period_s"] + 1)
	expected_adsb = cfg["n_aircraft"] * (cfg["duration_s"] // cfg["adsb"]["period_s"] + 1)

	assert len(radar) == expected_radar
	assert len(adsb) == expected_adsb


def test_adsb_noise_level():
	cfg = load_config("configs/baseline.yaml")
	streams = make_streams(5)
	truth = make_truth(cfg, streams)

	adsb = simulate_sensor(truth, "adsb", cfg["adsb"]["period_s"], cfg["adsb"]["pos_noise_m"], streams["adsb"])

	errors_x = []
	errors_y = []

	for p, m in zip(truth, adsb):
		assert m.t == p.t and m.ac_id == p.ac_id
		errors_x.append(m.x - p.x)
		errors_y.append(m.y - p.y)

	mean_x = np.mean(errors_x)
	std_x = np.std(errors_x)

	mean_y = np.mean(errors_y)
	std_y = np.std(errors_y)

	assert abs(mean_x) < 2
	assert abs(mean_y) < 2

	assert abs(std_x - cfg["adsb"]["pos_noise_m"]) < 2
	assert abs(std_y - cfg["adsb"]["pos_noise_m"]) < 2



def test_same_seed_measurements():
	cfg = load_config("configs/baseline.yaml")
	streams = make_streams(5)
	truth = make_truth(cfg, streams)

	fresh = make_streams(5)
	adsb_1 = simulate_sensor(truth, "adsb", cfg["adsb"]["period_s"], cfg["adsb"]["pos_noise_m"], fresh["adsb"])

	fresh2 = make_streams(5)
	adsb_2 = simulate_sensor(truth, "adsb", cfg["adsb"]["period_s"], cfg["adsb"]["pos_noise_m"], fresh2["adsb"])

	assert adsb_1 == adsb_2

def test_sensors_independency():
	cfg = load_config("configs/baseline.yaml")
	streams = make_streams(5)
	truth = make_truth(cfg, streams)

	streams_1 = make_streams(5)
	radar_1 = simulate_sensor(truth, "radar", cfg["radar"]["period_s"], cfg["radar"]["pos_noise_m"], streams_1["radar"])
	streams_2 = make_streams(5)
	adsb = simulate_sensor(truth, "adsb", cfg["adsb"]["period_s"], cfg["adsb"]["pos_noise_m"], streams_2["adsb"])
	radar_2 = simulate_sensor(truth, "radar", cfg["radar"]["period_s"], cfg["radar"]["pos_noise_m"], streams_2["radar"])
	
	
	assert radar_1 == radar_2












	