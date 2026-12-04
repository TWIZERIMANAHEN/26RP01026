#!/usr/bin/env bash
set -u

echo "=== Identity ==="
whoami
hostname

echo "=== Addresses and routes ==="
ip -brief address
ip route

echo "=== Listening TCP/UDP ports ==="
ss -tuln

echo "=== Local application health check ==="
if curl -fsS http://127.0.0.1:5000/health; then
  echo
else
  echo "CampusHelp is not responding on port 5000 yet."
fi
