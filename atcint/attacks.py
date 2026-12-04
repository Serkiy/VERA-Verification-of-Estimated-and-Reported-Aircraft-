from atcint.models import AttackCommand


def commands_from_config(cfg):
	attacks_cfg = cfg["attacks"]
	commands = []
	jump_cfg = attacks_cfg["jump"]
	jump_command = AttackCommand(attack = "jump", start_s = jump_cfg["start_s"], duration_s = jump_cfg["duration_s"], ac_id = jump_cfg["aircraft"], params = {"offset_m": jump_cfg["offset_m"], "direction_deg": jump_cfg["direction_deg"]})
	commands.append(jump_command)
	drift_cfg = attacks_cfg["drift"]
	drift_command = AttackCommand(attack = "drift", start_s = drift_cfg["start_s"], duration_s = drift_cfg["duration_s"], ac_id = drift_cfg["aircraft"], params = {"rate_mps": drift_cfg["rate_mps"], "direction_deg": drift_cfg["direction_deg"]})
	commands.append(drift_command)

	return commands
