# Quickstart Guide: VOID-TASK

This guide provides instructions to set up and run the VOID-TASK application locally.

## Prerequisites

- Node.js (v18 or later)
- Python (v3.9 or later)
- `pip` and `venv` for Python package management

## Backend Setup (FastAPI)

1.  **Navigate to the backend directory:**
    ```bash
    cd backend
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    ```

3.  **Activate the virtual environment:**
    - On Windows:
      ```bash
      .\venv\Scripts\activate
      ```
    - On macOS/Linux:
      ```bash
      source venv/bin/activate
      ```

4.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Run the backend server:**
    The server will run on `http://127.0.0.1:8000`.
    ```bash
    uvicorn src.main:app --reload
    ```
    The backend will automatically create the `database.db` SQLite file on startup.

## Frontend Setup (Next.js)

1.  **Navigate to the frontend directory:**
    (From the project root)
    ```bash
    cd frontend
    ```

2.  **Install dependencies:**
    ```bash
    npm install
    ```

3.  **Run the frontend development server:**
    The application will be available at `http://localhost:3000`.
    ```bash
    npm run dev
    ```

## Accessing the Application

- **Web App**: Open your browser and go to `http://localhost:3000`.
- **API Docs**: With the backend running, access the interactive API documentation at `http://127.0.0.1:8000/docs`.