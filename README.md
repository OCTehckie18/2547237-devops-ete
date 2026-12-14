# DevOps End Term Examination

**Name:** Omkaar Chakraborty  
**Register No.:** 2547237 (5 MCA-B)  
**Repository:** https://github.com/OCTehckie18/2547237-devops-ete

This repository contains the code and configuration for the DevOps lab examination: Kubernetes deployment of a Cats vs Dogs application, Helm, CI/CD, monitoring, and a Node.js + MongoDB application managed with Git, GitHub Actions and Docker Compose.

## Repository layout

| Path | Question | Contents |
|---|---|---|
| `k8s/` | 1.a, 1.b | Deployment, Service, Redis, ConfigMap, Secret, Job, CronJob, kind cluster config, `ci/deploy.yaml` |
| `helm/catsdogs/` | 1.b | Helm chart (Chart, values, ConfigMap/Deployment/Service templates) |
| `catsdogs-app/` | 2.a | Flask Cats vs Dogs app (v3 UI), unit tests, Dockerfile |
| `.github/workflows/cicd.yml` | 2.a | Build, test, publish and deploy pipeline |
| `monitoring/` | 2.b | Prometheus/Alertmanager/Grafana values, alert rules, webhook receiver, dashboard JSON |
| `node-app/` | 3 | Node.js app, tests, Dockerfile, `docker-compose.yml` |
| `.github/workflows/node-ci.yml` | 3 | Install, build, test and Docker build workflow |
| `evidence/` | all | Raw command outputs used in the report |

## Prerequisites

Docker Desktop, `kind`, `kubectl`, `helm`, Node.js 20+, Python 3.12+.

## Question 1 - Kubernetes and Helm

```bash
kind create cluster --config k8s/kind-config.yaml        # cluster "catsdogs"
kubectl apply -f k8s/configmap.yaml -f k8s/secret.yaml -f k8s/redis.yaml \
              -f k8s/deployment.yaml -f k8s/service.yaml
kubectl scale deployment catsdogs --replicas=4
kubectl set image deployment/catsdogs vote=dockersamples/examplevotingapp_vote:after
kubectl rollout status deployment/catsdogs
kubectl apply -f k8s/job.yaml -f k8s/cronjob.yaml

helm install demo ./helm/catsdogs -n helm-demo --create-namespace
helm upgrade demo ./helm/catsdogs -n helm-demo --set replicaCount=3 --set config.OPTION_A=Kittens
helm list -n helm-demo && helm history demo -n helm-demo
```

The application is exposed on `http://localhost:8081` (NodePort 30080).
`k8s/secret.yaml` holds a sample, non-real credential.

## Question 2.a - CI/CD pipeline

`.github/workflows/cicd.yml` runs on every push to `main` that touches `catsdogs-app/**` or `k8s/ci/**`:

1. **build-test** - install dependencies, run `pytest`.
2. **publish** - build the Docker image and push it to Docker Hub (`omkaartehckie/catsdogs-app`, tagged with the commit SHA and `latest`). Requires the repository secret `DOCKERHUB_TOKEN`.
3. **deploy** - create a kind cluster in the runner, deploy the new image, wait for the rollout and check `/healthz`.

Run the app locally:

```bash
cd catsdogs-app
docker build -t catsdogs-funky .
docker run -d --name funky -p 8090:80 catsdogs-funky   # http://localhost:8090
```

## Question 2.b - Monitoring

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
kubectl create ns monitoring
kubectl apply -f monitoring/webhook-receiver.yaml
helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring -f monitoring/prometheus-values.yaml
kubectl apply -f monitoring/alert-rules.yaml
kubectl apply -f monitoring/grafana-dashboard-cm.json
```

| Service | URL |
|---|---|
| Prometheus | http://localhost:9091 |
| Alertmanager | http://localhost:9094 |
| Grafana | http://localhost:3001 (dashboard "Cats vs Dogs - Application Health") |

The Grafana admin password in `monitoring/prometheus-values.yaml` is a local lab value only.

Simulate an outage and watch the `CatsDogsAppDown` alert fire:

```bash
kubectl scale deployment catsdogs --replicas=0
# ... observe the alert in Prometheus/Alertmanager, then recover:
kubectl scale deployment catsdogs --replicas=4
```

## Question 3 - Node.js, GitHub Actions, Docker Compose

```bash
cd node-app
npm install && npm run build && npm test

docker build -t omkaartehckie/node-mongo-app:v1.0 .
docker push omkaartehckie/node-mongo-app:v1.0

docker compose up -d --build     # web on http://localhost:3000, MongoDB with a named volume
docker compose ps
```

Docker Hub image: https://hub.docker.com/r/omkaartehckie/node-mongo-app

`docker-compose.yml` runs the web service and MongoDB on a user-defined bridge network (`appnet`) and persists data in the `mongo-data` volume.

## Clean up

```bash
docker compose -f node-app/docker-compose.yml down
docker rm -f funky
kind delete cluster --name catsdogs
```
