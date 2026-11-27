import matplotlib.pyplot as plt
import os
def plot_truth(truth_points, out_path):
	os.makedirs(os.path.dirname(out_path), exist_ok = True)
	fig, ax = plt.subplots()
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
		ax.plot(xs, ys)

	ax.set_aspect("equal")
	ax.set_xlabel("x (m)")
	ax.set_ylabel("y (m)")
	ax.set_title("ATCINT - 12 aircraft, 600 s")
	fig.savefig(out_path)
	plt.close(fig)




