"""Check a proposed IPv4 DHCP pool against static IPs and reservations."""

import argparse
import csv
import sys
from collections import Counter
from ipaddress import IPv4Address, IPv4Network
from pathlib import Path


COLUMNS = {"kind", "name", "ip"}


def read_assignments(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if len(header) != len(COLUMNS) or set(header) != COLUMNS:
            raise ValueError(f"{path}: expected columns kind,name,ip")
        assignments = []
        for row in reader:
            try:
                if None in row or None in row.values():
                    raise ValueError("expected three fields")
                kind, name, address = (row[key].strip() for key in ("kind", "name", "ip"))
                if kind not in {"static", "reservation"}:
                    raise ValueError("kind must be static or reservation")
                if not name:
                    raise ValueError("name is required")
                assignments.append((kind, name, IPv4Address(address)))
            except ValueError as error:
                raise ValueError(f"{path}:{reader.line_num}: {error}") from error
    if not assignments:
        raise ValueError(f"{path}: no assignments")
    return assignments


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assignments", type=Path)
    parser.add_argument("--subnet", type=IPv4Network, required=True)
    parser.add_argument("--pool-start", type=IPv4Address, required=True)
    parser.add_argument("--pool-end", type=IPv4Address, required=True)
    args = parser.parse_args(argv)
    subnet, start, end = args.subnet, args.pool_start, args.pool_end
    endpoints = (subnet.network_address, subnet.broadcast_address)
    if subnet.prefixlen > 30 or start > end or any(
        address not in subnet or address in endpoints for address in (start, end)
    ):
        parser.error("pool must be ordered and inside the subnet's usable host range")
    try:
        assignments = read_assignments(args.assignments)
    except (OSError, ValueError, csv.Error) as error:
        print(error, file=sys.stderr)
        return 2

    counts = Counter(address for _, _, address in assignments)
    writer = csv.writer(sys.stdout)
    writer.writerow(("kind", "name", "ip", "status", "issues"))
    blocked = False
    for kind, name, address in assignments:
        issues = []
        if address not in subnet:
            issues.append("outside_subnet")
        elif address in endpoints:
            issues.append("unusable_host_address")
        elif start <= address <= end:
            issues.append("dynamic_pool_overlap")
        if counts[address] > 1:
            issues.append("duplicate_ip")
        if issues:
            blocked = True
        writer.writerow((kind, name, address, "review" if issues else "ok", ";".join(issues)))
    return int(blocked)


if __name__ == "__main__":
    raise SystemExit(main())
