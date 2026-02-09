# Quickstart Guide: Phase V - Advanced Cloud Deployment

**Feature**: Phase V - Advanced Cloud Deployment
**Date**: 2026-02-09
**Audience**: Developers setting up local development environment

## Overview

This guide walks you through setting up Phase V services locally using Minikube, Dapr, and Docker Compose. By the end, you'll have all 4 new microservices running alongside the existing backend and frontend.

---

## Prerequisites

### Required Software

- **Docker Desktop** 24+ (with Kubernetes enabled)
- **Minikube** 1.32+ (alternative to Docker Desktop Kubernetes)
- **kubectl** 1.28+
- **Helm** 3.13+
- **Dapr CLI** 1.12+
- **Python** 3.11+
- **Node.js** 18+ (for frontend, already installed)
- **Git** (for cloning repository)

### Installation Commands

```bash
# Install Minikube (Windows)
choco install minikube

# Install kubectl
choco install kubernetes-cli

# Install Helm
choco install kubernetes-helm

# Install Dapr CLI
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"

# Verify installations
minikube version
kubectl version --client
helm version
dapr version
```

---

## Step 1: Start Minikube

```bash
# Start Minikube with sufficient resources
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify Minikube is running
minikube status

# Enable ingress addon (for LoadBalancer services)
minikube addons enable ingress
```

---

## Step 2: Initialize Dapr on Kubernetes

```bash
# Initialize Dapr on Kubernetes cluster
dapr init --kubernetes --wait

# Verify Dapr installation
dapr status -k

# Expected output:
#   NAME                   NAMESPACE    HEALTHY  STATUS   REPLICAS  VERSION  AGE  CREATED
#   dapr-sidecar-injector  dapr-system  True     Running  1         1.12.0   15s  2026-02-09 10:00.00
#   dapr-sentry            dapr-system  True     Running  1         1.12.0   15s  2026-02-09 10:00.00
#   dapr-operator          dapr-system  True     Running  1         1.12.0   15s  2026-02-09 10:00.00
#   dapr-placement         dapr-system  True     Running  1         1.12.0   15s  2026-02-09 10:00.00
```

---

## Step 3: Set Up Redpanda Cloud (Kafka)

### Option A: Use Redpanda Cloud Free Tier (Recommended for Cloud-like Experience)

1. Sign up at https://redpanda.com/try-redpanda
2. Create a free cluster
3. Create topics:
   - `todo.tasks.created`
   - `todo.tasks.updated`
   - `todo.tasks.completed`
   - `todo.tasks.deleted`
   - `todo.reminders.scheduled`
   - `todo.reminders.triggered`
4. Get connection details (bootstrap servers, SASL credentials)
5. Create Kubernetes secret:

```bash
kubectl create secret generic kafka-secrets \
  --from-literal=username=<your-username> \
  --from-literal=password=<your-password> \
  --from-literal=brokers=<bootstrap-servers>
```

### Option B: Use Local Redpanda (Docker Compose)

```bash
# Create docker-compose.yaml for local Redpanda
cat > docker-compose-redpanda.yaml <<EOF
version: '3'
services:
  redpanda:
    image: redpandadata/redpanda:latest
    command:
      - redpanda start
      - --smp 1
      - --overprovisioned
      - --kafka-addr internal://0.0.0.0:9092,external://0.0.0.0:19092
      - --advertise-kafka-addr internal://redpanda:9092,external://localhost:19092
    ports:
      - "19092:19092"
      - "9644:9644"
EOF

# Start Redpanda
docker-compose -f docker-compose-redpanda.yaml up -d

# Create Kubernetes secret for local Redpanda
kubectl create secret generic kafka-secrets \
  --from-literal=username="" \
  --from-literal=password="" \
  --from-literal=brokers="host.minikube.internal:19092"
```

---

## Step 4: Set Up PostgreSQL Database

### Option A: Use Existing Neon PostgreSQL (Recommended)

```bash
# Create Kubernetes secret with existing database connection string
kubectl create secret generic db-secrets \
  --from-literal=connectionString="postgresql://user:password@host/database"
```

### Option B: Use Local PostgreSQL (Docker Compose)

```bash
# Create docker-compose.yaml for local PostgreSQL
cat > docker-compose-postgres.yaml <<EOF
version: '3'
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: todo_user
      POSTGRES_PASSWORD: todo_password
      POSTGRES_DB: todo_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
EOF

# Start PostgreSQL
docker-compose -f docker-compose-postgres.yaml up -d

# Create Kubernetes secret
kubectl create secret generic db-secrets \
  --from-literal=connectionString="postgresql://todo_user:todo_password@host.minikube.internal:5432/todo_db"
```

---

## Step 5: Run Database Migrations

```bash
# Navigate to database migrations directory
cd database/migrations/phase5

# Install Alembic (if not already installed)
pip install alembic sqlmodel psycopg2-binary

# Run migrations
alembic upgrade head

# Verify tables created
psql <connection-string> -c "\dt"
# Expected: recurring_task_definitions, reminder_schedules, notifications, audit_log_entries
```

---

## Step 6: Deploy Dapr Components

```bash
# Apply Dapr components to Kubernetes
kubectl apply -f dapr/components/

# Verify components
dapr components -k

# Expected output:
#   NAME              TYPE              VERSION  SCOPES  CREATED              AGE
#   kafka-pubsub      pubsub.kafka      v1               2026-02-09 10:05.00  5s
#   statestore        state.postgresql  v1               2026-02-09 10:05.00  5s
#   kubernetes-secrets secretstores.kubernetes v1        2026-02-09 10:05.00  5s
```

---

## Step 7: Build Docker Images for Phase V Services

```bash
# Build all service images
cd services

# Recurring Tasks Service
docker build -t todo-recurring-tasks:local ./recurring-tasks

# Reminder Service
docker build -t todo-reminder:local ./reminder

# Notification Service
docker build -t todo-notification:local ./notification

# Audit Service
docker build -t todo-audit:local ./audit

# Load images into Minikube
minikube image load todo-recurring-tasks:local
minikube image load todo-reminder:local
minikube image load todo-notification:local
minikube image load todo-audit:local
```

---

## Step 8: Deploy Phase V Services with Helm

```bash
# Navigate to Helm chart directory
cd k8s-deployment/phase5/helm/phase5-services

# Install Helm chart (Minikube values)
helm install phase5-services . \
  --values values-minikube.yaml \
  --set image.tag=local

# Verify deployment
kubectl get pods

# Expected output:
#   NAME                                    READY   STATUS    RESTARTS   AGE
#   recurring-tasks-service-xxx             2/2     Running   0          30s
#   reminder-service-xxx                    2/2     Running   0          30s
#   notification-service-xxx                2/2     Running   0          30s
#   audit-service-xxx                       2/2     Running   0          30s

# Check Dapr sidecars are injected (2/2 means app + sidecar)
```

---

## Step 9: Extend Existing Backend with Event Publishing

```bash
# Navigate to backend directory
cd backend

# Install new dependencies
pip install dapr dapr-ext-fastapi

# The event publishing module is already created in backend/events/
# No code changes needed - event hooks are automatically registered

# Restart backend (if running)
# The backend will now publish events to Kafka via Dapr
```

---

## Step 10: Verify End-to-End Flow

### Test Task Creation Event Flow

```bash
# Port-forward backend service
kubectl port-forward svc/backend-service 8000:8000

# Create a task via existing API
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"description": "Test task", "user_id": 1}'

# Check audit service received the event
kubectl port-forward svc/audit-service 8004:8004
curl http://localhost:8004/audit-logs?user_id=1

# Expected: Audit log entry for task creation
```

### Test Recurring Task Creation

```bash
# Port-forward recurring tasks service
kubectl port-forward svc/recurring-tasks-service 8001:8001

# Create a recurring task definition
curl -X POST http://localhost:8001/recurring-tasks \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "template_description": "Daily standup",
    "cron_expression": "0 9 * * *",
    "start_date": "2026-02-10T00:00:00Z"
  }'

# Wait for scheduled time or check logs
kubectl logs -l app=recurring-tasks-service -c recurring-tasks-service

# Expected: Task instance created at scheduled time
```

### Test Reminder Flow

```bash
# Port-forward reminder service
kubectl port-forward svc/reminder-service 8002:8002

# Create a reminder for a task with due date
curl -X POST http://localhost:8002/reminders \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": 1,
    "user_id": 1,
    "due_date": "2026-02-10T18:00:00Z",
    "reminder_offsets": ["1h"]
  }'

# Check notification service
kubectl port-forward svc/notification-service 8003:8003
curl http://localhost:8003/notifications?user_id=1

# Expected: Notification created when reminder triggers
```

---

## Step 11: Access Services

### Service URLs (with port-forwarding)

```bash
# Backend (existing)
kubectl port-forward svc/backend-service 8000:8000
# http://localhost:8000

# Frontend (existing)
kubectl port-forward svc/frontend-service 3000:3000
# http://localhost:3000

# Recurring Tasks Service
kubectl port-forward svc/recurring-tasks-service 8001:8001
# http://localhost:8001

# Reminder Service
kubectl port-forward svc/reminder-service 8002:8002
# http://localhost:8002

# Notification Service
kubectl port-forward svc/notification-service 8003:8003
# http://localhost:8003

# Audit Service
kubectl port-forward svc/audit-service 8004:8004
# http://localhost:8004
```

---

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods

# Describe pod for events
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name> -c <container-name>

# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd
```

### Dapr Components Not Working

```bash
# Check component status
dapr components -k

# Check component logs
kubectl logs -n dapr-system -l app=dapr-operator

# Verify secrets exist
kubectl get secrets
```

### Kafka Connection Issues

```bash
# Test Kafka connectivity from within cluster
kubectl run kafka-test --rm -it --image=confluentinc/cp-kafka:latest -- bash
kafka-console-producer --broker-list <brokers> --topic test

# Check Dapr pubsub component
kubectl describe component kafka-pubsub
```

### Database Connection Issues

```bash
# Test database connectivity
kubectl run psql-test --rm -it --image=postgres:15-alpine -- psql <connection-string>

# Check if migrations ran
psql <connection-string> -c "SELECT * FROM alembic_version;"
```

---

## Development Workflow

### Making Changes to Services

```bash
# 1. Make code changes in services/<service-name>/

# 2. Rebuild Docker image
docker build -t todo-<service-name>:local ./services/<service-name>

# 3. Load into Minikube
minikube image load todo-<service-name>:local

# 4. Restart deployment
kubectl rollout restart deployment <service-name>-service

# 5. Check logs
kubectl logs -f deployment/<service-name>-service -c <service-name>-service
```

### Running Tests Locally

```bash
# Unit tests (without Kubernetes)
cd services/<service-name>
pytest tests/unit/

# Integration tests (with Docker Compose)
docker-compose -f docker-compose-test.yaml up --abort-on-container-exit
```

---

## Cleanup

```bash
# Uninstall Helm chart
helm uninstall phase5-services

# Delete Dapr components
kubectl delete -f dapr/components/

# Delete secrets
kubectl delete secret kafka-secrets db-secrets

# Stop Minikube
minikube stop

# Delete Minikube cluster (optional)
minikube delete

# Stop Docker Compose services
docker-compose -f docker-compose-redpanda.yaml down
docker-compose -f docker-compose-postgres.yaml down
```

---

## Next Steps

1. **Explore APIs**: Use the OpenAPI specs in `contracts/` to explore service APIs
2. **Run Tests**: Execute integration tests to verify end-to-end flows
3. **Monitor Services**: Use `kubectl logs` and Dapr dashboard for observability
4. **Deploy to OKE**: Follow `k8s-deployment/phase5/docs/oke-setup.md` for cloud deployment

---

**Quickstart Status**: ✅ Complete
**Estimated Setup Time**: 30-45 minutes
**Support**: See `k8s-deployment/phase5/docs/troubleshooting.md` for common issues
