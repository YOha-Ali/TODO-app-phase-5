# Implementation Plan: Local Kubernetes Deployment

**Branch**: `003-local-k8s-deployment` | **Date**: 2026-02-05 | **Spec**: specs/003-local-k8s-deployment/spec.md
**Input**: Feature specification from `specs/003-local-k8s-deployment/spec.md`

## Summary

The primary objective for Phase IV is to automate the deployment of the existing full-stack Todo Chatbot application (frontend and backend) to a local Minikube Kubernetes cluster. This will be achieved using AI-driven tools for containerization (Gordon), Kubernetes manifest generation and validation (kubectl-ai), and Helm for packaging and deployment.

## Technical Context

**Language/Version**: Python 3.9+ (backend), Node.js (frontend)
**Primary Dependencies**: Docker, Minikube, kubectl-ai, kagent, Helm
**Storage**: Existing SQLite databases (`todo.db`, `database.db`) for backend will be mounted or managed as part of deployment.
**Testing**: Minikube deployment validation via `kubectl` commands and `kubectl-ai`, network connectivity tests for frontend and backend.
**Target Platform**: Minikube (local Kubernetes cluster)
**Project Type**: Web application (Frontend + Backend)
**Performance Goals**: Deployment time under 10 minutes to a fresh Minikube cluster. Deployed applications should be fully responsive.
**Constraints**:
- Existing application logic from Phase 2 & 3 MUST NOT be changed.
- Only deployment-related artifacts will be produced.
- All containerization and Kubernetes manifests MUST be AI-generated (no manual coding).
- Helm charts MUST be used for both frontend and backend deployments.
- The final system MUST run fully on Minikube locally.
**Scale/Scope**: This plan focuses on a local deployment for development and testing purposes.

## Constitution Check

*GATE: Must pass before any deployment artifacts are generated.*

- [X] **IaC Tooling**: Are we using Gordon, kubectl-ai, and kagent for all automation? (Yes, explicitly defined in the plan)
- [X] **Helm Charts**: Is the deployment structured using Helm charts for both frontend and backend? (Yes, core part of the plan)
- [X] **Target Environment**: Is Minikube the designated local deployment target? (Yes, explicitly stated)
- [X] **Application Immutability**: Does the plan avoid any changes to the existing application source code? (Yes, explicitly stated as a constraint)
- [X] **Workflow Adherence**: Does the plan follow the Spec → Plan → Tasks → Implementation workflow? (Yes, this document is the 'Plan' phase)

## Project Structure

The project structure for deployment artifacts will be organized under the `specs/003-local-k8s-deployment` directory, alongside the `spec.md` and `plan.md`.

```text
specs/003-local-k8s-deployment/
├── spec.md                # Feature Specification
├── plan.md                # This file (Implementation Plan)
├── Dockerfiles/           # Directory for AI-generated Dockerfiles
│   ├── frontend/
│   │   └── Dockerfile
│   └── backend/
│       └── Dockerfile
├── helm/                  # Directory for AI-generated Helm charts
│   ├── frontend-chart/
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   ├── templates/
│   │   │   ├── deployment.yaml
│   │   │   └── service.yaml
│   │   └── ...
│   └── backend-chart/
│       ├── Chart.yaml
│       ├── values.yaml
│       ├── templates/
│       │   ├── deployment.yaml
│       │   └── service.yaml
│       └── ...
└── checklists/
    └── requirements.md    # Spec quality checklist
```

## Preparation

This section outlines the initial setup required before proceeding with containerization and deployment.

1.  **Ensure Docker Desktop with AI (Gordon) enabled**: Verify that Docker Desktop is installed and running, with the Gordon AI agent integrated and accessible.
2.  **Install Minikube**: Install Minikube on the local machine.
3.  **Install kubectl-ai**: Install the `kubectl-ai` plugin for Kubernetes interactions.
4.  **Install kagent**: Install `kagent` for cluster intelligence and monitoring.
5.  **Install Helm**: Install the Helm client for managing Kubernetes applications.

## Containerization Steps

This section details the process of containerizing the frontend and backend applications using AI.

1.  **Generate Dockerfiles**: Utilize Docker AI Agent (Gordon) to analyze the frontend and backend codebases (located in `frontend/` and `backend/` respectively) and generate optimized `Dockerfile`s for each.
    *   Command: `Gordon generate Dockerfile --path frontend/`
    *   Command: `Gordon generate Dockerfile --path backend/`
2.  **Build Docker Images**: Build the Docker images for both frontend and backend applications using the generated `Dockerfile`s.
    *   Command: `docker build -t todo-frontend:latest -f Dockerfiles/frontend/Dockerfile frontend/`
    *   Command: `docker build -t todo-backend:latest -f Dockerfiles/backend/Dockerfile backend/`
3.  **Load Images into Minikube Docker Daemon**: Push the built images into the Minikube internal Docker registry to make them available within the cluster.
    *   Command: `minikube image load todo-frontend:latest`
    *   Command: `minikube image load todo-backend:latest`

## Helm Chart Generation

This section describes the creation of Helm charts using `kubectl-ai` for Kubernetes manifest generation.

1.  **Create Helm Chart Structure**: Initialize two new Helm charts, `frontend-chart` and `backend-chart`.
    *   Command: `helm create helm/frontend-chart`
    *   Command: `helm create helm/backend-chart`
2.  **Auto-generate Kubernetes Manifests**: Use `kubectl-ai` to generate the necessary Kubernetes resources (Deployment, Service, Ingress if applicable) for both frontend and backend within their respective Helm charts.
    *   **Frontend-chart**:
        *   Generate `deployment.yaml`: `kubectl-ai create deployment todo-frontend --image=todo-frontend:latest --port=3000 --helm-chart=helm/frontend-chart/templates/deployment.yaml`
        *   Generate `service.yaml`: `kubectl-ai create service nodeport todo-frontend --tcp=3000:3000 --helm-chart=helm/frontend-chart/templates/service.yaml`
        *   Update `values.yaml` and `Chart.yaml` as needed by `kubectl-ai` suggestions.
    *   **Backend-chart**:
        *   Generate `deployment.yaml`: `kubectl-ai create deployment todo-backend --image=todo-backend:latest --port=8000 --helm-chart=helm/backend-chart/templates/deployment.yaml`
        *   Generate `service.yaml`: `kubectl-ai create service clusterip todo-backend --tcp=8000:8000 --helm-chart=helm/backend-chart/templates/service.yaml`
        *   Update `values.yaml` and `Chart.yaml` as needed by `kubectl-ai` suggestions.
3.  **Review and Refine (AI-assisted)**: Use `kubectl-ai` to validate the generated YAMLs for best practices and correct configuration.

## Kubernetes Deployment Steps

This section details the actual deployment of the Helm charts to Minikube.

1.  **Deploy Backend Helm Chart**: Install the `backend-chart` onto the Minikube cluster.
    *   Command: `helm install todo-backend helm/backend-chart`
2.  **Deploy Frontend Helm Chart**: Install the `frontend-chart` onto the Minikube cluster.
    *   Command: `helm install todo-frontend helm/frontend-chart`
3.  **Validate Deployments**: Use `kubectl-ai` to confirm that all pods, deployments, and services are running as expected.
    *   Command: `kubectl-ai get all`
    *   Command: `kubectl-ai validate deployment todo-frontend`
    *   Command: `kubectl-ai validate deployment todo-backend`

## Cluster Intelligence Steps

This section covers using `kagent` for monitoring and optimization.

1.  **Analyze Cluster Health**: Use `kagent` to get a comprehensive overview of the Minikube cluster's health.
    *   Command: `kagent diagnose`
2.  **Optimize Resources**: Leverage `kagent`'s recommendations for resource optimization and potential autoscaling insights.
    *   Command: `kagent optimize`

## Testing & Verification

This section outlines the steps to ensure the deployed applications are functional.

1.  **Port-forward Frontend**: Establish a port-forward to the frontend service to access it from the local machine.
    *   Command: `kubectl port-forward service/todo-frontend 3000:3000` (adjust port as per service definition)
2.  **Ensure Backend Reachable Internally**: Verify that the frontend can communicate with the backend service within the Minikube cluster. This can be tested by interacting with the frontend application and observing backend logs or responses.
3.  **End-to-End Test**: Perform manual end-to-end testing of the Todo Chatbot application via the forwarded frontend port.

## Complexity Tracking

No specific complexity violations are anticipated at this planning stage given the constraints and AI-driven approach.