import numpy as np
from atcint.config import load_config
from atcint.world import simulate_world
from atcint.plots import plot_truth
from atcint.rng import make_streams

cfg = load_config("configs/baseline.yaml")
streams = make_streams(cfg["seed"])
truth_points = simulate_world(cfg, streams["world"])

byaircraft = {}
for point in truth_points:
	if point.ac_id not in byaircraft:
		byaircraft[point.ac_id] = []
	byaircraft[point.ac_id].append(point)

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

