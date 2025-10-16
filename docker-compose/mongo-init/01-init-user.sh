#!/bin/bash
set -e

# This script runs during MongoDB initialization to create the application user
# It uses the MONGO_INITDB_ROOT_USERNAME and MONGO_INITDB_ROOT_PASSWORD
# environment variables which are automatically set by the MongoDB Docker image

echo "Creating application user in database: ${MONGO_INITDB_DATABASE}"

mongosh --authenticationDatabase admin \
        --username "${MONGO_INITDB_ROOT_USERNAME}" \
        --password "${MONGO_INITDB_ROOT_PASSWORD}" \
        "${MONGO_INITDB_DATABASE}" <<EOFMONGO

// Create the application user with read/write access
db.createUser({
  user: "${MONGO_USER}",
  pwd: "${MONGO_PASSWORD}",
  roles: [
    {
      role: "readWrite",
      db: "${MONGO_INITDB_DATABASE}"
    }
  ]
});

// Create a test collection to verify the database is ready
db.createCollection("test_connection");

print("✅ User '${MONGO_USER}' created successfully in database '${MONGO_INITDB_DATABASE}'");

EOFMONGO

echo "MongoDB initialization completed successfully"
