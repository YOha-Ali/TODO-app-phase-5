# Dapr Components for Phase V

This directory contains Dapr component configurations for Phase V services.

## Components

### 1. Kafka Pubsub (`pubsub-kafka.yaml`)

**Purpose**: Event streaming via Kafka/Redpanda Cloud

**Configuration**:
- **Type**: `pubsub.kafka`
- **Broker**: Redpanda Cloud (configured via Kubernetes secret)
- **Authentication**: SASL/SCRAM-SHA-256
- **Max Message Size**: 1 MB
- **Consumer Group**: `phase5-services`

**Topics**:
- `todo.tasks.created`
- `todo.tasks.updated`
- `todo.tasks.completed`
- `todo.tasks.deleted`
- `todo.reminders.scheduled`
- `todo.reminders.triggered`

**Required Secret**: `kafka-secrets` with keys:
- `brokers`: Kafka bootstrap servers (e.g., `broker.redpanda.cloud:9092`)
- `username`: SASL username
- `password`: SASL password

### 2. PostgreSQL State Store (`statestore-postgres.yaml`)

**Purpose**: Distributed state management for services

**Configuration**:
- **Type**: `state.postgresql`
- **Connection**: Via Kubernetes secret
- **Table**: `dapr_state`
- **Cleanup Interval**: 1 hour

**Use Cases**:
- Recurring tasks service: Track last execution time
- Reminder service: Track reminder delivery status
- Notification service: Track notification read status

**Required Secret**: `db-secrets` with key:
- `connectionString`: PostgreSQL connection string

### 3. Kubernetes Secrets (`secrets-kubernetes.yaml`)

**Purpose**: Secret management via Kubernetes native secrets

**Configuration**:
- **Type**: `secretstores.kubernetes`
- **Scope**: Default namespace

**Managed Secrets**:
- `kafka-secrets`: Kafka/Redpanda Cloud credentials
- `db-secrets`: Database connection string

## Deployment

### Local (Minikube)

```bash
# Create secrets first
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="localhost:19092" \
  --from-literal=username="" \
  --from-literal=password=""

kubectl create secret generic db-secrets \
  --from-literal=connectionString="postgresql://user:pass@host:5432/db"

# Apply Dapr components
kubectl apply -f dapr/components/

# Verify components
dapr components -k
```

### Cloud (Oracle OKE)

```bash
# Create secrets with actual Redpanda Cloud credentials
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="<redpanda-bootstrap-servers>" \
  --from-literal=username="<sasl-username>" \
  --from-literal=password="<sasl-password>"

kubectl create secret generic db-secrets \
  --from-literal=connectionString="<neon-connection-string>"

# Apply Dapr components
kubectl apply -f dapr/components/

# Verify components
dapr components -k
```

## Testing

### Test Kafka Pubsub

```bash
# Publish a test event
dapr publish --publish-app-id test-app \
  --pubsub kafka-pubsub \
  --topic todo.tasks.created \
  --data '{"task_id": 1, "description": "Test task"}'
```

### Test State Store

```bash
# Save state
dapr invoke --app-id test-app \
  --method /v1.0/state/statestore \
  --data '[{"key":"test","value":"hello"}]'

# Get state
dapr invoke --app-id test-app \
  --method /v1.0/state/statestore/test
```

## Troubleshooting

### Kafka Connection Issues

1. Verify secret exists: `kubectl get secret kafka-secrets`
2. Check broker connectivity: `telnet <broker> 9092`
3. Verify SASL credentials are correct
4. Check Dapr sidecar logs: `kubectl logs <pod> -c daprd`

### State Store Issues

1. Verify database connection string is correct
2. Check if `dapr_state` table exists in database
3. Verify database user has CREATE TABLE permissions
4. Check Dapr sidecar logs for connection errors

### Component Not Loading

1. Verify component YAML syntax: `kubectl apply --dry-run=client -f <file>`
2. Check Dapr operator logs: `kubectl logs -n dapr-system -l app=dapr-operator`
3. Verify namespace matches deployment namespace
4. Ensure Dapr is initialized: `dapr status -k`

## References

- [Dapr Kafka Pubsub](https://docs.dapr.io/reference/components-reference/supported-pubsub/setup-apache-kafka/)
- [Dapr PostgreSQL State Store](https://docs.dapr.io/reference/components-reference/supported-state-stores/setup-postgresql/)
- [Dapr Kubernetes Secrets](https://docs.dapr.io/reference/components-reference/supported-secret-stores/kubernetes-secret-store/)
