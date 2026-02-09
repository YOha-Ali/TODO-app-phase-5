# Oracle OKE Setup Guide - Phase V

This guide walks you through deploying Phase V services to Oracle Kubernetes Engine (OKE) using the Always Free tier.

## Prerequisites

- **Oracle Cloud Account**: Free tier account (sign up at https://cloud.oracle.com/free)
- **OCI CLI**: v3.0 or later
- **kubectl**: v1.28.0 or later
- **Helm**: v3.13.0 or later
- **Dapr CLI**: v1.12.0 or later
- **Docker Hub Account**: For storing container images

## Oracle Cloud Free Tier Resources

**OKE Always Free Tier**:
- 2 OCPU (ARM-based Ampere A1)
- 12 GB RAM
- 200 GB block storage
- 10 TB outbound data transfer per month

**Additional Free Services**:
- Neon PostgreSQL (free tier: 0.5 GB storage)
- Redpanda Cloud (free tier: 10 GB storage, 10 MB/s throughput)

## Setup Steps

### Step 1: Create OKE Cluster

#### 1.1 Log in to Oracle Cloud Console

Navigate to: https://cloud.oracle.com/

#### 1.2 Create OKE Cluster

1. Go to **Developer Services** → **Kubernetes Clusters (OKE)**
2. Click **Create Cluster**
3. Select **Quick Create** workflow
4. Configure cluster:
   - **Name**: `todo-oke-cluster`
   - **Kubernetes Version**: 1.28.x
   - **Visibility Type**: Public
   - **Shape**: VM.Standard.A1.Flex (Always Free)
   - **Node Count**: 2
   - **OCPUs per node**: 1
   - **Memory per node**: 6 GB
5. Click **Create Cluster**

Wait 10-15 minutes for cluster creation to complete.

#### 1.3 Configure kubectl Access

```bash
# Install OCI CLI
bash -c "$(curl -L https://raw.githubusercontent.com/oracle/oci-cli/master/scripts/install/install.sh)"

# Configure OCI CLI
oci setup config

# Get kubeconfig for your cluster
oci ce cluster create-kubeconfig \
  --cluster-id <your-cluster-ocid> \
  --file $HOME/.kube/config \
  --region <your-region> \
  --token-version 2.0.0

# Verify connection
kubectl cluster-info
kubectl get nodes
```

Expected output:
```
NAME                                STATUS   ROLES    AGE   VERSION
oke-node-pool-1-xxxxxxxxxx-xxxxx    Ready    node     5m    v1.28.0
oke-node-pool-1-xxxxxxxxxx-xxxxx    Ready    node     5m    v1.28.0
```

### Step 2: Install Dapr on OKE

```bash
# Initialize Dapr in Kubernetes mode
dapr init -k

# Wait for Dapr components to be ready
kubectl wait --for=condition=ready pod -l app=dapr-operator -n dapr-system --timeout=300s

# Verify Dapr installation
dapr status -k
```

### Step 3: Set Up External Services

#### 3.1 Create Neon PostgreSQL Database

1. Sign up at https://neon.tech/
2. Create a new project: `todo-production`
3. Create a database: `todo_db`
4. Copy the connection string (format: `postgresql://user:password@ep-xxx.region.aws.neon.tech/todo_db?sslmode=require`)

#### 3.2 Create Redpanda Cloud Cluster

1. Sign up at https://redpanda.com/try-redpanda
2. Create a new cluster: `todo-kafka-cluster`
3. Create SASL/SCRAM credentials
4. Copy bootstrap servers and credentials

#### 3.3 Run Database Migrations

```bash
# Install Alembic
pip install alembic psycopg2-binary

# Set database URL
export DATABASE_URL="<your-neon-connection-string>"

# Run migrations
cd database/migrations/phase5
alembic upgrade head
```

### Step 4: Create Kubernetes Secrets

```bash
# Create Kafka secrets (Redpanda Cloud)
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="<redpanda-bootstrap-servers>" \
  --from-literal=username="<sasl-username>" \
  --from-literal=password="<sasl-password>"

# Create database secrets (Neon PostgreSQL)
kubectl create secret generic db-secrets \
  --from-literal=connectionString="<neon-connection-string>"

# Verify secrets
kubectl get secrets
```

### Step 5: Deploy Dapr Components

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

### Step 6: Build and Push Docker Images

```bash
# Log in to Docker Hub
docker login

# Build and push all service images
export DOCKER_USERNAME="<your-docker-username>"
export IMAGE_TAG="v1.0.0"

# Build and push recurring-tasks service
docker build -t $DOCKER_USERNAME/todo-recurring-tasks:$IMAGE_TAG services/recurring-tasks/
docker push $DOCKER_USERNAME/todo-recurring-tasks:$IMAGE_TAG

# Build and push reminder service
docker build -t $DOCKER_USERNAME/todo-reminder:$IMAGE_TAG services/reminder/
docker push $DOCKER_USERNAME/todo-reminder:$IMAGE_TAG

# Build and push notification service
docker build -t $DOCKER_USERNAME/todo-notification:$IMAGE_TAG services/notification/
docker push $DOCKER_USERNAME/todo-notification:$IMAGE_TAG

# Build and push audit service
docker build -t $DOCKER_USERNAME/todo-audit:$IMAGE_TAG services/audit/
docker push $DOCKER_USERNAME/todo-audit:$IMAGE_TAG
```

### Step 7: Deploy Phase V Services with Helm

```bash
# Deploy using OKE values
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --values k8s-deployment/phase5/helm/phase5-services/values-oke.yaml \
  --set image.repository=$DOCKER_USERNAME \
  --set image.tag=$IMAGE_TAG \
  --wait --timeout 10m

# Verify deployment
kubectl get pods -l app.kubernetes.io/part-of=phase5-services
kubectl get services -l app.kubernetes.io/part-of=phase5-services
```

Expected output:
```
NAME                              READY   STATUS    RESTARTS   AGE
recurring-tasks-xxxxxxxxxx-xxxxx  2/2     Running   0          5m
reminder-xxxxxxxxxx-xxxxx         2/2     Running   0          5m
notification-xxxxxxxxxx-xxxxx     2/2     Running   0          5m
audit-xxxxxxxxxx-xxxxx            2/2     Running   0          5m
```

### Step 8: Verify Services are Healthy

```bash
# Check rollout status
kubectl rollout status deployment/recurring-tasks
kubectl rollout status deployment/reminder
kubectl rollout status deployment/notification
kubectl rollout status deployment/audit

# Check pod logs
kubectl logs -l app=recurring-tasks -c recurring-tasks --tail=50
kubectl logs -l app=audit -c audit --tail=50

# Test health endpoints
kubectl port-forward svc/recurring-tasks 8001:8001 &
curl http://localhost:8001/health
```

### Step 9: Configure CI/CD (GitHub Actions)

#### 9.1 Add GitHub Secrets

Go to your GitHub repository → Settings → Secrets and variables → Actions

Add the following secrets:
- `DOCKER_USERNAME`: Your Docker Hub username
- `DOCKER_PASSWORD`: Your Docker Hub password
- `OKE_CLUSTER_OCID`: Your OKE cluster OCID
- `OCI_REGION`: Your OCI region (e.g., `us-ashburn-1`)
- `OCI_AUTH_TOKEN`: Your OCI auth token
- `REDPANDA_BROKERS`: Redpanda Cloud bootstrap servers
- `REDPANDA_USERNAME`: Redpanda SASL username
- `REDPANDA_PASSWORD`: Redpanda SASL password
- `NEON_CONNECTION_STRING`: Neon PostgreSQL connection string

#### 9.2 Trigger Deployment

```bash
# Push to main branch to trigger deployment
git checkout main
git merge 004-advanced-cloud-deployment
git push origin main
```

GitHub Actions will automatically:
1. Build Docker images
2. Push images to Docker Hub
3. Deploy to OKE
4. Run smoke tests

## Resource Monitoring

### Monitor Resource Usage

```bash
# Check node resource usage
kubectl top nodes

# Check pod resource usage
kubectl top pods -l app.kubernetes.io/part-of=phase5-services

# Check resource quotas
kubectl describe resourcequota
```

### Set Up Resource Alerts

```bash
# Create resource quota (optional)
kubectl apply -f - <<EOF
apiVersion: v1
kind: ResourceQuota
metadata:
  name: phase5-quota
  namespace: default
spec:
  hard:
    requests.cpu: "1.5"
    requests.memory: "3Gi"
    limits.cpu: "2"
    limits.memory: "6Gi"
EOF
```

## Scaling Considerations

**Free Tier Constraints**:
- Total: 2 OCPU, 12 GB RAM
- Existing services: ~1 OCPU, 6 GB RAM (estimated)
- Phase V services: ~1 OCPU, 2 GB RAM (4 services × 0.25 CPU, 512 MB)
- System overhead: ~0.5 OCPU, 3 GB RAM

**Scaling Strategy**:
- Keep replicas at 1 for free tier
- Use horizontal pod autoscaling only if upgrading to paid tier
- Monitor resource usage and adjust limits as needed

## Cost Optimization

**Free Tier Best Practices**:
1. Use ARM-based Ampere A1 instances (Always Free)
2. Keep total resources under 2 OCPU, 12 GB RAM
3. Use Neon PostgreSQL free tier (0.5 GB storage)
4. Use Redpanda Cloud free tier (10 GB storage)
5. Monitor outbound data transfer (10 TB/month limit)

**Estimated Monthly Cost**: $0 (within free tier limits)

## Backup and Disaster Recovery

### Database Backups

Neon PostgreSQL provides automatic backups (7-day retention on free tier).

### Kubernetes Backups

```bash
# Export all Kubernetes resources
kubectl get all -o yaml > backup-$(date +%Y%m%d).yaml

# Export secrets (encrypted)
kubectl get secrets -o yaml > secrets-backup-$(date +%Y%m%d).yaml
```

### Disaster Recovery Plan

1. **Database**: Restore from Neon backup
2. **Kubernetes**: Recreate cluster and apply backup YAML
3. **Secrets**: Recreate from secure storage (1Password, Vault, etc.)
4. **Images**: Pull from Docker Hub

## Cleanup

### Uninstall Phase V Services

```bash
# Uninstall Helm release
helm uninstall phase5-services

# Delete Dapr components
kubectl delete -f dapr/components/

# Delete secrets
kubectl delete secret kafka-secrets db-secrets
```

### Delete OKE Cluster

1. Go to Oracle Cloud Console
2. Navigate to **Developer Services** → **Kubernetes Clusters (OKE)**
3. Select your cluster
4. Click **Delete**
5. Confirm deletion

**Warning**: This will delete all resources in the cluster.

## Troubleshooting

See [troubleshooting.md](./troubleshooting.md) for common issues and solutions.

## Next Steps

- Set up monitoring with Prometheus/Grafana
- Configure log aggregation with Loki
- Set up alerting for critical errors
- Implement backup automation
- Test disaster recovery procedures
