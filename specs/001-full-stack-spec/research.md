# Research & Decisions for "Fix DB and Implement Edit Task"

This document records the decisions made to resolve ambiguities identified during the planning phase.

## 1. Database Technology for Immediate Fix

- **Decision**: All immediate fixes will target the existing **SQLite** database implementation.
- **Rationale**: The user's request is to solve a specific error, `sqlite3.OperationalError: no such table: task`, which is directly related to the current SQLite setup. The constitutional goal of using Neon Serverless PostgreSQL is a larger architectural objective and is out of scope for this bug-fixing and feature-implementation task. Prioritizing the fix on the existing setup is the most direct path to resolving the user's issue.
- **Alternatives considered**: Pausing the fix to conduct a full migration to PostgreSQL. This was rejected as it would unnecessarily delay the resolution of the immediate problem and expand the scope of the request significantly.

## 2. Testing Strategy

- **Decision**: The definition of a formal testing strategy is deferred.
- **Rationale**: The user's request is focused on implementing and fixing backend and frontend functionality. While unit and integration tests are crucial for long-term project health, they are not a prerequisite for making the requested features operational.
- **Alternatives considered**: None, as this is out of scope for the current task.