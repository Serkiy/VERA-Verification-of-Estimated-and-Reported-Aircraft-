from atcint.models import AttackCommand, Label, Measurement
from atcint.world import heading_to_velocity


def commands_from_config(cfg):
	attacks_cfg = cfg["attacks"]
	commands = []
	jump_cfg = attacks_cfg["jump"]
	jump_command = AttackCommand(attack = "jump", start_s = jump_cfg["start_s"], duration_s = jump_cfg["duration_s"], ac_id = jump_cfg["aircraft"], params = {"offset_m": jump_cfg["offset_m"], "direction_deg": jump_cfg["direction_deg"]})
	commands.append(jump_command)
	drift_cfg = attacks_cfg["drift"]
	drift_command = AttackCommand(attack = "drift", start_s = drift_cfg["start_s"], duration_s = drift_cfg["duration_s"], ac_id = drift_cfg["aircraft"], params = {"rate_mps": drift_cfg["rate_mps"], "direction_deg": drift_cfg["direction_deg"]})
	commands.append(drift_command)

	ghost_cfg = attacks_cfg["ghost"]
	if ghost_cfg["count"] != 1: raise ValueError("Ghost config count unexpected")
	ghost_command = AttackCommand (
		attack = "ghost",
		start_s = ghost_cfg["start_s"],
		duration_s = ghost_cfg["duration_s"],
		ac_id = ghost_cfg["id"],
		params = {"start_x_m": ghost_cfg["start_km"][0] * 1000, "start_y_m": ghost_cfg["start_km"][1] * 1000, "speed_mps": ghost_cfg["speed_mps"], "heading_deg": ghost_cfg["heading_deg"]}
	)
	commands.append(ghost_command)
	return commands


def offset_xy(direction_deg, distance_m):
	"""Turn a direction (0 = north, 90 = east) and a distance into x and y shifts.

	heading_to_velocity(heading, speed) returns speed * sin(heading) and
	speed * cos(heading), which is exactly the x and y shift of a displacement
	of that length in that direction.
	"""
	return heading_to_velocity(direction_deg, distance_m)


def apply_attacks(measurements, commands):
	"""Apply jump and drift commands to the ADS-B reports.

	Returns (new_reports, labels). The input reports are never modified.
	Only attacked reports get a label; a report with no label is clean.
	If several commands are active on one aircraft, the first one wins.
	"""
	result = []
	labels = []
	for m in measurements:
		if m.source != "adsb":
			result.append(m)
			continue

		active = None
		for command in commands:
			if command.attack == "ghost":
				continue  # ghosts create their own reports (generate_ghost_reports)
			if command.ac_id == m.ac_id and command.start_s <= m.t < command.start_s + command.duration_s:
				active = command
				break

		if active is None:
			result.append(m)
			continue

		if active.attack == "jump":
			distance = active.params["offset_m"]
		elif active.attack == "drift":
			distance = active.params["rate_mps"] * (m.t - active.start_s)
		else:
			raise ValueError("unknown attack type: " + active.attack)

		dx, dy = offset_xy(active.params["direction_deg"], distance)
		result.append(Measurement(t=m.t, source=m.source, ac_id=m.ac_id, x=m.x + dx, y=m.y + dy))
		labels.append(Label(t=m.t, source=m.source, ac_id=m.ac_id, attack=active.attack))

	return result, labels


def generate_ghost_reports(command, period_s, noise_m, rng):
	"""Create the fake ADS-B reports of a ghost aircraft.

	A ghost has no truth point and no radar echo, so its reports are built
	from nothing: a straight flight from the start point at constant speed,
	with the same noise level and period as real ADS-B.
	Returns (reports, labels). Window is half-open: start_s <= t < start_s + duration_s.
	"""
	start_x = command.params["start_x_m"]
	start_y = command.params["start_y_m"]
	vx, vy = heading_to_velocity(command.params["heading_deg"], command.params["speed_mps"])
	end_s = command.start_s + command.duration_s

	reports = []
	labels = []
	t = command.start_s
	while t < end_s:
		elapsed = t - command.start_s
		x = start_x + vx * elapsed + rng.normal(0, noise_m)
		y = start_y + vy * elapsed + rng.normal(0, noise_m)
		reports.append(Measurement(t=t, source="adsb", ac_id=command.ac_id, x=x, y=y))
		labels.append(Label(t=t, source="adsb", ac_id=command.ac_id, attack="ghost"))
		t += period_s
	return reports, labels
