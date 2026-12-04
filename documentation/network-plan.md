# CampusHelp Network Plan

## Addressing and traffic

Ubuntu runs in WSL 2. Its address is assigned dynamically by the WSL virtual
network; I do not hard-code it because WSL manages the interface and gateway.
The values below are the values observed during this run and may change after
WSL restarts.

| Component | Observed / planned value | Purpose |
|---|---|---|
| Linux hostname | `HENRIETTE` | WSL host identity |
| Ubuntu interface | `eth0`, `192.168.18.42/20` | WSL virtual network |
| Default gateway | `192.168.16.1` | WSL outbound route |
| Linux systemd service | `127.0.0.1:5002/TCP` | Loopback-only local validation |
| Existing Docker service | `0.0.0.0:5000/TCP` | Existing user container; left running |
| CAT 1 Docker deployment | `127.0.0.1:5001 -> container:5000/TCP` | Isolated local validation |
| Kubernetes Service | `port 5000 -> targetPort 5000/TCP` | Cluster-internal application traffic |
| Kubernetes NodePort | `30080/TCP` | Local-cluster access |

## Network path

```text
Browser / curl
  ├─ 127.0.0.1:5001 -> Docker published port -> campushelp:5000
  ├─ 127.0.0.1:5002 -> systemd-managed Flask service
  └─ 127.0.0.1:30080 -> Kubernetes NodePort -> Service:5000 -> Pod:5000

WSL 2 Ubuntu: eth0 192.168.18.42/20 -> gateway 192.168.16.1
```

The application deployment uses loopback-only host publishing so the test
container is not exposed to the LAN. UFW was active with a default-deny
incoming policy and existing SSH/port-5000 allow rules; I inspected but did
not modify those pre-existing rules.

## Verification commands

```bash
hostname
hostname -I
ip -brief address
ip route
ping -c 3 -W 2 192.168.16.1
ss -ltn
curl --fail --silent --show-error http://127.0.0.1:5002/health
```
