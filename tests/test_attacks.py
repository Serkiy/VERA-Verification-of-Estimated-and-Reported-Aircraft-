import numpy as np
import pytest
from atcint.attacks import apply_attacks, commands_from_config, generate_ghost_reports, offset_xy
from atcint.config import load_config
from atcint.models import AttackCommand, Measurement
from atcint.rng import make_streams
from atcint.sensors import simulate_sensor
from atcint.world import simulate_world

def test_commands_from_config():
	cfg = load_config("configs/baseline.yaml")
	commands = commands_from_config(cfg)
	assert len(commands) == 3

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

	ghost_cfg = cfg["attacks"]["ghost"]
	ghost = commands[2]
	assert ghost.attack == "ghost"
	assert ghost.start_s == ghost_cfg["start_s"]
	assert ghost.duration_s == ghost_cfg["duration_s"]
	assert ghost.ac_id == ghost_cfg["id"]
	# literal values on purpose: they catch a wrong km -> m conversion
	assert ghost.params["start_x_m"] == 30000
	assert ghost.params["start_y_m"] == 30000
	assert ghost.params["speed_mps"] == ghost_cfg["speed_mps"]
	assert ghost.params["heading_deg"] == ghost_cfg["heading_deg"]


def test_ghost_count_must_be_one():
	cfg = load_config("configs/baseline.yaml")
	cfg["attacks"]["ghost"]["count"] = 2
	with pytest.raises(ValueError):
		commands_from_config(cfg)


def adsb_report(t, ac_id=3, source="adsb"):
	return Measurement(t=t, source=source, ac_id=ac_id, x=1000, y=2000)


def test_offset_xy_directions():
	east_x, east_y = offset_xy(90, 3000)
	assert east_x == pytest.approx(3000)
	assert east_y == pytest.approx(0, abs=1e-6)

	north_x, north_y = offset_xy(0, 3000)
	assert north_x == pytest.approx(0, abs=1e-6)
	assert north_y == pytest.approx(3000)


def test_jump_applies_only_inside_the_window():
	jump = AttackCommand("jump", 240, 60, 3, {"offset_m": 3000, "direction_deg": 90})
	reports = [adsb_report(239), adsb_report(240), adsb_report(299), adsb_report(300)]

	result, labels = apply_attacks(reports, [jump])

	assert result[0].x == 1000
	assert result[1].x == pytest.approx(4000)
	assert result[1].y == pytest.approx(2000)
	assert result[2].x == pytest.approx(4000)
	assert result[3].x == 1000
	assert len(labels) == 2
	assert labels[0].t == 240 and labels[1].t == 299
	assert all(label.attack == "jump" and label.ac_id == 3 and label.source == "adsb" for label in labels)


def test_drift_grows_with_time():
	drift = AttackCommand("drift", 360, 180, 7, {"rate_mps": 5, "direction_deg": 90})
	reports = [adsb_report(360, ac_id=7), adsb_report(370, ac_id=7), adsb_report(539, ac_id=7), adsb_report(540, ac_id=7)]

	result, labels = apply_attacks(reports, [drift])

	assert result[0].x == pytest.approx(1000)
	assert result[1].x == pytest.approx(1050)
	assert result[2].x == pytest.approx(1895)
	assert result[3].x == 1000
	assert len(labels) == 3
	assert all(label.attack == "drift" for label in labels)


def test_other_reports_are_untouched():
	jump = AttackCommand("jump", 240, 60, 3, {"offset_m": 3000, "direction_deg": 90})
	other_aircraft = adsb_report(250, ac_id=4)
	radar_of_target = adsb_report(250, ac_id=3, source="radar")

	result, labels = apply_attacks([other_aircraft, radar_of_target], [jump])

	assert result[0].x == 1000
	assert result[1].x == 1000
	assert labels == []


def test_original_list_is_not_modified():
	jump = AttackCommand("jump", 240, 60, 3, {"offset_m": 3000, "direction_deg": 90})
	reports = [adsb_report(250)]

	result, labels = apply_attacks(reports, [jump])

	assert result[0].x == pytest.approx(4000)
	assert reports[0].x == 1000
	assert reports[0].y == 2000


def test_unknown_attack_type_is_rejected():
	unknown = AttackCommand("teleport", 0, 100, 3, {})
	with pytest.raises(ValueError):
		apply_attacks([adsb_report(10)], [unknown])


def test_baseline_attack_label_counts():
	cfg = load_config("configs/baseline.yaml")
	streams = make_streams(5)
	truth = simulate_world(cfg, streams["world"])
	adsb = simulate_sensor(truth, "adsb", cfg["adsb"]["period_s"], cfg["adsb"]["pos_noise_m"], streams["adsb"])
	commands = commands_from_config(cfg)

	attacked, labels = apply_attacks(adsb, commands)

	assert len(attacked) == len(adsb)
	assert sum(1 for label in labels if label.attack == "jump") == 60
	assert sum(1 for label in labels if label.attack == "drift") == 180
	assert len(labels) == 240


def ghost_command(heading_deg=90, speed_mps=100, start_s=120, duration_s=120):
	params = {"start_x_m": 30000, "start_y_m": 30000, "speed_mps": speed_mps, "heading_deg": heading_deg}
	return AttackCommand("ghost", start_s, duration_s, 100, params)


def test_ghost_report_count_and_times():
	reports, labels = generate_ghost_reports(ghost_command(), 1, 0, np.random.default_rng(1))
	assert len(reports) == 120
	assert len(labels) == 120
	assert reports[0].t == 120
	assert reports[-1].t == 239


def test_ghost_moves_along_its_heading():
	reports, labels = generate_ghost_reports(ghost_command(heading_deg=90, speed_mps=100), 1, 0, np.random.default_rng(1))
	assert reports[0].x == pytest.approx(30000)
	assert reports[0].y == pytest.approx(30000)
	assert reports[10].x == pytest.approx(31000)
	assert reports[10].y == pytest.approx(30000, abs=1e-6)


def test_ghost_reports_are_labelled_and_adsb():
	reports, labels = generate_ghost_reports(ghost_command(), 1, 25, np.random.default_rng(1))
	assert all(r.source == "adsb" and r.ac_id == 100 for r in reports)
	assert all(label.attack == "ghost" and label.source == "adsb" and label.ac_id == 100 for label in labels)
	assert [label.t for label in labels] == [r.t for r in reports]


def test_ghost_is_reproducible():
	a, _ = generate_ghost_reports(ghost_command(), 1, 25, np.random.default_rng(5))
	b, _ = generate_ghost_reports(ghost_command(), 1, 25, np.random.default_rng(5))
	assert np.array_equal([r.x for r in a], [r.x for r in b])
	assert np.array_equal([r.y for r in a], [r.y for r in b])


def test_ghost_noise_is_applied():
	reports, _ = generate_ghost_reports(ghost_command(duration_s=3600), 1, 25, np.random.default_rng(2))
	errors_x = [r.x - (30000 + 100 * (r.t - 120)) for r in reports]
	errors_y = [r.y - 30000 for r in reports]
	assert np.mean(errors_x) == pytest.approx(0, abs=2)
	assert np.std(errors_x) == pytest.approx(25, abs=2)
	assert np.std(errors_y) == pytest.approx(25, abs=2)


def test_apply_attacks_ignores_ghost_commands():
	ghost = ghost_command()
	ghost.ac_id = 3  # even if the id matches a real aircraft, apply_attacks must not touch it
	result, labels = apply_attacks([adsb_report(130)], [ghost])
	assert result[0].x == 1000
	assert labels == []
