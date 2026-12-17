# Changelog

## Unreleased

- Added a runnable cutover example that checks a renumbering plan against two DHCP pools and exports the CSV reports in GitHub Actions.

## [v1.0.0](https://github.com/iamsamrz/dhcp-lease-overlap-checker/releases/tag/v1.0.0)

- Check a proposed IPv4 DHCP pool against static addresses and reservations.
- Report dynamic pool overlaps, duplicate IPs, and addresses outside the subnet or at its unusable endpoints.
- Include a fictional cutover that writes a six-row CSV report with five entries to review.

### Quick example

```sh
python3 checker.py examples/cutover.csv --subnet 192.0.2.0/24 \
  --pool-start 192.0.2.50 --pool-end 192.0.2.150 > cutover-report.csv
```

The example exits with status 1 because the report contains flagged entries.
