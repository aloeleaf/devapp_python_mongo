# Flask Application with MongoDB

A production-ready Flask web application with MongoDB database integration, running in Docker containers with Gunicorn WSGI server and Traefik reverse proxy support.

## 🚀 Features

- **Flask Web Framework**: Lightweight and flexible Python web framework
- **MongoDB Integration**: NoSQL database with authentication and persistent storage
- **Docker Compose**: Multi-container orchestration for easy deployment
- **Gunicorn WSGI Server**: Production-grade application server with auto-reload for development
- **Traefik Integration**: Ready for reverse proxy and SSL termination
- **Health Checks**: Built-in container health monitoring
- **Connection Pooling**: Efficient MongoDB connection management
- **Auto-initialization**: Automatic database and user creation on first run

## 📋 Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- Git (for version control)

## 🏗️ Project Structure

```
dev_app_flask_monmgodb/
├── app/
│   ├── main.py                          # Flask application entry point
│   └── __pycache__/                     # Python bytecode cache
├── docker-compose/
│   ├── devapp_base.yml                  # Docker Compose configuration
│   ├── build/
│   │   ├── PYTHON_DOCKERFILE            # Python container build instructions
│   │   ├── requirements.txt             # Python dependencies
│   │   └── .dockerignore                # Docker build exclusions
│   └── mongo-init/
│       └── 01-init-user.sh              # MongoDB initialization script
├── .env                                  # Environment variables (not in git)
├── .gitignore                            # Git exclusions
└── README.md                             # This file
```

## 🔧 Setup and Installation

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd dev_app_flask_monmgodb
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Project Configuration
COMPOSE_PROJECT_NAME=devapp-mongodb

# MongoDB Configuration
MONGO_DATABASE=devAppdb
MONGO_HOST=db
MONGO_PORT=27017
MONGO_USER=user
MONGO_PASSWORD=SecureP@ssw0rd123
MONGO_ROOT_PASSWORD=R00tP@ssw0rd456

# Proxy Settings (Optional - remove if not needed)
HTTP_PROXY=
HTTPS_PROXY=
NO_PROXY=
```

**⚠️ Security Note**: Change the default passwords before deploying to production!

### 3. Build and Start the Application

```bash
# Navigate to docker-compose directory
cd docker-compose

# Build and start all services
docker compose -f devapp_base.yml up -d

# View logs
docker compose -f devapp_base.yml logs -f
```

### 4. Verify the Installation

Check that all containers are running:

```bash
docker compose -f devapp_base.yml ps
```

You should see two healthy containers:
- `devapp-mongodb-web` - Flask application
- `devapp-mongodb-db` - MongoDB database

## 🧪 Testing the Application

### Test the Web Interface

```bash
# From inside the web container
docker compose -f devapp_base.yml exec web curl http://localhost:5000/
```

### Test Database Connection

```bash
# Test MongoDB connectivity
docker compose -f devapp_base.yml exec web curl http://localhost:5000/db_test
```

Expected response:
```json
{
  "status": "success",
  "message": "Successfully connected to the MongoDB database.",
  "database": "devAppdb",
  "collections": ["test_connection"],
  "user": "user"
}
```

### Health Check Endpoint

```bash
docker compose -f devapp_base.yml exec web curl http://localhost:5000/health
```

## 📚 API Endpoints

| Endpoint    | Method | Description                          |
|-------------|--------|--------------------------------------|
| `/`         | GET    | Welcome page                         |
| `/health`   | GET    | Health check endpoint                |
| `/db_test`  | GET    | Test MongoDB connection and access   |

## 🛠️ Development

### Hot Reload

The application is configured with Gunicorn's `--reload` flag, which automatically restarts workers when code changes are detected in the `app/` directory.

### Accessing the Database

Connect to MongoDB from your host machine:

```bash
# Using mongosh
mongosh "mongodb://user:SecureP@ssw0rd123@localhost:27017/devAppdb"

# Using MongoDB Compass
mongodb://user:SecureP@ssw0rd123@localhost:27017/devAppdb
```

**Note**: The MongoDB port (27017) is exposed for development. Remove this in production.

### Viewing Logs

```bash
# All services
docker compose -f devapp_base.yml logs -f

# Specific service
docker compose -f devapp_base.yml logs -f web
docker compose -f devapp_base.yml logs -f db
```

### Restarting Services

```bash
# Restart all services
docker compose -f devapp_base.yml restart

# Restart specific service
docker compose -f devapp_base.yml restart web
```

## 🔄 Common Operations

### Stop the Application

```bash
docker compose -f devapp_base.yml down
```

### Stop and Remove Volumes (⚠️ Data Loss)

```bash
# This will delete all database data!
docker compose -f devapp_base.yml down -v
```

### Rebuild After Dockerfile Changes

```bash
docker compose -f devapp_base.yml up -d --build
```

### Reset Database (Fresh Start)

```bash
# Stop containers and remove volumes
docker compose -f devapp_base.yml down -v

# Start containers (initialization script will run)
docker compose -f devapp_base.yml up -d
```

## 🔐 Security Considerations

### For Production Deployment:

1. **Change Default Passwords**: Update all passwords in `.env`
2. **Remove Port Exposure**: Remove `ports` section from MongoDB service
3. **Use Secrets Management**: Consider using Docker secrets or external secret managers
4. **Enable SSL/TLS**: Configure MongoDB with SSL certificates
5. **Network Isolation**: Use internal Docker networks
6. **Update Dependencies**: Regularly update Python packages and base images
7. **Environment Variables**: Never commit `.env` file to version control

## �� Troubleshooting

### MongoDB Authentication Errors

If you see "Authentication failed" errors:

1. Check that the `.env` file has correct credentials
2. Ensure the initialization script ran (check logs)
3. Reset the database: `docker compose down -v && docker compose up -d`

### Cannot Connect to MongoDB

1. Verify the database container is healthy: `docker compose ps`
2. Check database logs: `docker compose logs db`
3. Verify network connectivity: `docker compose exec web ping db`

### Port Already in Use

If port 27017 is already in use, either:
- Stop the conflicting service
- Change the port mapping in `devapp_base.yml`

### Application Not Reloading

If code changes aren't being picked up:
- Check volume mounts in `devapp_base.yml`
- Restart the web service: `docker compose restart web`

## 📦 Dependencies

### Python Packages (requirements.txt)

- Flask - Web framework
- pymongo - MongoDB driver
- gunicorn - WSGI HTTP server

### Docker Images

- `python:3.12-slim` - Base Python image
- `mongo:8.0.14-noble` - MongoDB database

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -am 'Add new feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- Your Name - Initial work

## 🔗 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Docker Documentation](https://docs.docker.com/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)

## 📞 Support

For issues and questions:
- Create an issue in the GitHub repository
- Contact: your-email@example.com

---

**Built with ❤️ using Flask, MongoDB, and Docker**
