import asyncpg
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def connect_to_postgres(admin: str, password: str, database: str, host: str, port: int):
    try:
        # Incluir a porta na string de conexão
        # Para conexões externas (como Render), adicionar SSL ao connection string
        connection_string = f'postgresql://{admin}:{password}@{host}:{port}/{database}'
        if 'render.com' in host:
            connection_string += '?sslmode=require'
        
        conn = await asyncpg.connect(
            connection_string,
            timeout=10
        )
        logger.info(f"Successfully connected to PostgreSQL database '{database}' at {host}:{port}")
        return conn
    except Exception as e:
        logger.error(f"Failed to connect to PostgreSQL: {e}")
        raise

async def test_connection_db(admin: str, password: str, database: str, host: str, port: int):
    try:
        connection_status = await connect_to_postgres(admin=admin, password=password, database=database, host=host, port=port)
        if connection_status:
            logger.info("Connection to the database was successful")
            await connection_status.close()  # Fechar a conexão de teste
        else:
            logger.critical("Connection to the database failed")
            raise Exception("Database connection failed")
    except Exception as e:
        logger.critical(f"Database connection test failed: {e}")
        raise