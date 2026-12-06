import numpy as np
from atcint.config import load_config
from atcint.world import simulate_world
from atcint.plots import plot_truth, plot_sensor_errors
from atcint.rng import make_streams
from atcint.sensors import simulate_sensor
from atcint.attacks import apply_attacks, commands_from_config
from atcint.plots import plot_attack_effect



cfg = load_config("configs/baseline.yaml")
streams = make_streams(cfg["seed"])
truth_points = simulate_world(cfg, streams["world"])

radar = simulate_sensor(truth_points, "radar", cfg["radar"]["period_s"], cfg["radar"]["pos_noise_m"], streams["radar"])
adsb = simulate_sensor(truth_points, "adsb", cfg["adsb"]["period_s"], cfg["adsb"]["pos_noise_m"], streams["adsb"])


byaircraft = {}
for point in truth_points:
	if point.ac_id not in byaircraft:
		byaircraft[point.ac_id] = []
	byaircraft[point.ac_id].append(point)

print("-----------comparison for adsb and radar--------------")
print(len(radar))
print(len(adsb))
print(radar[0])
print(adsb[0])
print(byaircraft[0][0])

print(len(byaircraft))
print(len(byaircraft[0]))
print(byaircraft[0][0])
print(byaircraft[0][1])

start_points = []
for point in truth_points:
	if point.t == 0:
		start_points.append(point)

xs = []
ys = []
for point in start_points:
	xs.append(point.x)
	ys.append(point.y)

print("aircraft at t=0:", len(start_points))
print("x min/max (m):", min(xs), max(xs))
print("y min/max (m):", min(ys), max(ys))


plot_truth(truth_points, "results/truth.png")
plot_sensor_errors(truth_points, radar, adsb, "results/sensor_errors.png")


commands = commands_from_config(cfg)
attacked, labels = apply_attacks(adsb, commands)
print(len(labels)) # expect 240
loc = []
for command in commands:
	loc.append(command.ac_id)
plot_attack_effect(adsb, attacked, loc, "results/attack_effect.png")
