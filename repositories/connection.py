import logging
from postgres import Postgres

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def connect_to_postgres(admin: str, password: str, database: str, host: str, port: int):
    try:
        conn = Postgres(host=host, port=port, user=admin, password=password, database=database)
        # teste simples para validar a conexão
        conn.one("SELECT 1")
        return conn
    except Exception:
        logger.exception("Failed to connect to Postgres")
        raise

def test_connection_db(admin: str, password: str, database: str, host: str, port: int):
    try:
        conn = connect_to_postgres(admin=admin, password=password, database=database, host=host, port=port)
        if conn:
            logger.info("Connection to the database was successful")
            return True
    except Exception:
        logger.critical("Connection to the database failed")
        return False


    
