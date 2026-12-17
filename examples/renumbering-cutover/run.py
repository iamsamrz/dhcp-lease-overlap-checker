"""Run the fictional renumbering and DHCP cutover example."""

import argparse
import csv
from pathlib import Path
import subprocess
import sys


EXAMPLE = Path(__file__).resolve().parent
CHECKER = EXAMPLE.parents[1] / "checker.py"


def run_to_csv(output, args, expected_exit):
    result = subprocess.run([sys.executable, *map(str, args)], capture_output=True)
    if result.returncode != expected_exit:
        reason = result.stderr.decode(errors="replace").strip()
        raise SystemExit(f"{output.name}: expected exit {expected_exit}, got {result.returncode}. {reason}")
    output.write_bytes(result.stdout)
    with output.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("planner", type=Path, help="Path to Network Renumbering Planner's planner.py")
    parser.add_argument("output", type=Path, help="New directory for CSV reports")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)

    rows = run_to_csv(args.output / "renumbering-map.csv", [
        args.planner, EXAMPLE / "sites.csv", EXAMPLE / "assignments.csv",
    ], expected_exit=0)
    expected_map = [("lab-router", "198.51.100.1"), ("lab-switch", "198.51.100.75")]
    if [(r["device"], r["new_ip"]) for r in rows if r["status"] == "ready"] != expected_map:
        raise SystemExit("Renumbering map does not contain the expected ready addresses.")

    assignments = args.output / "proposed-static-ips.csv"
    with assignments.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("kind", "name", "ip"))
        writer.writerows(("static", row["device"], row["new_ip"]) for row in rows)

    for start, name, exit_code, expected in [
        ("198.51.100.50", "dhcp-overlap.csv", 1, [
            ("lab-router", "ok", ""), ("lab-switch", "review", "dynamic_pool_overlap"),
        ]),
        ("198.51.100.100", "dhcp-clean.csv", 0, [
            ("lab-router", "ok", ""), ("lab-switch", "ok", ""),
        ]),
    ]:
        report = run_to_csv(args.output / name, [
            CHECKER, assignments, "--subnet", "198.51.100.0/24",
            "--pool-start", start, "--pool-end", "198.51.100.150",
        ], expected_exit=exit_code)
        if [(r["name"], r["status"], r["issues"]) for r in report] != expected:
            raise SystemExit(f"Unexpected findings in {name}.")
        print(f"{name} verified (DHCP checker exit {exit_code}).")


if __name__ == "__main__":
    main()
