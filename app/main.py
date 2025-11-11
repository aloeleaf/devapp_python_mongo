import os
import time
import logging
from flask import Flask, jsonify, render_template
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import atexit

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Global MongoDB client (connection pooling)
mongo_client = None
db = None

def init_db_connection():
    """Establishes a connection to the MongoDB database with retries."""
    global mongo_client, db
    retries = 5
    while retries > 0:
        try:
            # IMPORTANT: authSource must match where the user was created
            mongo_client = MongoClient(
                host=os.getenv('MONGO_HOST', 'localhost'),
                port=int(os.getenv('MONGO_PORT', 27017)),
                username=os.getenv('MONGO_USER'),
                password=os.getenv('MONGO_PASSWORD'),
                authSource=os.getenv('MONGO_DATABASE'),  # ✅ ADDED: Authenticate against the app database
                serverSelectionTimeoutMS=5000
            )
            db = mongo_client[os.getenv('MONGO_DATABASE')]
            # Try a simple command to check connection
            mongo_client.admin.command('ping')
            logger.info("Successfully connected to MongoDB.")
            return True
        except (ConnectionFailure, ServerSelectionTimeoutError) as err:
            logger.error(f"MongoDB connection failed: {err}")
            retries -= 1
            if retries > 0:
                logger.info(f"Retrying connection... ({retries} retries left)")
                time.sleep(5)
    return False

def close_db_connection():
    """Close MongoDB connection on application shutdown."""
    global mongo_client
    if mongo_client is not None:
        mongo_client.close()
        logger.info("MongoDB connection closed.")

# Initialize connection on startup
init_db_connection()

# Register cleanup function to run when the application exits
atexit.register(close_db_connection)

@app.route('/')
def hello_world():
    """A simple route to confirm the app is running."""
    return "<h1>Hello, World!</h1><p>Flask is running with Gunicorn inside Docker.</p>"

@app.route('/health')
def health():
    """Health check endpoint for container orchestration."""
    return jsonify({"status": "healthy"}), 200

@app.route('/db_test')
def db_test():
    """
    A route to test the MongoDB connection.
    Returns a JSON response indicating success or failure.
    """
    try:
        if mongo_client is None:
            raise ConnectionFailure("MongoDB client not initialized")
        
        # Verify connection is still alive
        mongo_client.admin.command('ping')
        
        # Try to list collections to verify access
        collections = db.list_collection_names()
        
        return jsonify({
            "status": "success",
            "message": "Successfully connected to the MongoDB database.",
            "database": os.getenv('MONGO_DATABASE'),
            "collections": collections,
            "user": os.getenv('MONGO_USER')
        }), 200
    except Exception as err:
        logger.error(f"Database test failed: {err}")
        return jsonify({
            "status": "error",
            "message": "Failed to connect to the MongoDB database.",
            "error": str(err)
        }), 500

if __name__ == '__main__':
    # This block allows running the app directly with `python main.py` for local testing
    app.run(host='0.0.0.0', port=5000, debug=True)
