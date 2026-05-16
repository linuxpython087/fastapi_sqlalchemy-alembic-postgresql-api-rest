import psycopg2
from config import load_config
from psycopg2.extras import RealDictCursor
import time 
def connect(config):
    """ Connect to the PostgreSQL database server """
    while True:

        try:
            # connecting to the PostgreSQL server
            with psycopg2.connect(**config, cursor_factory=RealDictCursor) as conn:
                print('Connected to the PostgreSQL server.')
                break
                return conn
        except (psycopg2.DatabaseError, Exception) as error:
            print(error)
            time.sleep(5)


if __name__ == '__main__':
    config = load_config()
    connect(config)