import numpy as np
from atcint.rng import make_streams, STREAM_NAMES

def test_same_seed_same_streams():
	a = make_streams(5)
	b = make_streams(5)

	for name in STREAM_NAMES:
		assert np.array_equal(a[name].random(5), b[name].random(5))


def test_different_seeds_differ():
	a = make_streams(5)["world"].random(5)
	b = make_streams(6)["world"].random(5)

	assert not np.array_equal(a, b)

def test_streams_differ_from_each_other():
	a = make_streams(5)
	assert not np.array_equal(a["world"].random(5), a["radar"].random(5))

def test_one_stream_does_not_affect_another():
	a = make_streams(5)
	b = make_streams(5)

	a["radar"].random(100)

	assert np.array_equal(a["world"].random(5), b["world"].random(5))
