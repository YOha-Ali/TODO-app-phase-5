# Tasks: Local Kubernetes Deployment

**Input**: Design documents from `specs/003-local-k8s-deployment/`
**Prerequisites**: plan.md, spec.md

## Phase 1: Setup Tools

- [X] T001 Start Minikube cluster
- [ ] T002 Verify kubectl-ai availability
- [ ] T003 Verify Docker AI Agent (Gordon) availability
- [X] T004 Verify Helm availability
- [X] T005 Verify kagent availability

---

## Phase 2: User Story 1 - Containerization

**Goal**: Containerize the frontend and backend applications.
**Independent Test**: Docker images for both applications can be built and run successfully.

- [X] T006 [P] [US1] Use Gordon to generate Dockerfile for the frontend in `frontend/Dockerfile`
- [X] T007 [P] [US1] Use Gordon to generate Dockerfile for the backend in `backend/Dockerfile`
- [X] T008 [US1] Build the frontend Docker image `todo-frontend:latest` from `frontend/Dockerfile`
- [X] T009 [US1] Build the backend Docker image `todo-backend:latest` from `backend/Dockerfile`
- [X] T010 [US1] Load the `todo-frontend:latest` image into Minikube
- [X] T011 [US1] Load the `todo-backend:latest` image into Minikube

---

## Phase 3: User Story 2 - Helm Chart Deployment

**Goal**: Deploy the containerized applications to Minikube using Helm charts.
**Independent Test**: The applications are deployed and accessible in the Minikube cluster.

- [X] T012 [P] [US2] Create Helm chart skeleton for the frontend in `helm/frontend-chart`
- [X] T013 [P] [US2] Create Helm chart skeleton for the backend in `helm/backend-chart`
- [ ] T014 [US2] Use kubectl-ai to generate the frontend Deployment manifest in `helm/frontend-chart/templates/deployment.yaml`
- [ ] T015 [US2] Use kubectl-ai to generate the frontend Service manifest in `helm/frontend-chart/templates/service.yaml`
- [ ] T016 [US2] Use kubectl-ai to generate the backend Deployment manifest in `helm/backend-chart/templates/deployment.yaml`
- [ ] T017 [US2] Use kubectl-ai to generate the backend Service manifest in `helm/backend-chart/templates/service.yaml`
- [ ] T018 [US2] Use kubectl-ai to populate/update `helm/frontend-chart/values.yaml`
- [ ] T019 [US2] Use kubectl-ai to populate/update `helm/backend-chart/values.yaml`
- [ ] T020 [US2] Install the backend Helm chart using `helm install todo-backend helm/backend-chart`
- [ ] T021 [US2] Install the frontend Helm chart using `helm install todo-frontend helm/frontend-chart`
- [ ] T022 [US2] Use kubectl-ai to troubleshoot and verify the readiness of the deployments

---

## Phase 4: User Story 3 - Cluster Intelligence

**Goal**: Monitor and manage the deployment using AI tools.
**Independent Test**: AI tools can connect to the cluster and provide insights.

- [ ] T023 [US3] Use kagent to analyze the health of the Minikube cluster
- [ ] T024 [US3] Use kagent to get recommendations for resource changes

---

## Phase 5: Final Verification

- [ ] T025 Port-forward the `todo-frontend` service to access the application locally
- [ ] T026 Confirm backend API connectivity from the frontend application
- [ ] T027 Perform manual end-to-end test of the Todo Chatbot application

## Dependencies & Execution Order

- **Phase 1** must be completed before any other phase.
- **Phase 2 (US1)** must be completed before **Phase 3 (US2)**.
- **Phase 3 (US2)** must be completed before **Phase 4 (US3)** and **Phase 5**.
- **Phase 4 (US3)** can run in parallel with **Phase 5**.
