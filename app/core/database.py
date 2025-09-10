# database.py - Database Configuration and Connection Setup
import os
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
import mongoengine
import logging
from typing import Optional, Dict, Any
import redis
from urllib.parse import quote_plus

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConfig:
    """Database configuration management"""
    
    def __init__(self):
        self.postgres_config = self._load_postgres_config()
        self.mongodb_config = self._load_mongodb_config()
        self.redis_config = self._load_redis_config()
        
        # SQLAlchemy setup
        self.postgres_engine = None
        self.postgres_session_factory = None
        
        # Redis setup
        self.redis_client = None
    
    def _load_postgres_config(self) -> Dict[str, Any]:
        """Load PostgreSQL configuration from environment variables"""
        return {
            'host': os.getenv('POSTGRES_HOST', 'localhost'),
            'port': os.getenv('POSTGRES_PORT', '5432'),
            'database': os.getenv('POSTGRES_DB', 'lms_db'),
            'username': os.getenv('POSTGRES_USER', 'lms_user'),
            'password': os.getenv('POSTGRES_PASSWORD', 'lms_password'),
            'pool_size': int(os.getenv('POSTGRES_POOL_SIZE', '10')),
            'max_overflow': int(os.getenv('POSTGRES_MAX_OVERFLOW', '20')),
            'pool_timeout': int(os.getenv('POSTGRES_POOL_TIMEOUT', '30')),
            'pool_recycle': int(os.getenv('POSTGRES_POOL_RECYCLE', '3600')),
        }
    
    def _load_mongodb_config(self) -> Dict[str, Any]:
        """Load MongoDB configuration from environment variables"""
        return {
            'host': os.getenv('MONGODB_HOST', 'localhost'),
            'port': int(os.getenv('MONGODB_PORT', '27017')),
            'database': os.getenv('MONGODB_DB', 'lms_documents'),
            'username': os.getenv('MONGODB_USER'),
            'password': os.getenv('MONGODB_PASSWORD'),
            'auth_source': os.getenv('MONGODB_AUTH_SOURCE', 'admin'),
        }
    
    def _load_redis_config(self) -> Dict[str, Any]:
        """Load Redis configuration from environment variables"""
        return {
            'host': os.getenv('REDIS_HOST', 'localhost'),
            'port': int(os.getenv('REDIS_PORT', '6379')),
            'db': int(os.getenv('REDIS_DB', '0')),
            'password': os.getenv('REDIS_PASSWORD'),
            'max_connections': int(os.getenv('REDIS_MAX_CONNECTIONS', '10')),
        }
    
    def get_postgres_url(self) -> str:
        """Generate PostgreSQL connection URL"""
        config = self.postgres_config
        password = quote_plus(config['password'])
        
        return (f"postgresql+psycopg2://{config['username']}:{password}@"
                f"{config['host']}:{config['port']}/{config['database']}")
    
    def get_mongodb_url(self) -> str:
        """Generate MongoDB connection URL"""
        config = self.mongodb_config
        
        if config['username'] and config['password']:
            auth_part = f"{config['username']}:{quote_plus(config['password'])}@"
        else:
            auth_part = ""
        
        base_url = f"mongodb://{auth_part}{config['host']}:{config['port']}/{config['database']}"
        
        if config['auth_source']:
            base_url += f"?authSource={config['auth_source']}"
        
        return base_url
    
    def initialize_postgres(self):
        """Initialize PostgreSQL connection"""
        try:
            postgres_url = self.get_postgres_url()
            
            self.postgres_engine = create_engine(
                postgres_url,
                pool_size=self.postgres_config['pool_size'],
                max_overflow=self.postgres_config['max_overflow'],
                pool_timeout=self.postgres_config['pool_timeout'],
                pool_recycle=self.postgres_config['pool_recycle'],
                echo=os.getenv('SQL_ECHO', 'false').lower() == 'true'
            )
            
            # Create session factory
            self.postgres_session_factory = sessionmaker(
                bind=self.postgres_engine,
                expire_on_commit=False
            )
            
            # Test connection
            with self.postgres_engine.connect() as conn:
                result = conn.execute("SELECT 1")
                logger.info("PostgreSQL connection established successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize PostgreSQL: {e}")
            raise
    
    def initialize_mongodb(self):
        """Initialize MongoDB connection"""
        try:
            mongodb_url = self.get_mongodb_url()
            
            # Connect using mongoengine for ODM
            mongoengine.connect(host=mongodb_url, alias='default')
            
            logger.info("MongoDB connection established successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize MongoDB: {e}")
            raise
    
    def initialize_redis(self):
        """Initialize Redis connection"""
        try:
            config = self.redis_config
            
            self.redis_client = redis.Redis(
                host=config['host'],
                port=config['port'],
                db=config['db'],
                password=config['password'],
                max_connections=config['max_connections'],
                decode_responses=True
            )
            
            # Test connection
            self.redis_client.ping()
            logger.info("Redis connection established successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Redis: {e}")
            raise
    
    def initialize_all(self):
        """Initialize all database connections"""
        self.initialize_postgres()
        self.initialize_mongodb()
        self.initialize_redis()
        logger.info("All database connections initialized successfully")
    
    def close_all(self):
        """Close all database connections"""
        if self.postgres_engine:
            self.postgres_engine.dispose()
            logger.info("PostgreSQL connection closed")
        
        mongoengine.disconnect()
        logger.info("MongoDB connection closed")
        
        if self.redis_client:
            self.redis_client.close()
            logger.info("Redis connection closed")
    
    @contextmanager
    def get_postgres_session(self):
        """Get PostgreSQL session context manager"""
        if not self.postgres_session_factory:
            raise RuntimeError("PostgreSQL not initialized")
        
        session = self.postgres_session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

# Global database manager instance
db_config = DatabaseConfig()

# FastAPI dependency functions
def get_postgres_session():
    """FastAPI dependency for PostgreSQL session"""
    with db_config.get_postgres_session() as session:
        yield session

def get_redis_client():
    """FastAPI dependency for Redis client"""
    if not db_config.redis_client:
        raise RuntimeError("Redis not initialized")
    return db_config.redis_client

# Database initialization and table creation
def create_tables():
    """Create all PostgreSQL tables"""
    try:
        from app.models.postgresql_models import Base
        
        if not db_config.postgres_engine:
            db_config.initialize_all()
        
        # Create all tables
        Base.metadata.create_all(bind=db_config.postgres_engine)
        logger.info("PostgreSQL tables created successfully")
        
    except Exception as e:
        logger.error(f"Failed to create PostgreSQL tables: {e}")
        raise

def create_mongodb_indexes():
    """Create MongoDB indexes"""
    try:
        from app.models.mongodb_models import initialize_mongodb_collections
        
        # Initialize collections and indexes
        initialize_mongodb_collections()
        logger.info("MongoDB indexes created successfully")
        
    except Exception as e:
        logger.error(f"Failed to create MongoDB indexes: {e}")
        raise

# Health check functions
def check_postgres_health() -> bool:
    """Check PostgreSQL connection health"""
    try:
        with db_config.get_postgres_session() as session:
            session.execute("SELECT 1")
        return True
    except Exception as e:
        logger.error(f"PostgreSQL health check failed: {e}")
        return False

def check_mongodb_health() -> bool:
    """Check MongoDB connection health"""
    try:
        from mongoengine.connection import get_connection
        conn = get_connection()
        conn.admin.command('ping')
        return True
    except Exception as e:
        logger.error(f"MongoDB health check failed: {e}")
        return False

def check_redis_health() -> bool:
    """Check Redis connection health"""
    try:
        client = get_redis_client()
        client.ping()
        return True
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        return False