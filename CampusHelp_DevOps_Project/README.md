# CampusHelp – DevOps CAT 1 Project

## Scenario
CampusHelp is a student IT-support request application for a college. Students can submit support tickets and view submitted requests. IT staff can use the same application to review requests.

## Technology stack
- Ubuntu Linux / WSL
- Python 3 and Flask
- Git and GitHub
- Docker
- Kubernetes (local cluster such as Minikube or kind)

## Project status
This is a starter source package. You must run the commands, verify the services, and capture your own terminal outputs and screenshots. Do not present planned or expected outputs as evidence of completed work.

## Run locally
```bash
cd app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

Health check:
```bash
curl http://127.0.0.1:5000/health
```

## Build and run with Docker
From the project root:
```bash
docker build -t campushelp:v1 -f docker/Dockerfile .
docker run -d --name campushelp -p 5000:5000 campushelp:v1
docker ps
curl http://localhost:5000/health
```

## Kubernetes
After installing and starting a local Kubernetes cluster:
```bash
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl get deployments,pods,services
kubectl scale deployment campushelp --replicas=3
kubectl get pods
```
The Service uses NodePort 30080. The exact access URL depends on your local cluster.

## Evidence
Save genuine screenshots and outputs in `screenshots/`. Record your actual username, hostname, IP address, command output, problems and fixes in your report.
