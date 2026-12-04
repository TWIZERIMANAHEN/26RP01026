# CampusHelp DevOps CAT 1

CampusHelp is a Flask prototype for college IT-support requests. Students can
submit a request and review requests held in the running process. This
in-memory implementation is for a demonstrator, not production ticket storage.

## Requirements and tests

- Python 3.12+ and Flask 3.1.1
- Docker
- Kubernetes with `kubectl` (the manifests use a locally available image)

Run the unit tests from the repository root:

```powershell
python -m unittest discover -s tests -v
```

## Linux account and service

On Ubuntu with systemd enabled, provision the restricted service account and
directories:

```bash
sudo bash scripts/setup.sh /opt/campushelp
sudo install -o root -g campushelp -m 0640 app/app.py /opt/campushelp/app/app.py
sudo install -o root -g campushelp -m 0640 app/requirements.txt /opt/campushelp/requirements.txt
sudo python3 -m venv /opt/campushelp/venv
sudo /opt/campushelp/venv/bin/pip install -r /opt/campushelp/requirements.txt
sudo install -o root -g root -m 0644 systemd/campushelp.service /etc/systemd/system/campushelp.service
sudo systemctl daemon-reload
sudo systemctl enable --now campushelp.service
```

The sample systemd unit binds to `127.0.0.1:5002` and applies systemd
hardening. Check it with `systemctl status campushelp.service`, then run
`bash scripts/network-check.sh`.

## Docker

Build and run an isolated local container:

```bash
docker build -t campushelp:cat1 -f docker/Dockerfile .
docker run -d --name campushelp-cat1 -p 127.0.0.1:5001:5000 --restart unless-stopped \
  --read-only --cap-drop ALL --security-opt no-new-privileges:true \
  --tmpfs /tmp:rw,noexec,nosuid,size=64m campushelp:cat1
curl http://127.0.0.1:5001/health
```

The Compose configuration keeps the published port on the local host only.

## Kubernetes

Build the image before applying the manifests. The deployment uses
`campushelp:cat1` with `IfNotPresent`, readiness/liveness probes, resource
limits, a non-root identity and a read-only root filesystem.

```bash
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl rollout status deployment/campushelp
kubectl get deployments,pods,services -o wide
kubectl scale deployment/campushelp --replicas=3
kubectl get pods -l app=campushelp
```

The Service exposes TCP 5000 and NodePort 30080. A local cluster must be
configured to use the locally built image.

## Evidence and report

See `REPORT.md` for the completed implementation report. The Kubernetes YAML
files are prepared, but runtime deployment is not claimed unless a working
cluster is available and the rollout is verified.
Use actual command output and screenshots from the machine where the work is
performed; do not treat example commands as completed evidence.
