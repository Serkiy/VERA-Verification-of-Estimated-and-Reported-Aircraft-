import argparse

from atcint.config import load_config


def run_demo(config_path):
	cfg = load_config(config_path)
	print("atcint demo: config loaded, seed =", cfg["seed"])
	print("pipeline not built yet")


def main():
	parser = argparse.ArgumentParser(prog="atcint")
	sub = parser.add_subparsers(dest="command", required=True)
	demo = sub.add_parser("demo", help="run the full demo")
	demo.add_argument("--config", default="configs/baseline.yaml")
	args = parser.parse_args()
	if args.command == "demo":
		run_demo(args.config)