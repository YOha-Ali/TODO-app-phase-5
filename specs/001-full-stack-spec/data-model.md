# Data Models

This document defines the core data entities for the VOID-TASK application, based on the `spec.md`.

## User Entity

Represents an application user.

| Field           | Type    | Constraints                  | Description                           |
|-----------------|---------|------------------------------|---------------------------------------|
| `id`            | Integer | Primary Key, Auto-incrementing | Unique identifier for the user.       |
| `email`         | String  | Not Null, Unique, Indexed    | The user's email address, used for login. |
| `hashed_password`| String  | Not Null                     | The user's hashed password for security. |

## Task Entity

Represents a single to-do item.

| Field         | Type    | Constraints                  | Description                               |
|---------------|---------|------------------------------|-------------------------------------------|
| `id`          | Integer | Primary Key, Auto-incrementing | Unique identifier for the task.           |
| `title`       | String  | Not Null, Indexed            | The main title or name of the task.       |
| `is_complete` | Boolean | Not Null, Default: `false`   | The completion status of the task.        |
| `user_id`     | Integer | Foreign Key to `User.id`     | Links the task to its owner.              |

## Relationships

- A **User** can have **many Tasks**.
- A **Task** belongs to exactly **one User**.