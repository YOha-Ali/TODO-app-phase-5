# Troubleshooting Guide - Phase V

This guide covers common issues and solutions when deploying Phase V services.

## Table of Contents

1. [Dapr Issues](#dapr-issues)
2. [Kafka/Redpanda Issues](#kafkaredpanda-issues)
3. [Database Issues](#database-issues)
4. [Pod Issues](#pod-issues)
5. [Networking Issues](#networking-issues)
6. [Resource Issues](#resource-issues)
7. [Event Publishing Issues](#event-publishing-issues)
8. [Helm Issues](#helm-issues)

---

## Dapr Issues

### Issue: Dapr Sidecar Not Injected

**Symptoms**:
- Pod has only 1 container instead of 2
- No `daprd` container in pod

**Diagnosis**:
```bash
kubectl get pods -l app=recurring-tasks
# Shows READY 1/1 instead of 2/2
```

**Solutions**:

1. **Check Dapr annotations**:
```bash
kubectl get deployment recurring-tasks -o yaml | grep dapr.io
```

Expected annotations:
```yaml
dapr.io/enabled: "true"
dapr.io/app-id: "recurring-tasks"
dapr.io/app-port: "8000"
```

2. **Verify Dapr is installed**:
```bash
dapr status -k
```

3. **Check Dapr sidecar injector logs**:
```bash
kubectl logs -n dapr-system -l app=dapr-sidecar-injector
```

4. **Restart deployment**:
```bash
kubectl rollout restart deployment/recurring-tasks
```

### Issue: Dapr Component Not Loading

**Symptoms**:
- `dapr components -k` doesn't show expected components
- Logs show "component not found" errors

**Diagnosis**:
```bash
dapr components -k
kubectl get components
```

**Solutions**:

1. **Check component YAML syntax**:
```bash
kubectl apply --dry-run=client -f dapr/components/pubsub-kafka.yaml
```

2. **Check component namespace**:
```bash
kubectl get components -A
```

3. **Check Dapr operator logs**:
```bash
kubectl logs -n dapr-system -l app=dapr-operator
```

4. **Reapply components**:
```bash
kubectl delete -f dapr/components/
kubectl apply -f dapr/components/
```

### Issue: Dapr gRPC Connection Refused

**Symptoms**:
- Logs show "connection refused" on port 50001
- Events not publishing

**Solutions**:

1. **Check Dapr sidecar is running**:
```bash
kubectl logs <pod-name> -c daprd
```

2. **Verify Dapr ports**:
```bash
kubectl get pod <pod-name> -o jsonpath='{.spec.containers[?(@.name=="daprd")].ports}'
```

3. **Check environment variables**:
```bash
kubectl exec <pod-name> -c recurring-tasks -- env | grep DAPR
```

---

## Kafka/Redpanda Issues

### Issue: Cannot Connect to Kafka

**Symptoms**:
- Logs show "connection refused" or "timeout"
- Events not publishing to Kafka

**Diagnosis**:
```bash
kubectl logs <pod-name> -c daprd | grep kafka
```

**Solutions**:

1. **Verify Kafka secret exists**:
```bash
kubectl get secret kafka-secrets
kubectl get secret kafka-secrets -o yaml
```

2. **Check broker connectivity**:
```bash
kubectl run kafka-test --rm -it --image=busybox -- sh
# Inside pod:
telnet <kafka-broker> 9092
```

3. **Verify SASL credentials**:
```bash
# Decode secret
kubectl get secret kafka-secrets -o jsonpath='{.data.username}' | base64 -d
kubectl get secret kafka-secrets -o jsonpath='{.data.password}' | base64 -d
```

4. **Check Dapr pubsub component**:
```bash
kubectl get component kafka-pubsub -o yaml
```

### Issue: Kafka Authentication Failed

**Symptoms**:
- Logs show "SASL authentication failed"
- Events not publishing

**Solutions**:

1. **Verify SASL mechanism**:
```bash
kubectl get component kafka-pubsub -o yaml | grep saslMechanism
```

Should be `SCRAM-SHA-256` for Redpanda Cloud.

2. **Recreate secret with correct credentials**:
```bash
kubectl delete secret kafka-secrets
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="<correct-brokers>" \
  --from-literal=username="<correct-username>" \
  --from-literal=password="<correct-password>"
```

3. **Restart pods to pick up new secret**:
```bash
kubectl rollout restart deployment/recurring-tasks
```

### Issue: Kafka Topic Not Found

**Symptoms**:
- Logs show "topic does not exist"
- Events not being consumed

**Solutions**:

1. **Create topics manually**:
```bash
# Using Redpanda CLI or Kafka CLI
kafka-topics --create --topic todo.tasks.created --bootstrap-server <broker>
```

2. **Enable auto-create topics** (Redpanda Cloud):
- Go to Redpanda Cloud console
- Enable "Auto-create topics" in cluster settings

---

## Database Issues

### Issue: Database Connection Failed

**Symptoms**:
- Pods crash with "connection refused" or "authentication failed"
- Logs show database connection errors

**Diagnosis**:
```bash
kubectl logs <pod-name> -c recurring-tasks | grep -i database
```

**Solutions**:

1. **Verify database secret**:
```bash
kubectl get secret db-secrets
kubectl get secret db-secrets -o jsonpath='{.data.connectionString}' | base64 -d
```

2. **Test database connectivity**:
```bash
kubectl run psql-test --rm -it --image=postgres:15 -- sh
# Inside pod:
psql "<connection-string>"
```

3. **Check database is accessible from cluster**:
- For Neon: Ensure SSL mode is `require`
- For local: Ensure `host.minikube.internal` resolves

4. **Recreate secret**:
```bash
kubectl delete secret db-secrets
kubectl create secret generic db-secrets \
  --from-literal=connectionString="<correct-connection-string>"
kubectl rollout restart deployment/recurring-tasks
```

### Issue: Database Migrations Not Applied

**Symptoms**:
- Pods crash with "table does not exist"
- Missing columns or tables

**Solutions**:

1. **Run migrations manually**:
```bash
export DATABASE_URL="<connection-string>"
cd database/migrations/phase5
alembic upgrade head
```

2. **Verify migrations**:
```bash
alembic current
alembic history
```

---

## Pod Issues

### Issue: Pod Stuck in Pending State

**Symptoms**:
- `kubectl get pods` shows STATUS: Pending
- Pod never starts

**Diagnosis**:
```bash
kubectl describe pod <pod-name>
```

**Solutions**:

1. **Check resource availability**:
```bash
kubectl top nodes
kubectl describe nodes
```

2. **Check resource requests**:
```bash
kubectl get pod <pod-name> -o yaml | grep -A 5 resources
```

3. **Reduce resource requests** (for free tier):
```yaml
resources:
  requests:
    cpu: 100m
    memory: 128Mi
```

### Issue: Pod CrashLoopBackOff

**Symptoms**:
- Pod restarts repeatedly
- STATUS shows CrashLoopBackOff

**Diagnosis**:
```bash
kubectl logs <pod-name> -c recurring-tasks --previous
kubectl describe pod <pod-name>
```

**Solutions**:

1. **Check application logs**:
```bash
kubectl logs <pod-name> -c recurring-tasks --tail=100
```

2. **Check Dapr sidecar logs**:
```bash
kubectl logs <pod-name> -c daprd --tail=100
```

3. **Common causes**:
- Missing environment variables
- Database connection failed
- Kafka connection failed
- Health check failing

4. **Disable health checks temporarily**:
```bash
helm upgrade phase5-services . \
  --set recurringTasks.healthCheck.enabled=false \
  --reuse-values
```

### Issue: Pod ImagePullBackOff

**Symptoms**:
- Pod cannot pull Docker image
- STATUS shows ImagePullBackOff

**Solutions**:

1. **Verify image exists**:
```bash
docker pull <image-name>:<tag>
```

2. **Check image name and tag**:
```bash
kubectl get deployment recurring-tasks -o yaml | grep image:
```

3. **For Minikube, use local images**:
```bash
eval $(minikube docker-env)
docker build -t todo/recurring-tasks:latest services/recurring-tasks/
```

4. **Update image pull policy**:
```bash
helm upgrade phase5-services . \
  --set image.pullPolicy=Never \
  --reuse-values
```

---

## Networking Issues

### Issue: Service Not Accessible

**Symptoms**:
- Cannot access service via port-forward
- Service returns connection refused

**Diagnosis**:
```bash
kubectl get services
kubectl describe service recurring-tasks
```

**Solutions**:

1. **Check service selector matches pod labels**:
```bash
kubectl get service recurring-tasks -o yaml | grep selector
kubectl get pods -l app=recurring-tasks --show-labels
```

2. **Check service endpoints**:
```bash
kubectl get endpoints recurring-tasks
```

3. **Test service from within cluster**:
```bash
kubectl run curl-test --rm -it --image=curlimages/curl -- sh
# Inside pod:
curl http://recurring-tasks:8001/health
```

### Issue: Dapr Service Invocation Failed

**Symptoms**:
- Service-to-service calls fail
- Logs show "service not found"

**Solutions**:

1. **Verify Dapr app-id**:
```bash
kubectl get pods -o yaml | grep dapr.io/app-id
```

2. **Test Dapr service invocation**:
```bash
kubectl exec <pod-name> -c recurring-tasks -- \
  curl http://localhost:3500/v1.0/invoke/reminder/method/health
```

---

## Resource Issues

### Issue: Out of Memory (OOMKilled)

**Symptoms**:
- Pod restarts with reason: OOMKilled
- Logs show memory errors

**Solutions**:

1. **Increase memory limits**:
```bash
helm upgrade phase5-services . \
  --set recurringTasks.resources.limits.memory=1Gi \
  --reuse-values
```

2. **Check memory usage**:
```bash
kubectl top pods -l app=recurring-tasks
```

3. **Optimize application**:
- Reduce batch sizes
- Implement pagination
- Add memory profiling

### Issue: CPU Throttling

**Symptoms**:
- Slow response times
- High CPU usage

**Solutions**:

1. **Increase CPU limits**:
```bash
helm upgrade phase5-services . \
  --set recurringTasks.resources.limits.cpu=500m \
  --reuse-values
```

2. **Check CPU usage**:
```bash
kubectl top pods -l app=recurring-tasks
```

---

## Event Publishing Issues

### Issue: Events Not Published

**Symptoms**:
- No events in Kafka topics
- Audit service not receiving events

**Diagnosis**:
```bash
kubectl logs -l app=audit -c audit | grep "event received"
```

**Solutions**:

1. **Check backend event publishing**:
- Verify `backend/events/` module is imported
- Check BackgroundTasks are being used
- Review backend logs for errors

2. **Test event publishing manually**:
```bash
dapr publish --publish-app-id test \
  --pubsub kafka-pubsub \
  --topic todo.tasks.created \
  --data '{"test": "data"}'
```

3. **Check Dapr pubsub component**:
```bash
kubectl get component kafka-pubsub -o yaml
```

### Issue: Events Published but Not Consumed

**Symptoms**:
- Events in Kafka but consumers not processing
- Consumer logs show no activity

**Solutions**:

1. **Check consumer subscription**:
```bash
kubectl logs <pod-name> -c daprd | grep subscription
```

2. **Verify topic names match**:
```bash
kubectl get configmap phase5-config -o yaml
```

3. **Check consumer group**:
- Ensure consumer group is unique per service
- Check for consumer lag

---

## Helm Issues

### Issue: Helm Install Failed

**Symptoms**:
- `helm install` returns error
- Release not created

**Solutions**:

1. **Validate Helm chart**:
```bash
helm lint k8s-deployment/phase5/helm/phase5-services
```

2. **Dry-run to see generated manifests**:
```bash
helm install phase5-services . --dry-run --debug
```

3. **Check values file syntax**:
```bash
helm template phase5-services . -f values-oke.yaml
```

### Issue: Helm Upgrade Failed

**Symptoms**:
- `helm upgrade` returns error
- Release in failed state

**Solutions**:

1. **Check release status**:
```bash
helm list
helm status phase5-services
```

2. **Rollback to previous version**:
```bash
helm rollback phase5-services
```

3. **Force upgrade**:
```bash
helm upgrade phase5-services . --force --reuse-values
```

---

## General Debugging Commands

```bash
# Get all resources
kubectl get all -l app.kubernetes.io/part-of=phase5-services

# Describe pod for events
kubectl describe pod <pod-name>

# Get logs from all containers
kubectl logs <pod-name> --all-containers=true

# Get logs from previous container (after crash)
kubectl logs <pod-name> -c recurring-tasks --previous

# Execute command in pod
kubectl exec -it <pod-name> -c recurring-tasks -- sh

# Port forward for debugging
kubectl port-forward <pod-name> 8000:8000

# Check resource usage
kubectl top nodes
kubectl top pods

# Get events
kubectl get events --sort-by='.lastTimestamp'

# Check Dapr components
dapr components -k

# Check Dapr logs
kubectl logs -n dapr-system -l app=dapr-operator
```

## Getting Help

If you're still experiencing issues:

1. Check the [Dapr documentation](https://docs.dapr.io/)
2. Check the [Kubernetes documentation](https://kubernetes.io/docs/)
3. Review the [Helm documentation](https://helm.sh/docs/)
4. Open an issue in the project repository
5. Contact the development team

## Useful Resources

- [Dapr Troubleshooting](https://docs.dapr.io/operations/troubleshooting/)
- [Kubernetes Debugging](https://kubernetes.io/docs/tasks/debug/)
- [Helm Troubleshooting](https://helm.sh/docs/faq/troubleshooting/)
- [Redpanda Cloud Docs](https://docs.redpanda.com/)
- [Neon PostgreSQL Docs](https://neon.tech/docs/)
