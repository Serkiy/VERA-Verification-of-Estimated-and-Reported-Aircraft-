import matplotlib.pyplot as plt
import os
import matplotlib
import math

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

def plot_attack_effect(clean, attacked, ac_ids, out_path):
	os.makedirs(os.path.dirname(out_path), exist_ok = True)
	fig, ax = plt.subplots()
	for ac_id in ac_ids:
		times = []
		deviations = []
		for c, a in zip(clean, attacked):
			if c.ac_id == ac_id:
				assert c.t == a.t
				assert c.ac_id == a.ac_id 
				deviation = math.hypot(a.x - c.x, a.y - c.y)
				times.append(c.t)
				deviations.append(deviation)

		ax.plot(times, deviations, label  = "aircraft " + str(ac_id))
	ax.set_xlabel("time (s)")
	ax.set_ylabel("deviation of reported position (m)")
	ax.set_title("ADS-B deviation caused by attacks")
	ax.legend()
	fig.savefig(out_path)
	plt.close(fig)

