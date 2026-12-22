#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[1/7] Build/import API image"
docker build -t task-api:1.0.0 ./app
docker save task-api:1.0.0 | sudo k3s ctr images import -
echo "[2/7] Install CloudNativePG operator 1.25.0"
kubectl apply --server-side -f https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/release-1.25/releases/cnpg-1.25.0.yaml
kubectl wait --for=condition=Available deployment/cnpg-controller-manager -n cnpg-system --timeout=240s
echo "[3/7] Create namespaces and credentials"
kubectl apply -f database/app-db-secret.yaml
echo "[4/7] Deploy MinIO and create bucket"
kubectl apply -f database/minio.yaml
kubectl rollout status deployment/minio -n storage --timeout=240s
kubectl apply -f database/minio-bucket-job.yaml
kubectl wait --for=condition=complete job/create-backup-bucket -n storage --timeout=180s
echo "[5/7] Deploy PostgreSQL and scheduled backups"
kubectl apply -f database/cluster.yaml
kubectl wait --for=condition=Ready cluster/app-db -n database --timeout=600s
kubectl apply -f database/backup.yaml
echo "[6/7] Deploy FastAPI using Helm (3 replicas)"
helm upgrade --install task-api ./helm/task-api --namespace app --create-namespace
kubectl rollout status deployment/task-api -n app --timeout=300s
echo "[7/7] Summary"
kubectl get pods -A
kubectl get cluster app-db -n database
helm list -A
echo "API: http://$(hostname -I | awk '{print $1}'):30080"
