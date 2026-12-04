# CampusHelp Network Plan

Use actual values from the Ubuntu/WSL environment in the final report.

| Component | Planned value | Notes |
|---|---|---|
| Linux hostname | HENRIETTE (verify actual hostname) | Use actual command output |
| Flask container port | TCP 5000 | Application HTTP port |
| Kubernetes Service port | TCP 5000 | Cluster-facing service port |
| Kubernetes NodePort | TCP 30080 | Local cluster access, if supported |
| Client | Browser / curl | Accesses the application |

Commands for evidence:
```bash
hostname
hostname -I
ip -brief address
ip route
ping -c 4 8.8.8.8
ss -tuln
```

Do not copy example IP addresses into the report. Record the real values observed on your machine.
