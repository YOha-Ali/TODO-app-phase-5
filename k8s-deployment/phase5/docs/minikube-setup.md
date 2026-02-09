# Minikube Setup Guide - Phase V

This guide walks you through deploying Phase V services to Minikube for local development and testing.

## Prerequisites

- **Minikube**: v1.32.0 or later
- **kubectl**: v1.28.0 or later
- **Helm**: v3.13.0 or later
- **Dapr CLI**: v1.12.0 or later
- **Docker**: v24.0 or later
- **System Requirements**: 4 CPU cores, 8 GB RAM, 20 GB disk space

## Installation

### 1. Install Minikube

**macOS**:
```bash
brew install minikube
```

**Linux**:
```bash
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
```

**Windows**:
```powershell
choco install minikube
```

### 2. Install kubectl

```bash
# macOS
brew install kubectl

# Linux
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Windows
choco install kubernetes-cli
```

### 3. Install Helm

```bash
# macOS
brew install helm

# Linux
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Windows
choco install kubernetes-helm
```

### 4. Install Dapr CLI

```bash
# macOS/Linux
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Windows
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"
```

## Setup Steps

### Step 1: Start Minikube

```bash
# Start Minikube with sufficient resources
minikube start --cpus=4 --memory=8192 --disk-size=20g --kubernetes-version=v1.28.0

# Verify Minikube is running
minikube status
```

### Step 2: Enable Required Addons

```bash
# Enable ingress for external access
minikube addons enable ingress

# Enable metrics server for resource monitoring
minikube addons enable metrics-server

# Verify addons
minikube addons list
```

### Step 3: Initialize Dapr on Minikube

```bash
# Initialize Dapr in Kubernetes mode
dapr init -k

# Wait for Dapr components to be ready
kubectl wait --for=condition=ready pod -l app=dapr-operator -n dapr-system --timeout=300s
kubectl wait --for=condition=ready pod -l app=dapr-sidecar-injector -n dapr-system --timeout=300s
kubectl wait --for=condition=ready pod -l app=dapr-placement-server -n dapr-system --timeout=300s

# Verify Dapr installation
dapr status -k
```

Expected output:
```
NAME                   NAMESPACE    HEALTHY  STATUS   REPLICAS  VERSION  AGE  CREATED
dapr-operator          dapr-system  True     Running  1         1.12.0   30s  2026-02-09 10:00:00
dapr-sidecar-injector  dapr-system  True     Running  1         1.12.0   30s  2026-02-09 10:00:00
dapr-placement-server  dapr-system  True     Running  1         1.12.0   30s  2026-02-09 10:00:00
```

### Step 4: Set Up Local Dependencies

#### Option A: Use Local Kafka (Redpanda)

```bash
# Deploy Redpanda to Minikube
kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redpanda
  namespace: default
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redpanda
  template:
    metadata:
      labels:
        app: redpanda
    spec:
      containers:
      - name: redpanda
        image: redpandadata/redpanda:latest
        command:
          - redpanda
          - start
          - --smp
          - "1"
          - --memory
          - "1G"
          - --reserve-memory
          - "0M"
          - --overprovisioned
          - --node-id
          - "0"
          - --kafka-addr
          - "PLAINTEXT://0.0.0.0:19092"
          - --advertise-kafka-addr
          - "PLAINTEXT://redpanda:19092"
        ports:
        - containerPort: 19092
          name: kafka
---
apiVersion: v1
kind: Service
metadata:
  name: redpanda
  namespace: default
spec:
  type: ClusterIP
  ports:
  - port: 19092
    targetPort: 19092
    name: kafka
  selector:
    app: redpanda
EOF

# Wait for Redpanda to be ready
kubectl wait --for=condition=ready pod -l app=redpanda --timeout=300s
```

#### Option B: Use Redpanda Cloud (Free Tier)

Skip local Redpanda deployment and use your Redpanda Cloud credentials in secrets.

### Step 5: Create Kubernetes Secrets

```bash
# Create Kafka secrets (for local Redpanda)
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="redpanda.default.svc.cluster.local:19092" \
  --from-literal=username="" \
  --from-literal=password=""

# Create database secrets (use existing PostgreSQL or Neon)
kubectl create secret generic db-secrets \
  --from-literal=connectionString="postgresql://todo_user:todo_password@host.minikube.internal:5432/todo_db"

# Verify secrets
kubectl get secrets
```

**Note**: Replace `host.minikube.internal` with your actual database host if using external PostgreSQL.

### Step 6: Deploy Dapr Components

```bash
# Apply Dapr components
kubectl apply -f dapr/components/

# Verify components are loaded
dapr components -k
```

Expected output:
```
NAME                NAMESPACE  TYPE                     VERSION  SCOPES  CREATED              AGE
kafka-pubsub        default    pubsub.kafka             v1               2026-02-09 10:00:00  1m
statestore          default    state.postgresql         v1               2026-02-09 10:00:00  1m
kubernetes-secrets  default    secretstores.kubernetes  v1               2026-02-09 10:00:00  1m
```

### Step 7: Build Docker Images

```bash
# Configure Docker to use Minikube's Docker daemon
eval $(minikube docker-env)

# Build all service images
docker build -t todo/recurring-tasks:latest services/recurring-tasks/
docker build -t todo/reminder:latest services/reminder/
docker build -t todo/notification:latest services/notification/
docker build -t todo/audit:latest services/audit/

# Verify images
docker images | grep todo
```

### Step 8: Deploy Phase V Services with Helm

```bash
# Deploy using Minikube values
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --values k8s-deployment/phase5/helm/phase5-services/values-minikube.yaml \
  --wait --timeout 5m

# Verify deployment
kubectl get pods -l app.kubernetes.io/part-of=phase5-services
kubectl get services -l app.kubernetes.io/part-of=phase5-services
```

Expected output:
```
NAME                              READY   STATUS    RESTARTS   AGE
recurring-tasks-xxxxxxxxxx-xxxxx  2/2     Running   0          2m
reminder-xxxxxxxxxx-xxxxx         2/2     Running   0          2m
notification-xxxxxxxxxx-xxxxx     2/2     Running   0          2m
audit-xxxxxxxxxx-xxxxx            2/2     Running   0          2m
```

**Note**: Each pod has 2 containers (app + Dapr sidecar).

### Step 9: Verify Services are Healthy

```bash
# Check pod logs
kubectl logs -l app=recurring-tasks -c recurring-tasks --tail=50
kubectl logs -l app=reminder -c reminder --tail=50
kubectl logs -l app=notification -c notification --tail=50
kubectl logs -l app=audit -c audit --tail=50

# Check Dapr sidecar logs
kubectl logs -l app=recurring-tasks -c daprd --tail=50

# Test health endpoints
kubectl port-forward svc/recurring-tasks 8001:8001 &
curl http://localhost:8001/health
```

Expected response: `{"status": "healthy"}`

## Testing Event Flow

### Test 1: Publish a Test Event

```bash
# Publish a task.created event
dapr publish --publish-app-id test-app \
  --pubsub kafka-pubsub \
  --topic todo.tasks.created \
  --data '{
    "specversion": "1.0",
    "type": "com.todo.tasks.created",
    "source": "test",
    "id": "test-123",
    "time": "2026-02-09T10:00:00Z",
    "datacontenttype": "application/json",
    "subject": "tasks/1",
    "data": {
      "task_id": 1,
      "user_id": 1,
      "description": "Test task",
      "is_complete": false
    }
  }'
```

### Test 2: Verify Event was Consumed

```bash
# Check audit service logs (should show event received)
kubectl logs -l app=audit -c audit --tail=20

# Check recurring-tasks service logs
kubectl logs -l app=recurring-tasks -c recurring-tasks --tail=20
```

## Accessing Services

### Port Forwarding

```bash
# Forward recurring-tasks service
kubectl port-forward svc/recurring-tasks 8001:8001

# Forward reminder service
kubectl port-forward svc/reminder 8002:8002

# Forward notification service
kubectl port-forward svc/notification 8003:8003

# Forward audit service
kubectl port-forward svc/audit 8004:8004
```

### Minikube Service URLs

```bash
# Get service URLs
minikube service recurring-tasks --url
minikube service reminder --url
minikube service notification --url
minikube service audit --url
```

## Cleanup

### Uninstall Phase V Services

```bash
# Uninstall Helm release
helm uninstall phase5-services

# Delete Dapr components
kubectl delete -f dapr/components/

# Delete secrets
kubectl delete secret kafka-secrets db-secrets

# Delete local Redpanda (if deployed)
kubectl delete deployment redpanda
kubectl delete service redpanda
```

### Stop Minikube

```bash
# Stop Minikube
minikube stop

# Delete Minikube cluster (optional)
minikube delete
```

## Troubleshooting

See [troubleshooting.md](./troubleshooting.md) for common issues and solutions.

## Next Steps

- Test event publishing from existing backend
- Create recurring task definitions
- Test reminder scheduling
- Verify audit logs are being created
- Deploy to Oracle OKE (see [oke-setup.md](./oke-setup.md))
