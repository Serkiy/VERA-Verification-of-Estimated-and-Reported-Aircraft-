from atcint.attacks import commands_from_config
from atcint.config import load_config

def test_commands_from_config():
	cfg = load_config("configs/baseline.yaml")
	commands = commands_from_config(cfg)
	assert len(commands) == 2

	jump_cfg = cfg["attacks"]["jump"]
	jump = commands[0]
	assert jump.attack == "jump"
	assert jump.start_s == jump_cfg["start_s"]
	assert jump.duration_s == jump_cfg["duration_s"]
	assert jump.ac_id == jump_cfg["aircraft"]
	assert jump.params == {"offset_m": jump_cfg["offset_m"], "direction_deg": jump_cfg["direction_deg"]}

	drift_cfg = cfg["attacks"]["drift"]
	drift = commands[1]
	assert drift.attack == "drift"
	assert drift.start_s == drift_cfg["start_s"]
	assert drift.duration_s == drift_cfg["duration_s"]
	assert drift.ac_id == drift_cfg["aircraft"]
	assert drift.params == {"rate_mps": drift_cfg["rate_mps"], "direction_deg": drift_cfg["direction_deg"]}
