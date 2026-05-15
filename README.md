# Docker POC - Manual Implementation (No docker-compose)

This project demonstrates a simple microservices architecture using Docker, 
but without docker-compose. Each service is started manually with individual `docker run` commands.

## Architecture
- **Frontend**: Nginx serving a static HTML page (Port 8080)
- **Backend**: Flask API (Port 5000) - *Manages a list of People/Names*
- **Database**: PostgreSQL (Port 5432) - *Database: devops_namelist_db*

All services communicate via Docker's internal network (`poc-net`).

## Prerequisites
- Docker installed
- Docker Compose (optional, only for image building)

## Step-by-Step Manual Setup

### 1. Build the Images
```bash
# Build the backend image
docker build -t my-flask-backend ./backend

# Build the frontend image
docker build -t my-nginx-frontend ./frontend

# PostgreSQL uses the official image (no build needed)

## 2. Create a Docker Network
# Create a custom bridge network for services to communicate
docker network create poc-net

## 3. Start the Database
docker run -d \
  --name my-db \
  --network poc-net \
  -e POSTGRES_USER=devops_user \
  -e POSTGRES_PASSWORD=devops_pass \
  -e POSTGRES_DB=devops_namelist_db \
  -v db-data:/var/lib/postgresql/data \
  postgres:15-alpine
  
## 4. Start the Backend
# Note: Wait ~5-10 seconds after starting the DB to ensure it's ready
docker run -d \
  --name my-backend \
  --network poc-net \
  -p 5000:5000 \
  -e DB_HOST=my-db \
  -e DB_PORT=5432 \
  -e DB_NAME=devops_namelist_db \
  -e DB_USER=devops_user \
  -e DB_PASS=devops_pass \
  my-flask-backend
  
## 5. Start the Frontend
docker run -d \
  --name my-frontend \
  --network poc-net \
  -p 8080:80 \
  my-nginx-frontend
  
## 6. Verify Everything is Running
# Check all containers
docker ps

# View logs for any service (Use 'my-' names, NOT 'poc_')
docker logs my-backend
docker logs my-db
docker logs my-frontend

# Test the API directly (Endpoint is /api/people, NOT /api/items)
curl http://localhost:5000/api/people

## 7. Access the Application
Frontend: Open http://localhost:8080 in your browser
Backend API: Test at http://localhost:5000/ (returns "Name List Backend is running!")

## 8. Exec into the PostgreSQL Database
# Use the correct DB name: devops_namelist_db
docker exec -it my-db psql -U devops_user -d devops_namelist_db
Inside the prompt, you can run:

SELECT * FROM people;

## 9. Cleanup
# Stop and remove all containers
docker stop my-db my-backend my-frontend
docker rm my-db my-backend my-frontend

# Remove the network
docker network rm poc-net

# Remove images (optional)
docker rmi my-flask-backend my-nginx-frontend

# Remove the volume (⚠️ deletes all data!)
docker volume rm db-data
