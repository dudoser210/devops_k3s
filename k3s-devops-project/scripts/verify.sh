#!/usr/bin/env bash
set -euo pipefail
echo '=== Nodes ==='; kubectl get nodes -o wide
echo '=== App ==='; kubectl get deploy,pods,svc -n app -o wide
echo '=== PostgreSQL ==='; kubectl get cluster,pods,pvc -n database -o wide
echo '=== Backups ==='; kubectl get scheduledbackup,backup -n database
echo '=== MinIO ==='; kubectl get deploy,pods,pvc,svc -n storage
echo '=== Helm ==='; helm list -A
