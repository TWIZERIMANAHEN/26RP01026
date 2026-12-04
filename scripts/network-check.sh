#!/usr/bin/env bash
set -euo pipefail

echo "=== Identity ==="
whoami
hostname

echo "=== Addresses and routes ==="
hostname -I
ip -brief address
ip route

echo "=== Listening TCP ports ==="
ss -ltn

echo "=== Local application health check ==="
curl --fail --silent --show-error --max-time 3 http://127.0.0.1:5002/health
echo
