# bus-ticket-app

## Overview
A microservices-based Bus Ticket Application backend built with Python (FastAPI).

### Architecture
- **API Gateway**: FastAPI / Nginx 
- **Services**: All built with FastAPI
  - `auth-service` -> User login/registration
  - `user-service` -> User information management
  - `trip-service` -> Trip planning and details
  - `booking-service` -> Ticket purchasing logic
  - `payment-service` -> Payment processing (Mock)
  - `notification-service` -> Email/SMS notifications
- **Database**: PostgreSQL
- **Cache**: Redis
- **Message Queue**: Kafka
- **Containerization**: Docker
- **Orchestration**: Kubernetes
- **Version Control**: Git / GitHub

## Local Development
To run everything locally using Docker Compose:
```bash
docker-compose up --build
```

## Kubernetes Deployment
To deploy to Kubernetes:
```bash
kubectl apply -f k8s/
```
