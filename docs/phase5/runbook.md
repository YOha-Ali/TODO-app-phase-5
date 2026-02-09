# Phase V Operational Runbook

This runbook provides step-by-step procedures for common operational tasks.

## Table of Contents

1. [Deployment Procedures](#deployment-procedures)
2. [Monitoring & Health Checks](#monitoring--health-checks)
3. [Troubleshooting](#troubleshooting)
4. [Scaling Operations](#scaling-operations)
5. [Backup & Recovery](#backup--recovery)
6. [Incident Response](#incident-response)

---

## Deployment Procedures

### Initial Deployment to Minikube

```bash
# 1. Start Minikube
minikube start --cpus=4 --memory=8192

# 2. Initialize Dapr
dapr init -k
kubectl wait --for=condition=ready pod -l app=dapr-operator -n dapr-system --timeout=300s

# 3. Create secrets
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="localhost:19092" \
  --from-literal=username="" \
  --from-literal=password=""

kubectl create secret generic db-secrets \
  --from-literal=connectionString="postgresql://user:pass@host:5432/db"

# 4. Deploy Dapr components
kubectl apply -f dapr/components/

# 5. Build Docker images
eval $(minikube docker-env)
docker build -t todo/recurring-tasks:latest services/recurring-tasks/
docker build -t todo/reminder:latest services/reminder/
docker build -t todo/notification:latest services/notification/
docker build -t todo/audit:latest services/audit/

# 6. Deploy with Helm
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  -f k8s-deployment/phase5/helm/phase5-services/values-minikube.yaml \
  --wait --timeout 5m

# 7. Verify deployment
kubectl get pods -l app.kubernetes.io/part-of=phase5-services
dapr components -k
```

### Initial Deployment to Oracle OKE

```bash
# 1. Configure kubectl for OKE
oci ce cluster create-kubeconfig --cluster-id <cluster-ocid> --file ~/.kube/config

# 2. Verify connection
kubectl cluster-info
kubectl get nodes

# 3. Create secrets (with actual credentials)
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="<redpanda-brokers>" \
  --from-literal=username="<sasl-username>" \
  --from-literal=password="<sasl-password>"

kubectl create secret generic db-secrets \
  --from-literal=connectionString="<neon-connection-string>"

# 4. Deploy Dapr components
kubectl apply -f dapr/components/

# 5. Build and push Docker images
export DOCKER_USERNAME="<your-username>"
export IMAGE_TAG="v1.0.0"

docker build -t $DOCKER_USERNAME/todo-recurring-tasks:$IMAGE_TAG services/recurring-tasks/
docker push $DOCKER_USERNAME/todo-recurring-tasks:$IMAGE_TAG

docker build -t $DOCKER_USERNAME/todo-reminder:$IMAGE_TAG services/reminder/
docker push $DOCKER_USERNAME/todo-reminder:$IMAGE_TAG

docker build -t $DOCKER_USERNAME/todo-notification:$IMAGE_TAG services/notification/
docker push $DOCKER_USERNAME/todo-notification:$IMAGE_TAG

docker build -t $DOCKER_USERNAME/todo-audit:$IMAGE_TAG services/audit/
docker push $DOCKER_USERNAME/todo-audit:$IMAGE_TAG

# 6. Deploy with Helm
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  -f k8s-deployment/phase5/helm/phase5-services/values-oke.yaml \
  --set image.repository=$DOCKER_USERNAME \
  --set image.tag=$IMAGE_TAG \
  --wait --timeout 10m

# 7. Verify deployment
kubectl get pods -l app.kubernetes.io/part-of=phase5-services
kubectl rollout status deployment/recurring-tasks
kubectl rollout status deployment/reminder
kubectl rollout status deployment/notification
kubectl rollout status deployment/audit
```

### Updating Services

```bash
# 1. Build new images with new tag
export IMAGE_TAG="v1.1.0"
docker build -t $DOCKER_USERNAME/todo-recurring-tasks:$IMAGE_TAG services/recurring-tasks/
docker push $DOCKER_USERNAME/todo-recurring-tasks:$IMAGE_TAG

# 2. Update Helm release
helm upgrade phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --set image.tag=$IMAGE_TAG \
  --reuse-values \
  --wait --timeout 10m

# 3. Verify rollout
kubectl rollout status deployment/recurring-tasks

# 4. If issues, rollback
helm rollback phase5-services
```

---

## Monitoring & Health Checks

### Check Service Health

```bash
# Check all pods
kubectl get pods -l app.kubernetes.io/part-of=phase5-services

# Check specific service health
kubectl port-forward svc/recurring-tasks 8001:8001 &
curl http://localhost:8001/health
curl http://localhost:8001/health/ready

# Check all services
for service in recurring-tasks reminder notification audit; do
  echo "=== $service ==="
  kubectl port-forward svc/$service 8000:800${service#*-} &
  sleep 2
  curl http://localhost:8000/health
  pkill -f "port-forward svc/$service"
done
```

### Check Dapr Components

```bash
# List Dapr components
dapr components -k

# Check component status
kubectl get components

# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd --tail=50
```

### Check Resource Usage

```bash
# Node resources
kubectl top nodes

# Pod resources
kubectl top pods -l app.kubernetes.io/part-of=phase5-services

# Detailed pod info
kubectl describe pod <pod-name>
```

### Check Event Flow

```bash
# Publish test event
dapr publish --publish-app-id test \
  --pubsub kafka-pubsub \
  --topic todo.tasks.created \
  --data '{
    "specversion": "1.0",
    "type": "com.todo.tasks.created",
    "source": "test",
    "id": "test-123",
    "time": "2026-02-09T10:00:00Z",
    "data": {"task_id": 1, "user_id": 1, "description": "Test"}
  }'

# Check if audit service received it
kubectl logs -l app=audit -c audit --tail=20 | grep "test-123"
```

---

## Troubleshooting

### Pod Not Starting

**Symptoms**: Pod stuck in Pending, CrashLoopBackOff, or ImagePullBackOff

**Diagnosis**:
```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name> -c <container-name> --previous
```

**Common Fixes**:
```bash
# If ImagePullBackOff (Minikube)
eval $(minikube docker-env)
docker build -t todo/recurring-tasks:latest services/recurring-tasks/
kubectl rollout restart deployment/recurring-tasks

# If CrashLoopBackOff (check logs for error)
kubectl logs <pod-name> -c recurring-tasks --tail=100

# If Pending (resource constraints)
kubectl describe nodes
# Reduce resource requests in values.yaml
```

### Events Not Being Consumed

**Symptoms**: Events published but not processed by consumers

**Diagnosis**:
```bash
# Check Dapr subscriptions
kubectl exec <pod-name> -c recurring-tasks -- curl http://localhost:3500/dapr/subscribe

# Check Kafka connectivity
kubectl logs <pod-name> -c daprd | grep kafka

# Check topic exists
# (Use Redpanda Console or Kafka CLI)
```

**Fixes**:
```bash
# Restart Dapr sidecar
kubectl rollout restart deployment/recurring-tasks

# Reapply Dapr components
kubectl delete -f dapr/components/
kubectl apply -f dapr/components/

# Verify secrets
kubectl get secret kafka-secrets -o yaml
```

### Database Connection Issues

**Symptoms**: Services crash with database connection errors

**Diagnosis**:
```bash
kubectl logs <pod-name> -c recurring-tasks | grep -i database
```

**Fixes**:
```bash
# Test database connectivity
kubectl run psql-test --rm -it --image=postgres:15 -- \
  psql "<connection-string>"

# Update secret
kubectl delete secret db-secrets
kubectl create secret generic db-secrets \
  --from-literal=connectionString="<correct-connection-string>"

# Restart pods
kubectl rollout restart deployment/recurring-tasks
```

### Scheduler Not Running

**Symptoms**: Recurring tasks or reminders not triggering

**Diagnosis**:
```bash
# Check scheduler status
kubectl port-forward svc/recurring-tasks 8001:8001 &
curl http://localhost:8001/health/scheduler

# Check APScheduler jobs in database
psql $DATABASE_URL -c "SELECT * FROM apscheduler_jobs;"
```

**Fixes**:
```bash
# Restart service
kubectl rollout restart deployment/recurring-tasks

# Check logs for errors
kubectl logs -l app=recurring-tasks -c recurring-tasks --tail=100
```

---

## Scaling Operations

### Vertical Scaling (Increase Resources)

```bash
# Update resource limits
helm upgrade phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --set recurringTasks.resources.limits.memory=1Gi \
  --set recurringTasks.resources.limits.cpu=500m \
  --reuse-values
```

### Horizontal Scaling (Add Replicas)

**Note**: Only recommended for paid tier (not free tier)

```bash
# Increase replicas
helm upgrade phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --set recurringTasks.replicaCount=2 \
  --reuse-values

# Enable autoscaling
helm upgrade phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --set autoscaling.enabled=true \
  --set autoscaling.minReplicas=2 \
  --set autoscaling.maxReplicas=5 \
  --reuse-values
```

---

## Backup & Recovery

### Backup Procedures

```bash
# 1. Export Kubernetes manifests
kubectl get all -l app.kubernetes.io/part-of=phase5-services -o yaml > backup-$(date +%Y%m%d).yaml

# 2. Export secrets (encrypted)
kubectl get secrets kafka-secrets db-secrets -o yaml > secrets-backup-$(date +%Y%m%d).yaml

# 3. Export Dapr components
kubectl get components -o yaml > dapr-backup-$(date +%Y%m%d).yaml

# 4. Database backup (Neon automatic backups)
# Neon provides automatic backups with 7-day retention
```

### Recovery Procedures

```bash
# 1. Restore secrets
kubectl apply -f secrets-backup-<date>.yaml

# 2. Restore Dapr components
kubectl apply -f dapr-backup-<date>.yaml

# 3. Restore services
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  -f k8s-deployment/phase5/helm/phase5-services/values-oke.yaml

# 4. Database recovery (if needed)
# Contact Neon support or restore from backup via Neon console
```

---

## Incident Response

### Service Down

**Priority**: P1 (Critical)

**Steps**:
1. Check pod status: `kubectl get pods -l app=<service>`
2. Check logs: `kubectl logs <pod-name> -c <service> --tail=100`
3. Check recent changes: `kubectl rollout history deployment/<service>`
4. If recent deployment, rollback: `helm rollback phase5-services`
5. If persistent issue, check dependencies (database, Kafka)
6. Escalate if not resolved in 15 minutes

### High Error Rate

**Priority**: P2 (High)

**Steps**:
1. Check service logs for errors: `kubectl logs -l app=<service> --tail=200 | grep ERROR`
2. Check Dapr sidecar logs: `kubectl logs <pod-name> -c daprd --tail=100`
3. Check resource usage: `kubectl top pods`
4. Check database connectivity
5. Check Kafka connectivity
6. Review recent code changes

### Database Full

**Priority**: P1 (Critical)

**Steps**:
1. Check database size in Neon console
2. If audit logs causing issue, run cleanup:
   ```sql
   DELETE FROM audit_log_entries WHERE created_at < NOW() - INTERVAL '90 days';
   ```
3. Consider upgrading Neon tier
4. Implement automatic cleanup job

### Kafka Issues

**Priority**: P2 (High)

**Steps**:
1. Check Redpanda Cloud console for cluster status
2. Verify credentials: `kubectl get secret kafka-secrets -o yaml`
3. Test connectivity from pod:
   ```bash
   kubectl exec <pod-name> -c daprd -- curl http://localhost:3500/v1.0/healthz
   ```
4. Check Dapr pubsub component: `kubectl get component kafka-pubsub -o yaml`
5. Restart Dapr sidecars: `kubectl rollout restart deployment/<service>`

---

## Maintenance Windows

### Planned Maintenance

**Before Maintenance**:
1. Notify users (if applicable)
2. Take backups
3. Document current state
4. Prepare rollback plan

**During Maintenance**:
1. Scale down to 0 replicas (if needed):
   ```bash
   kubectl scale deployment/recurring-tasks --replicas=0
   ```
2. Perform maintenance tasks
3. Test changes in staging (if available)

**After Maintenance**:
1. Scale back up:
   ```bash
   kubectl scale deployment/recurring-tasks --replicas=1
   ```
2. Verify health checks
3. Monitor for 30 minutes
4. Document changes

---

## Contact Information

**On-Call Rotation**: [Your on-call schedule]
**Escalation Path**: [Your escalation contacts]
**External Dependencies**:
- Neon PostgreSQL Support: support@neon.tech
- Redpanda Cloud Support: support@redpanda.com
- Oracle Cloud Support: [Your Oracle support contact]

---

## Useful Commands Cheat Sheet

```bash
# Quick health check
kubectl get pods -l app.kubernetes.io/part-of=phase5-services

# View logs
kubectl logs -l app=recurring-tasks -c recurring-tasks --tail=50 -f

# Restart service
kubectl rollout restart deployment/recurring-tasks

# Check Dapr
dapr components -k
dapr status -k

# Port forward for testing
kubectl port-forward svc/recurring-tasks 8001:8001

# Execute command in pod
kubectl exec -it <pod-name> -c recurring-tasks -- sh

# Check resource usage
kubectl top nodes
kubectl top pods

# Helm operations
helm list
helm status phase5-services
helm rollback phase5-services
helm upgrade phase5-services . --reuse-values

# Database access
kubectl run psql-client --rm -it --image=postgres:15 -- \
  psql "<connection-string>"
```
