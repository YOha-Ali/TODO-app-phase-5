# Quickstart: AI Chatbot Assistant

**Date**: 2026-01-25
**Status**: Final
**Input**: `plan.md`

This document provides instructions on how to run and interact with the AI Chatbot feature.

## Prerequisites

-   The full-stack application (Phase 2) must be running.
-   Backend must be running on `http://127.0.0.1:8000`.
-   Frontend must be running on `http://localhost:3000`.

## How to Use

1.  **Launch the Application**: Navigate to `http://localhost:3000` in your web browser and log in to the dashboard.

2.  **Open the Chatbot**: Click on the floating chat icon at the bottom-right of the dashboard. A chat window will appear.

3.  **Interact with the Assistant**: Type messages into the input box to chat with the "Witcher Assistant."

### Example Commands

-   **List all tasks**:
    -   `"list all my contracts"`
    -   `"what's on the board?"`

-   **Add a new task**:
    -   `"add a task to hunt a royal griffin"`
    -   `"new bounty: clear out the ghoul nest"`

-   **Update a task's status**:
    -   `"update task 1 to completed"`
    -   `"mark contract 2 as done"`

-   **Delete a task**:
    -   `"delete task 3"`
    -   `"remove contract 1"`

-   **General Chat**:
    -   `"hello"`
    -   `"who are you?"`

## Verification

-   After giving a task-related command (add, update, delete), observe the main task list on the dashboard. It should update immediately to reflect the change.
-   The chatbot should respond conversationally to your commands.
