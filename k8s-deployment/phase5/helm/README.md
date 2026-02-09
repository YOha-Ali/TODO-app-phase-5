# Phase V Services Helm Chart

Helm chart for deploying Phase V microservices (recurring tasks, reminders, notifications, audit logging) to Kubernetes.

## Overview

This Helm chart deploys four microservices that extend the Todo application with advanced features:

- **Recurring Tasks Service**: Automatically creates task instances based on schedules
- **Reminder Service**: Schedules and triggers reminders for upcoming tasks
- **Notification Service**: Delivers notifications to users
- **Audit Service**: Logs all task operations in an immutable audit trail

All services communicate via Kafka/Redpanda Cloud using Dapr pubsub.

## Prerequisites

- Kubernetes 1.28+
- Helm 3.13+
- Dapr 1.12+ installed on cluster
- Kafka/Redpanda Cloud cluster
- PostgreSQL database (Neon or self-hosted)

## Installation

### Quick Start (Minikube)

```bash
# Create secrets
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="localhost:19092" \
  --from-literal=username="" \
  --from-literal=password=""

kubectl create secret generic db-secrets \
  --from-literal=connectionString="postgresql://user:pass@host:5432/db"

# Deploy Dapr components
kubectl apply -f ../../../../dapr/components/

# Install chart
helm install phase5-services . \
  -f values-minikube.yaml \
  --wait --timeout 5m
```

### Production (Oracle OKE)

```bash
# Create secrets with actual credentials
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="<redpanda-brokers>" \
  --from-literal=username="<sasl-username>" \
  --from-literal=password="<sasl-password>"

kubectl create secret generic db-secrets \
  --from-literal=connectionString="<neon-connection-string>"

# Deploy Dapr components
kubectl apply -f ../../../../dapr/components/

# Install chart
helm install phase5-services . \
  -f values-oke.yaml \
  --set image.tag=v1.0.0 \
  --wait --timeout 10m
```

## Configuration

### Values Files

- `values.yaml`: Default values (base configuration)
- `values-minikube.yaml`: Minikube-specific overrides (local development)
- `values-oke.yaml`: Oracle OKE-specific overrides (production)

### Key Configuration Options

#### Global Settings

```yaml
global:
  imageRegistry: docker.io
  imagePullPolicy: IfNotPresent
  namespace: default
```

#### Image Settings

```yaml
image:
  registry: docker.io
  repository: todo
  tag: latest
  pullPolicy: IfNotPresent
```

#### Service Configuration

Each service has the following configurable options:

```yaml
recurringTasks:
  enabled: true
  replicaCount: 1
  resources:
    requests:
      cpu: 200m
      memory: 256Mi
    limits:
      cpu: 250m
      memory: 512Mi
  env:
    - name: LOG_LEVEL
      value: "INFO"
```

#### Dapr Configuration

```yaml
dapr:
  enabled: true
  image: daprio/daprd:1.12.0
  logLevel: info
  metricsEnabled: true
```

#### Secrets

```yaml
secrets:
  kafka:
    name: kafka-secrets
    create: false  # Create manually
  database:
    name: db-secrets
    create: false  # Create manually
```

### Customization Examples

#### Override Image Tag

```bash
helm install phase5-services . \
  --set image.tag=v2.0.0
```

#### Disable a Service

```bash
helm install phase5-services . \
  --set notification.enabled=false
```

#### Increase Resources

```bash
helm install phase5-services . \
  --set recurringTasks.resources.limits.memory=1Gi
```

#### Change Replica Count

```bash
helm install phase5-services . \
  --set recurringTasks.replicaCount=2
```

## Upgrading

### Upgrade to New Version

```bash
helm upgrade phase5-services . \
  --set image.tag=v2.0.0 \
  --reuse-values \
  --wait --timeout 10m
```

### Rollback

```bash
# Rollback to previous version
helm rollback phase5-services

# Rollback to specific revision
helm rollback phase5-services 2
```

## Uninstallation

```bash
# Uninstall Helm release
helm uninstall phase5-services

# Delete Dapr components
kubectl delete -f ../../../../dapr/components/

# Delete secrets
kubectl delete secret kafka-secrets db-secrets
```

## Verification

### Check Deployment Status

```bash
# List all resources
kubectl get all -l app.kubernetes.io/part-of=phase5-services

# Check pod status
kubectl get pods -l app.kubernetes.io/part-of=phase5-services

# Check rollout status
kubectl rollout status deployment/recurring-tasks
kubectl rollout status deployment/reminder
kubectl rollout status deployment/notification
kubectl rollout status deployment/audit
```

### Test Services

```bash
# Port forward to service
kubectl port-forward svc/recurring-tasks 8001:8001

# Test health endpoint
curl http://localhost:8001/health
```

### Check Dapr Components

```bash
dapr components -k
```

Expected output:
```
NAME                NAMESPACE  TYPE                     VERSION  SCOPES  CREATED              AGE
kafka-pubsub        default    pubsub.kafka             v1               2026-02-09 10:00:00  1m
statestore          default    state.postgresql         v1               2026-02-09 10:00:00  1m
kubernetes-secrets  default    secretstores.kubernetes  v1               2026-02-09 10:00:00  1m
```

## Monitoring

### Resource Usage

```bash
# Check node resources
kubectl top nodes

# Check pod resources
kubectl top pods -l app.kubernetes.io/part-of=phase5-services
```

### Logs

```bash
# View logs for a service
kubectl logs -l app=recurring-tasks -c recurring-tasks --tail=50

# View Dapr sidecar logs
kubectl logs -l app=recurring-tasks -c daprd --tail=50

# Follow logs
kubectl logs -l app=audit -c audit -f
```

### Events

```bash
# Get recent events
kubectl get events --sort-by='.lastTimestamp' | grep phase5
```

## Troubleshooting

See [troubleshooting.md](../docs/troubleshooting.md) for common issues and solutions.

### Quick Diagnostics

```bash
# Check pod status
kubectl describe pod <pod-name>

# Check service endpoints
kubectl get endpoints

# Check secrets exist
kubectl get secrets

# Check Dapr components loaded
dapr components -k

# Test Kafka connectivity
kubectl run kafka-test --rm -it --image=busybox -- telnet <broker> 9092
```

## Architecture

### Services

```
┌─────────────────────┐
│  Recurring Tasks    │  Port 8001
│  Service            │  Consumes: task.created
└─────────────────────┘  Publishes: (none)

┌─────────────────────┐
│  Reminder Service   │  Port 8002
│                     │  Consumes: task.created, task.updated
└─────────────────────┘  Publishes: reminder.triggered

┌─────────────────────┐
│  Notification       │  Port 8003
│  Service            │  Consumes: reminder.triggered
└─────────────────────┘  Publishes: (none)

┌─────────────────────┐
│  Audit Service      │  Port 8004
│                     │  Consumes: task.*, reminder.*
└─────────────────────┘  Publishes: (none)
```

### Event Flow

```
Backend → Kafka (task.created) → Recurring Tasks Service
                                → Audit Service

Backend → Kafka (task.updated) → Reminder Service
                                → Audit Service

Reminder Service → Kafka (reminder.triggered) → Notification Service
                                               → Audit Service
```

## Resource Requirements

### Minikube (Development)

- **Total**: 1 CPU, 2 GB RAM
- **Per Service**: 100m CPU, 128 MB RAM (requests)

### Oracle OKE (Production)

- **Total**: 1 CPU, 2 GB RAM
- **Per Service**: 200m CPU, 256 MB RAM (requests)

### Free Tier Limits

- **OKE Always Free**: 2 OCPU, 12 GB RAM total
- **Phase V Services**: ~1 OCPU, 2 GB RAM
- **Existing Services**: ~1 OCPU, 6 GB RAM (estimated)
- **System Overhead**: ~0.5 OCPU, 3 GB RAM

## CI/CD Integration

This chart is designed to work with GitHub Actions. See `.github/workflows/phase5-deploy.yaml` for the CI/CD pipeline.

### GitHub Secrets Required

- `DOCKER_USERNAME`: Docker Hub username
- `DOCKER_PASSWORD`: Docker Hub password
- `OKE_CLUSTER_OCID`: OKE cluster OCID
- `OCI_REGION`: OCI region
- `OCI_AUTH_TOKEN`: OCI auth token
- `REDPANDA_BROKERS`: Redpanda Cloud brokers
- `REDPANDA_USERNAME`: Redpanda SASL username
- `REDPANDA_PASSWORD`: Redpanda SASL password
- `NEON_CONNECTION_STRING`: Neon PostgreSQL connection string

## Development

### Local Testing

```bash
# Lint chart
helm lint .

# Dry-run to see generated manifests
helm install phase5-services . --dry-run --debug

# Template chart
helm template phase5-services . -f values-minikube.yaml

# Validate manifests
helm template phase5-services . | kubectl apply --dry-run=client -f -
```

### Chart Structure

```
phase5-services/
├── Chart.yaml              # Chart metadata
├── values.yaml             # Default values
├── values-minikube.yaml    # Minikube overrides
├── values-oke.yaml         # OKE overrides
└── templates/
    ├── recurring-tasks-deployment.yaml
    ├── recurring-tasks-service.yaml
    ├── reminder-deployment.yaml
    ├── reminder-service.yaml
    ├── notification-deployment.yaml
    ├── notification-service.yaml
    ├── audit-deployment.yaml
    ├── audit-service.yaml
    ├── configmaps.yaml
    ├── secrets.yaml
    ├── dapr-components.yaml
    └── serviceaccount.yaml
```

## Support

- **Documentation**: See `docs/` directory
- **Issues**: Open an issue in the project repository
- **Dapr Docs**: https://docs.dapr.io/
- **Helm Docs**: https://helm.sh/docs/

## License

[Your License Here]

## Maintainers

- Todo Team <team@todo.example.com>
