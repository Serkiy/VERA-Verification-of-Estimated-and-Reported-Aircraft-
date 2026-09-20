from atcint.config import load_config


def test_baseline_config_loads():
	cfg = load_config("configs/baseline.yaml")
	assert cfg["n_aircraft"] == 12
	assert cfg["radar"]["period_s"] == 5