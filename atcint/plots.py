import numpy as np
import matplotlib.pyplot as plt
from atcint.config import load_config
from atcint.world import simulate_world
cfg = load_config("configs/baseline.yaml")
rng = np.random.default_rng(1)
truth_points = simulate_world(cfg, rng)

def plot_truth(truth_points, out_path):
	byaircraft = {}
	for point in truth_points:
		if point.ac_id not in byaircraft:
			byaircraft[point.ac_id] = []
		byaircraft[point.ac_id].append(point)
	for points in byaircraft.values():
		xs = []
		ys = []
		for point in points:
			xs.append(point.x)
			ys.append(point.y)
		plt.plot(xs, ys)

	plt.gca().set_aspect("equal")
	plt.xlabel("x (m)")
	plt.ylabel("y (m)")
	plt.title("ATCINT - 12 aircraft, 600 s")
	plt.savefig(out_path)


