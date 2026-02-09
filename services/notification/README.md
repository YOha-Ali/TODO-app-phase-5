# Notification Service

Microservice for delivering notifications to users. Consumes reminder.triggered events and delivers notifications via various channels.

## Overview

The Notification Service is part of Phase V of the Todo application. It provides:

- **Multi-Channel Delivery**: Supports in-app, email, SMS, and push notifications (in-app implemented)
- **Event-Driven**: Listens to `reminder.triggered` events from Kafka
- **Notification Management**: API for listing and marking notifications as read
- **Retry Logic**: Automatic retry for failed deliveries
- **Extensible Architecture**: Easy to add new notification channels

## Features

- ✅ In-app notification delivery
- ✅ Notification storage in PostgreSQL
- ✅ API for retrieving user notifications
- ✅ Mark notifications as read
- ✅ Retry logic for failed deliveries
- ✅ Health check endpoints for Kubernetes probes
- 🔜 Email notifications (future)
- 🔜 SMS notifications (future)
- 🔜 Push notifications (future)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Notification Service                        │
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   FastAPI    │───▶│   Channels   │───▶│  PostgreSQL  │  │
│  │ Event Handler│    │  (In-App,    │    │ (notifications│
│  │              │    │   Email, SMS)│    │   table)     │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                                                     │
│         ▼                                                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Dapr Sidecar                               │  │
│  │  - Kafka consumer (reminder.triggered)                │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## API Endpoints

### Notification Management

- `GET /notifications` - List notifications (with filters)
  - Query params: `user_id`, `delivery_status`, `limit`
- `GET /notifications/{id}` - Get a specific notification
- `PATCH /notifications/{id}/read` - Mark notification as read

### Health Checks

- `GET /health` - Liveness probe
- `GET /health/ready` - Readiness probe

### Event Consumption

- `GET /dapr/subscribe` - Dapr pubsub subscription configuration
- `POST /events/reminder-triggered` - Handle reminder.triggered events

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVICE_NAME` | Service name | `notification` |
| `ENVIRONMENT` | Environment | `development` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://...` |
| `DAPR_HTTP_PORT` | Dapr sidecar HTTP port | `3500` |
| `DAPR_GRPC_PORT` | Dapr sidecar gRPC port | `50001` |
| `DAPR_PUBSUB_NAME` | Dapr pubsub component name | `kafka-pubsub` |
| `KAFKA_TOPIC_REMINDER_TRIGGERED` | Reminder triggered topic | `todo.reminders.triggered` |
| `NOTIFICATION_CHANNELS` | Enabled channels | `["in_app"]` |
| `NOTIFICATION_RETRY_ATTEMPTS` | Max retry attempts | `3` |
| `NOTIFICATION_RETRY_DELAY` | Retry delay (seconds) | `5` |

## Database Schema

### notifications Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `user_id` | INTEGER | User to notify (indexed) |
| `task_id` | INTEGER | Related task ID (indexed) |
| `reminder_id` | INTEGER | Related reminder ID |
| `title` | VARCHAR | Notification title |
| `message` | TEXT | Notification message |
| `channel` | VARCHAR | Delivery channel (in_app/email/sms/push) |
| `delivery_status` | VARCHAR | pending/delivered/failed/read (indexed) |
| `retry_count` | INTEGER | Number of delivery attempts |
| `created_at` | TIMESTAMP | Creation timestamp |
| `delivered_at` | TIMESTAMP | Delivery timestamp |
| `read_at` | TIMESTAMP | Read timestamp |
| `error_message` | TEXT | Error message if failed |

## Usage Examples

### List User Notifications

```bash
# Get all notifications for user 123
curl http://localhost:8003/notifications?user_id=123

# Get unread notifications
curl http://localhost:8003/notifications?user_id=123&delivery_status=delivered

# Get latest 10 notifications
curl http://localhost:8003/notifications?user_id=123&limit=10
```

### Mark Notification as Read

```bash
curl -X PATCH http://localhost:8003/notifications/1/read
```

## Notification Channels

### In-App (Implemented)

In-app notifications are stored in the database and retrieved by the frontend.

**Delivery**: Immediate (stored in database)
**Retrieval**: Frontend polls `/notifications` endpoint or uses WebSocket

### Email (Future)

Email notifications will be sent via SMTP or email service API (SendGrid, AWS SES, etc.).

**Configuration**:
- SMTP server settings
- Email templates
- Sender address

### SMS (Future)

SMS notifications will be sent via Twilio or similar service.

**Configuration**:
- Twilio API credentials
- Phone number validation
- SMS templates

### Push (Future)

Push notifications will be sent to mobile devices via Firebase Cloud Messaging (FCM) or Apple Push Notification Service (APNS).

**Configuration**:
- FCM/APNS credentials
- Device token management
- Push notification templates

## Development

### Local Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost:5432/todo_db"
export DAPR_HTTP_PORT=3500
export DAPR_GRPC_PORT=50001

# Run with Dapr
dapr run --app-id notification --app-port 8000 --dapr-http-port 3500 --dapr-grpc-port 50001 -- python main.py
```

### Docker Build

```bash
# Build image
docker build -t todo/notification:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host:5432/todo_db" \
  todo/notification:latest
```

## Deployment

Deployed as part of the Phase V Helm chart:

```bash
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --values k8s-deployment/phase5/helm/phase5-services/values-oke.yaml
```

## Troubleshooting

### Notifications Not Being Created

**Check event consumption**:
```bash
kubectl logs <pod-name> -c notification | grep "reminder.triggered"
```

**Check database**:
```bash
psql $DATABASE_URL -c "SELECT * FROM notifications WHERE delivery_status='pending';"
```

### Notifications Not Being Delivered

**Check delivery logs**:
```bash
kubectl logs <pod-name> -c notification | grep "deliver"
```

**Check retry count**:
```bash
psql $DATABASE_URL -c "SELECT id, retry_count, error_message FROM notifications WHERE delivery_status='failed';"
```

## Future Enhancements

- [ ] WebSocket support for real-time notifications
- [ ] Email notification channel
- [ ] SMS notification channel
- [ ] Push notification channel
- [ ] Notification preferences per user
- [ ] Notification templates
- [ ] Batch notification delivery
- [ ] Notification analytics (open rate, click rate)

## License

[Your License Here]

## Maintainers

- Todo Team <team@todo.example.com>
