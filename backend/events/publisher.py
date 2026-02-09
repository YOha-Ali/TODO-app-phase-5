"""
Dapr Pubsub Client Wrapper for Event Publishing

This module provides a wrapper around the Dapr Python SDK for publishing
events to Kafka via Dapr pubsub component.

Usage:
    from backend.events.publisher import EventPublisher

    publisher = EventPublisher()
    await publisher.publish_event(topic="todo.tasks.created", event=cloud_event)
"""

import logging
from typing import Optional

from dapr.clients import DaprClient
from dapr.clients.exceptions import DaprInternalError

from .schemas import CloudEvent, Topic

logger = logging.getLogger(__name__)


class EventPublisher:
    """
    Wrapper for Dapr pubsub client with error handling and logging.

    This class provides a simplified interface for publishing CloudEvents
    to Kafka via Dapr pubsub component. It handles connection management,
    error handling, and logging.
    """

    def __init__(
        self,
        pubsub_name: str = "kafka-pubsub",
        dapr_grpc_port: Optional[int] = None
    ):
        """
        Initialize the event publisher.

        Args:
            pubsub_name: Name of the Dapr pubsub component (default: kafka-pubsub)
            dapr_grpc_port: Dapr sidecar gRPC port (default: 50001, auto-detected)
        """
        self.pubsub_name = pubsub_name
        self.dapr_grpc_port = dapr_grpc_port
        self._client: Optional[DaprClient] = None

    def _get_client(self) -> DaprClient:
        """
        Get or create Dapr client instance.

        Returns:
            DaprClient instance
        """
        if self._client is None:
            if self.dapr_grpc_port:
                self._client = DaprClient(f"localhost:{self.dapr_grpc_port}")
            else:
                self._client = DaprClient()
        return self._client

    async def publish_event(
        self,
        topic: str,
        event: CloudEvent,
        metadata: Optional[dict] = None
    ) -> bool:
        """
        Publish a CloudEvent to the specified topic.

        This method uses fire-and-forget semantics. Failures are logged but
        do not raise exceptions to avoid blocking task operations.

        Args:
            topic: Kafka topic name (e.g., "todo.tasks.created")
            event: CloudEvent to publish
            metadata: Optional metadata for Dapr pubsub

        Returns:
            True if published successfully, False otherwise
        """
        try:
            client = self._get_client()

            # Convert CloudEvent to dict for Dapr
            event_data = event.model_dump(exclude_none=True)

            # Publish to Dapr pubsub
            client.publish_event(
                pubsub_name=self.pubsub_name,
                topic_name=topic,
                data=event_data,
                data_content_type="application/json",
                metadata=metadata or {}
            )

            logger.info(
                f"Published event to topic '{topic}': "
                f"type={event.type}, id={event.id}, subject={event.subject}"
            )
            return True

        except DaprInternalError as e:
            logger.error(
                f"Dapr internal error publishing event to topic '{topic}': {e}",
                exc_info=True
            )
            return False

        except Exception as e:
            logger.error(
                f"Unexpected error publishing event to topic '{topic}': {e}",
                exc_info=True
            )
            return False

    async def publish_task_event(
        self,
        event: CloudEvent,
        partition_key: Optional[str] = None
    ) -> bool:
        """
        Publish a task-related event with automatic topic routing.

        This is a convenience method that automatically determines the topic
        based on the event type and sets the partition key for ordering.

        Args:
            event: CloudEvent to publish
            partition_key: Optional partition key (defaults to task_id from subject)

        Returns:
            True if published successfully, False otherwise
        """
        # Map event type to topic
        topic_map = {
            "com.todo.tasks.created": Topic.TASK_CREATED,
            "com.todo.tasks.updated": Topic.TASK_UPDATED,
            "com.todo.tasks.completed": Topic.TASK_COMPLETED,
            "com.todo.tasks.deleted": Topic.TASK_DELETED,
        }

        topic = topic_map.get(event.type)
        if not topic:
            logger.error(f"Unknown event type: {event.type}")
            return False

        # Extract partition key from subject if not provided
        # Subject format: "tasks/123" -> partition_key: "123"
        if not partition_key and event.subject:
            try:
                partition_key = event.subject.split("/")[-1]
            except Exception:
                pass

        # Add partition key to metadata for Kafka ordering
        metadata = {}
        if partition_key:
            metadata["partitionKey"] = partition_key

        return await self.publish_event(topic, event, metadata)

    def close(self):
        """Close the Dapr client connection."""
        if self._client:
            self._client.close()
            self._client = None
            logger.info("Dapr client connection closed")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


# Singleton instance for dependency injection
_publisher_instance: Optional[EventPublisher] = None


def get_event_publisher() -> EventPublisher:
    """
    Get or create singleton EventPublisher instance.

    This function is designed for FastAPI dependency injection:

    Example:
        @app.post("/tasks")
        async def create_task(
            task: Task,
            publisher: EventPublisher = Depends(get_event_publisher)
        ):
            # Use publisher
            await publisher.publish_task_event(event)

    Returns:
        EventPublisher instance
    """
    global _publisher_instance
    if _publisher_instance is None:
        _publisher_instance = EventPublisher()
    return _publisher_instance
