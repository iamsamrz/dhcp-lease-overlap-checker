# DHCP Lease Overlap Checker

[![Tests](https://github.com/iamsamrz/dhcp-lease-overlap-checker/actions/workflows/tests.yml/badge.svg?branch=main&event=push)](https://github.com/iamsamrz/dhcp-lease-overlap-checker/actions/workflows/tests.yml) [![Latest release](https://img.shields.io/github/v/release/iamsamrz/dhcp-lease-overlap-checker?label=release)](https://github.com/iamsamrz/dhcp-lease-overlap-checker/releases/latest) [![MIT license](https://img.shields.io/github/license/iamsamrz/dhcp-lease-overlap-checker)](LICENSE) [![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)](#quick-start) [![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fiamsamrz%2Fdhcp-lease-overlap-checker%2Fcoverage-badge%2Fcoverage-badge.json)](https://github.com/iamsamrz/dhcp-lease-overlap-checker/actions/workflows/tests.yml)

Check an IPv4 DHCP pool before a cutover. The CLI reports static IPs and reservations inside the proposed dynamic range, duplicate IPs, and addresses outside the scope. It reads local files and writes a CSV report to stdout.

See [CONTRIBUTING.md](CONTRIBUTING.md) for local tests and pull request requirements, and [CHANGELOG.md](CHANGELOG.md) for release history.

## Quick start

Requires Python 3.9 or later. No third-party dependencies.

```sh
python3 checker.py examples/cutover.csv --subnet 192.0.2.0/24 \
  --pool-start 192.0.2.50 --pool-end 192.0.2.150 > cutover-report.csv
```

The fictional sample flags the switch at `192.0.2.75` and the reservation at the inclusive pool boundary `192.0.2.150`. It also flags both reservations for `192.0.2.40` and an address from another subnet. The report contains all six rows and the command exits with status 1 because five need review.

## Try a renumbering cutover

This example first maps a fictional router and switch into `198.51.100.0/24` with the [Network Renumbering Planner v1.0.0](https://github.com/iamsamrz/network-renumbering-planner/releases/tag/v1.0.0), then checks the mapped addresses against two proposed DHCP pools.

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/iamsamrz/network-renumbering-planner.git
python3 examples/renumbering-cutover/run.py network-renumbering-planner/planner.py cutover-reports
```

With a pool starting at `198.51.100.50`, the checker flags the switch at `198.51.100.75` and exits `1`. Starting the pool at `198.51.100.100` clears the overlap and the checker exits `0`. Both pools end at `198.51.100.150`. The example verifies both outcomes and writes the original map, the proposed static IPs, and both DHCP reports to a new directory. [The Cutover example workflow](https://github.com/iamsamrz/dhcp-lease-overlap-checker/actions/workflows/cutover.yml) uploads those four CSVs as a run artifact.

## Input and scope

Use a UTF-8 CSV with headers `kind,name,ip`. Set `kind` to `static` or `reservation`. Supply one subnet and one inclusive range per run. The range represents addresses you intend to make available for dynamic allocation. A reservation inside that range is flagged for review. Check your DHCP server's reservation and exclusion behavior before applying a change.

The checker compares only supplied addresses. It does not query active leases or configure a DHCP server.

## Exit codes

- **0** All entries passed.
- **1** The report was written and at least one entry needs review.
- **2** The arguments or input were invalid.

Run the tests with `python3 -m unittest discover -s tests -v`.
