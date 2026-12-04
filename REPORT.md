# CampusHelp DevOps CAT 1 Implementation Report

## Student information

| Field | Details |
|---|---|
| Name | TWIZERIMANA Henriette |
| Registration number | 26RP01026 |
| Examination title | DevOps CAT 1 |
| Submission date | 04 December 2026 |
| Git repository URL | https://github.com/TWIZERIMANAHEN/26RP01026.git |

**Repository status:** I verified that `origin/main` exists. The local feature branch and merge described in this report have not been pushed. The repository URL is included as required, but the latest local work is not yet available to the assessor through the remote.

## Executive summary

I designed CampusHelp as a small college IT-support request application and implemented a Flask prototype with required-field, length, and email validation. I added focused unit tests, Linux account and service configuration, a network verification script and plan, a hardened Docker image and Compose deployment, and Kubernetes ConfigMap, Deployment, and Service manifests.

I verified three unit tests, the Docker image build, the running non-root container, the health endpoint, a synthetic ticket submission, and the Linux service/network configuration during the working WSL session. The Docker deployment is bound to host loopback on port 5001, leaving the pre-existing service on port 5000 in place. The application stores tickets in process memory and is a demonstration, not production-ready storage.

The Kubernetes manifests are prepared but **were not applied**. Minikube's existing metadata was corrupt, an isolated Minikube startup crashed, Ubuntu WSL later failed to start, and Docker Desktop reported Kubernetes stopped with no current `kubectl` context. I report this as an incomplete runtime validation rather than claiming a successful Kubernetes deployment.

## Scenario description

I modelled a mid-sized college where students report Wi-Fi, account-access, and classroom-computer problems through informal channels. This makes requests difficult to track and gives the IT team no consistent intake fields. CampusHelp provides a simple web form and a view of requests received by the running application.

The prototype accepts a student's name, email, issue title, and description. It rejects missing or oversized fields and malformed email values. The user-facing scope is intentionally narrow: it demonstrates the delivery and operations workflow, not a complete ticketing system. Requests are held in memory, so they disappear on process restart and are not shared across replicas. A production version would require authenticated access, persistent storage, privacy controls, audit logging, and operational monitoring.

## Project planning and design

### Requirements and objectives

- Provide a reachable HTTP application and health endpoint.
- Validate ticket input on the server as well as in the browser.
- Run the Linux service as a dedicated, unprivileged account.
- Bind the demonstration Docker service to loopback rather than expose it to the LAN.
- Version the application and deployment configuration in Git.
- Prepare Kubernetes configuration for a non-root Deployment, health probes, resource limits, a Service, and a ConfigMap.
- Record only observed results and clearly disclose anything not deployed or verified.

### Architecture diagram

```text
Student browser
      |
      +-- Windows host 127.0.0.1:5001
      |        |
      |        +-- Docker Compose -> CampusHelp container:5000
      |
      +-- WSL Ubuntu 127.0.0.1:5002
               |
               +-- systemd -> CampusHelp Flask process

Prepared, not deployed:
Kubernetes NodePort 30080 -> Service:5000 -> Deployment Pod:5000
```

### Network diagram

```text
WSL Ubuntu (hostname HENRIETTE)
  eth0: 192.168.18.42/20 (observed; assigned dynamically by WSL)
  default gateway: 192.168.16.1

Windows host / local browser
  127.0.0.1:5001 -> Docker published port -> container TCP 5000
  127.0.0.1:5002 -> systemd-managed Linux service
  127.0.0.1:30080 -> planned Kubernetes NodePort (not verified)
```

### Infrastructure and technology justification

| Technology | Purpose and justification |
|---|---|
| Ubuntu on WSL 2 | Provides a Linux administration environment on the Windows workstation without claiming a separate production server. |
| Bash, systemd, UFW | Demonstrate repeatable account setup, service management, local health checks, and existing host firewall policy. |
| Git | Preserves source and configuration history and supports an isolated feature branch and merge. |
| Flask and Python | Keep the prototype small, testable, and suitable for demonstrating an HTTP service. |
| Docker and Compose | Package the application consistently and run an isolated, loopback-only container with a restricted runtime. |
| Kubernetes YAML | Defines the intended configuration, replicas, health checks, resource bounds, and network service; runtime deployment is pending a working cluster. |

## Linux administration implementation

### Objective

I provisioned a restricted Linux service identity, application directories, and a hardened systemd unit, then checked the service and its local network endpoint.

### Activities performed

I ran the account/directory provisioning script as root. The script creates the `campushelp` system group and non-login service user only if they do not already exist. It creates the project directories as `root:campushelp` with mode `2750`. I installed the app and requirements under `/opt/campushelp`, installed the unit under `/etc/systemd/system`, and enabled the service on `127.0.0.1:5002`.

The systemd unit applies `NoNewPrivileges`, a private temporary directory, a read-only system view, restricted address families, an empty capability set, and restart-on-failure behavior.

### Evidence

The Linux work was performed in the WSL Ubuntu session using the student account and hostname shown below. These values are the captured setup-session observations; WSL is not currently starting, so they should not be read as a claim that the service is live now.

```text
henriette@HENRIETTE:~$ whoami
henriette
henriette@HENRIETTE:~$ hostname
HENRIETTE
henriette@HENRIETTE:~$ hostname -I
192.168.18.42

henriette@HENRIETTE:~$ sudo bash scripts/setup.sh /opt/campushelp
Linux account and project directories are ready at /opt/campushelp.

henriette@HENRIETTE:~$ id campushelp
uid=999(campushelp) gid=1003(campushelp) groups=1003(campushelp)

henriette@HENRIETTE:~$ systemctl is-active campushelp.service
active
```

The setup script is included at [`scripts/setup.sh`](scripts/setup.sh), and the service definition is [`systemd/campushelp.service`](systemd/campushelp.service).

### Results obtained

The service account was `campushelp` (UID 999, GID 1003). Project directories were root-owned and group-readable/traversable, and systemd reported the service active during the WSL session. The application listened only on loopback port 5002.

### Verification performed

I checked the service state and called its health endpoint using the network-check script:

```text
henriette@HENRIETTE:~$ bash scripts/network-check.sh
=== Identity ===
henriette
HENRIETTE
=== Addresses and routes ===
192.168.18.42
=== Local application health check ===
{"status":"healthy","application":"CampusHelp"}
```

I inspected UFW without changing its pre-existing configuration. It was active with a default-deny inbound policy and existing SSH/port-5000 allow rules. After the later WSL startup failure, I did not claim that the Linux service remained active.

## Networking implementation

### Objective

I documented the observed WSL addressing, selected non-conflicting local ports, and verified gateway reachability and application availability.

### Activities performed

I recorded the WSL hostname, dynamically assigned IPv4 address, prefix, and gateway. I used loopback-only publishing for the CAT 1 Docker deployment. The existing port-5000 container was kept separate; the Linux systemd service used port 5002. Kubernetes port 5000 and NodePort 30080 are design values only because no cluster was available.

### Evidence

```text
henriette@HENRIETTE:~$ hostname
HENRIETTE
henriette@HENRIETTE:~$ ip -brief address
eth0: 192.168.18.42/20 (observed)
henriette@HENRIETTE:~$ ip route
default gateway: 192.168.16.1 (observed)
henriette@HENRIETTE:~$ ping -c 3 -W 2 192.168.16.1
3 packets transmitted, 3 received, 0% packet loss
```

The durable plan and command checklist are in [`documentation/network-plan.md`](documentation/network-plan.md) and [`scripts/network-check.sh`](scripts/network-check.sh).

### Results obtained

The WSL gateway replied to all three ICMP probes. The observed subnet was `192.168.16.0/20`; because WSL assigns addresses dynamically, I did not hard-code this address in the application configuration. Docker published the CAT 1 service as `127.0.0.1:5001 -> container:5000`.

### Verification performed

I checked the local health endpoint for the Linux service during setup and later verified the Docker health endpoint at `http://127.0.0.1:5001/health`. Port 5001 was reachable on loopback; the existing container on port 5000 remained separate. I did not claim NodePort reachability.

## Version control implementation

### Objective

I used a feature branch to isolate the Compose project-name/network-plan change, then merged it into `main` with a merge commit.

### Activities performed

The repository already had an `origin` remote and an initial project history. I created `feature/campushelp-devops-cat1`, committed the Compose isolation and observed network plan, switched back to `main`, and merged with `--no-ff`.

### Evidence

```text
PS> git switch -c feature/campushelp-devops-cat1
Switched to a new branch 'feature/campushelp-devops-cat1'

PS> git commit -m "fix: isolate CampusHelp Compose deployment"
[feature/campushelp-devops-cat1 050a6b5] fix: isolate CampusHelp Compose deployment

PS> git switch main
Switched to branch 'main'

PS> git merge --no-ff feature/campushelp-devops-cat1
Merge made by the 'ort' strategy.

PS> git log --oneline --graph --decorate --branches --remotes
*   80cf500 (HEAD -> main) merge: CampusHelp CAT 1 deployment
|\
| * 050a6b5 (feature/campushelp-devops-cat1) fix: isolate CampusHelp Compose deployment
|/
* 8500c6f (origin/main) Initial CampusHelp DevOps project
* b4815b7 Initial CampusHelp DevOps project
```

`origin/main` was at `8500c6f` when checked. The local merge commit `80cf500` has not been pushed.

### Results obtained

The Compose and network-plan changes are present on local `main`, with the feature branch and merge commit retained in local history. The `origin` URL is `https://github.com/TWIZERIMANAHEN/26RP01026.git`.

### Verification performed

I reviewed the local branch graph and confirmed that the remote had a `main` branch before creating the local merge. I did not push the local changes, so I cannot claim that the assessor can see the latest commit on GitHub.

## Containerization implementation

### Objective

I built a repeatable Docker image and ran the application in a restricted container without disturbing the pre-existing service on host port 5000.

### Activities performed

The Dockerfile uses `python:3.12-slim`, installs the pinned application requirements, copies the Flask app, creates UID 10001, and runs as `appuser`. Compose uses the explicit project name `campushelp-cat1`, publishes only `127.0.0.1:5001`, and sets a read-only root filesystem, drops Linux capabilities, enables `no-new-privileges`, and mounts a constrained `/tmp`.

### Evidence

```text
PS> docker build --tag campushelp:cat1 --file docker\Dockerfile .
...
#12 naming to docker.io/library/campushelp:cat1 done
#12 DONE

PS> docker image inspect campushelp:cat1
Image: campushelp:cat1
ID: sha256:74e37af83f4b5c4e0f95d453f89aec42577c07467c956e4d187b75bc409baed9
Size: 184704772 bytes

PS> docker ps
NAMES                          IMAGE           STATUS    PORTS
campushelp-cat1-campushelp-1   campushelp:cat1 Up        127.0.0.1:5001->5000/tcp
campushelp                    campushelp:v1   Up        0.0.0.0:5000->5000/tcp

PS> docker inspect campushelp-cat1-campushelp-1
ContainerImage=sha256:74e37af83f4b5c4e0f95d453f89aec42577c07467c956e4d187b75bc409baed9
User=appuser State=running Restarts=0

PS> curl.exe http://127.0.0.1:5001/health
{"application":"CampusHelp","status":"healthy"}
HTTP 200

PS> curl.exe -X POST http://127.0.0.1:5001/tickets [valid synthetic form]
Valid ticket HTTP 302
PS> curl.exe -X POST http://127.0.0.1:5001/tickets [invalid synthetic form]
Invalid ticket HTTP 400
```

The browser evidence below shows the locally running CampusHelp prototype using a synthetic student request.

![Figure 1. CampusHelp application page with a synthetic support request.](screenshots/01-campushelp-app.png)

**Figure 1.** Browser view of CampusHelp; the displayed ticket uses synthetic data.

### Results obtained

The `campushelp:cat1` image built successfully. The Compose container ran as `appuser` and returned a healthy response on loopback port 5001. The separate pre-existing `campushelp:v1` container continued to own port 5000.

### Verification performed

I checked the effective container user, running state, published port, image identity, and `/health` response. A first health request immediately after container creation returned an empty reply while the process was starting; a retry after startup returned HTTP success and the expected JSON. The container remained running with zero restarts.

## Kubernetes orchestration implementation

### Objective

I prepared a Kubernetes Deployment, Service, and ConfigMap for a non-root CampusHelp workload, and attempted to make a local cluster available for runtime verification.

### Activities performed

I defined one Deployment replica by default, non-root UID/GID 10001, a read-only root filesystem, dropped capabilities, no automatically mounted service-account token, readiness/liveness probes, resource requests/limits, a ConfigMap-supplied port, and a NodePort Service. I attempted to recover Minikube using an isolated profile so the damaged default profile would not be overwritten.

### Evidence

The manifests are [`kubernetes/configmap.yaml`](kubernetes/configmap.yaml), [`kubernetes/deployment.yaml`](kubernetes/deployment.yaml), and [`kubernetes/service.yaml`](kubernetes/service.yaml). The following are the actual blockers observed:

```text
henriette@HENRIETTE:~$ minikube status
Exiting due to HOST_CONFIG_LOAD: Error getting cluster config:
unmarshal: unexpected end of JSON input
```

The existing profile/configuration and several certificate/key files were observed as zero bytes. An isolated profile startup later crashed with SIGBUS during a Kubernetes preload download. Ubuntu WSL subsequently failed to start:

```text
The distribution failed to start.
Wsl/Service/CreateInstance/E_FAIL
```

Docker Desktop also reported:

```text
State: disabled
Mode: kind
Node Count: 1
Version: 1.36.1
Progress Message: Kubernetes is stopped
```

`kubectl config current-context` reported that no current context was set; cluster-info attempts were refused at `localhost:8080`.

### Results obtained

The YAML manifests are present and statically readable, but no Kubernetes API server was available. I did **not** apply the manifests, create a Kubernetes Service, scale replicas, or verify pods. Kubernetes runtime delivery is therefore incomplete.

### Verification performed

I checked Docker Desktop Kubernetes status and `kubectl` context/cluster access. Those checks confirmed a stopped cluster and missing context. I preserved the corrupted default Minikube files and did not report an unverified Deployment or scaling result.

## Testing and validation

### Objective

I checked application behavior, availability, container state, and the test suite, while separating tested results from blocked Kubernetes checks.

### Activities performed

I ran the unit tests, built and started the Docker container, called the health endpoint, exercised valid and invalid ticket submissions, and measured a small set of health-request response times. I also used the browser with synthetic data.

### Evidence

```text
PS> python --version
Python 3.13.14

PS> python -m unittest discover -s tests -v
test_health_endpoint ... ok
test_ticket_submission ... ok
test_ticket_submission_rejects_missing_or_oversized_fields ... ok

Ran 3 tests
OK
```

The recorded functional checks returned `302` after a valid ticket submission and `400` for missing, oversized, and malformed-email submissions. The Docker health endpoint returned:

```json
{"application":"CampusHelp","status":"healthy"}
```

Five sequential health requests averaged **37.39 ms** in the recorded local check. This is a small observation, not a load or capacity benchmark.

### Results obtained

All three unit tests passed in the current Windows Python environment. The Docker health endpoint and synthetic form workflow worked. The Linux service and network checks had succeeded during the earlier WSL session. Kubernetes readiness, scaling, and Service availability could not be validated because no cluster was running.

### Verification performed

I repeated the Docker health request after container startup and inspected the container state and restart count. I verified the unit-test exit status and reviewed the screenshot. I did not use mock or invented Kubernetes output.

## Challenges encountered and solutions applied

1. **Compose project collision:** An earlier Compose run reused an existing project identity and replaced the container bound to port 5000. I restored that container from the available `campushelp:v1` image and verified its health. I then gave this Compose project an explicit `campushelp-cat1` identity, removed the fixed container name, bound the CAT 1 service to loopback port 5001, and verified both containers remained separate. The original process used in-memory ticket data, so its transient records may have been lost during recreation.
2. **Corrupt Minikube state:** `minikube status` failed while parsing empty profile metadata. I did not delete or overwrite the default profile. I tried an isolated profile, which crashed during image preload.
3. **WSL startup failure:** Ubuntu later failed with `Wsl/Service/CreateInstance/E_FAIL`. I kept the already verified Linux results as historical evidence and stopped claiming the Linux service was currently available.
4. **No active Kubernetes context:** Docker Desktop Kubernetes reported stopped and `kubectl` had no selected context. I documented the blocker rather than faking apply, rollout, service, or scaling outputs.
5. **Application storage boundary:** The app stores tickets in process memory. I documented that limitation because Kubernetes replicas would not share or preserve ticket data.

## Reflection and lessons learned

I learned to isolate local Compose deployments explicitly and verify the full container identity and port mapping before replacing anything. I also learned that host-managed WSL networking is dynamic, so documenting observed addressing is safer than hard-coding it. The Minikube incident reinforced the value of preserving broken state while testing recovery in a separate profile.

My next technical step is to restore Ubuntu or provision a working local Kubernetes context, load the image, apply the three manifests, wait for rollout, test the Service, and scale the Deployment. Before production, I would replace in-memory storage with a database, add authentication and authorization, define backup/retention policies, add structured logs and metrics, and test under realistic load.

## Conclusion

I delivered and tested the CampusHelp Flask prototype, Linux provisioning/service configuration, network plan and checks, Docker image and isolated Compose deployment, unit tests, and local Git feature-branch/merge history. The application health check and functional tests passed, and the Linux service/network checks succeeded during the WSL session. The Kubernetes manifests are prepared, but Kubernetes runtime deployment and scaling remain **unverified and incomplete** because both Minikube and Docker Desktop Kubernetes were unavailable. The local Git merge is also **not pushed** to the remote repository.
