from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError
from sqlalchemy import text
import asyncio
import logging
from src.infra.settings import settings

logger = logging.getLogger(__name__)

DATABASE_URL = settings.POSTGRES_DSN

engine = create_async_engine(
    DATABASE_URL, 
    echo=False, 
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args={
        "server_settings": {
            "application_name": "ai_trading_bot",
        }
    }
)

AsyncSessionLocal = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
Base = declarative_base()

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

async def get_db_session():
    """Get database session as async context manager"""
    return AsyncSessionLocal()

async def init_db() -> None:
    """Initialize database with retry logic and better error handling"""
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Attempting to connect to database (attempt {attempt + 1}/{max_retries})")
            
            # Import models so metadata is populated
            from src.models.db_models import CandleORM, OrderORM, TradeORM, MetricORM  # noqa: F401
            
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
                logger.info("Database tables created successfully")
                return
                
        except (OperationalError, ConnectionRefusedError) as e:
            logger.warning(f"Database connection failed (attempt {attempt + 1}/{max_retries}): {str(e)}")
            
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {retry_delay} seconds...")
                await asyncio.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
            else:
                logger.error("Max retries reached. Database initialization failed.")
                raise e
        except Exception as e:
            logger.error(f"Unexpected error during database initialization: {str(e)}")
            raise e

async def health_check() -> bool:
    """Check if database is accessible"""
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
            return True
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return False