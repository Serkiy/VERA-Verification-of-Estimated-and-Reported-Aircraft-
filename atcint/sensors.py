from atcint.models import Measurement

def simulate_sensor(truth_points, source, period_s, noise_m, rng):
	measurements = []
	for point in truth_points:
		if point.t % period_s == 0:
			noisy_x = point.x + rng.normal(0, noise_m)
			noisy_y = point.y + rng.normal(0, noise_m)
			measurement = Measurement(t=point.t, source=source, ac_id=point.ac_id, x=noisy_x, y=noisy_y)
			measurements.append(measurement)
	return measurements


