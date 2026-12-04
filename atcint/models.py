from dataclasses import dataclass


@dataclass
class TruthPoint:
	t: float
	ac_id: int
	x: float
	y: float
	vx: float
	vy: float


@dataclass
class Measurement:
	t: float
	source: str      # "radar" or "adsb"
	ac_id: int
	x: float
	y: float


@dataclass
class Label:
	t: float
	source: str
	ac_id: int
	attack: str      # "none", "ghost", "jump", "drift"


@dataclass
class AttackCommand:
	attack: str
	start_s: float
	duration_s: float
	ac_id: int
	params: dict
	
