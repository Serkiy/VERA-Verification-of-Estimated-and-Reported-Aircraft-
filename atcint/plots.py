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

def plot_sensor_errors(truth_points, radar, adsb, out_path):

	truth_lookup = {}
	for p in truth_points:
		truth_lookup[(p.t, p.ac_id)] = p
	
	radar_ex = []
	radar_ey = []

	for m in radar:
		p = truth_lookup[(m.t, m.ac_id)]
		radar_ex.append(m.x-p.x)
		radar_ey.append(m.y-p.y)
	
	adsb_ex = []
	adsb_ey = []

	for m in adsb:
		p = truth_lookup[(m.t, m.ac_id)]
		adsb_ex.append(m.x-p.x)
		adsb_ey.append(m.y-p.y)
	
	os.makedirs(os.path.dirname(out_path), exist_ok = True)
	fig, ax = plt.subplots()
	ax.scatter(radar_ex, radar_ey, s=4, alpha = 0.4, label = "radar")
	ax.scatter(adsb_ex, adsb_ey, s=4, alpha = 0.4, label = "ADS-B")
	ax.set_aspect("equal")
	ax.set_xlabel("x error (m)")
	ax.set_ylabel("y error (m)")
	ax.set_title("Sensor errors (reported minus true position)")
	ax.legend()
	fig.savefig(out_path)
	plt.close(fig)
