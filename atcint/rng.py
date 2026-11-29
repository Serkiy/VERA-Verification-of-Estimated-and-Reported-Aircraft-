import numpy as np

# Order is fixed and new names go ONLY at the end of the list
STREAM_NAMES = ("world", "radar", "adsb", "attacks", "ml")


def make_streams(seed):
	root = np.random.SeedSequence(seed)
	children = root.spawn(len(STREAM_NAMES))

	streams = {}
	for name, child in zip(STREAM_NAMES, children):
		streams[name] = np.random.default_rng(child)

	return streams
	## Each component draws only from its own stream