import configparser
import psycopg2
from sql_queries import create_table_queries, drop_table_queries


def drop_tables(cur, conn):
    """
    Drops database tables using predefined SQL drop statements.

    This function iterates over a collection of SQL DROP TABLE queries and
    executes each one using the provided database cursor, committing changes
    after each execution.

    Parameters
    ----------
    cur : psycopg2.cursor
        Database cursor used to execute SQL statements.
    conn : psycopg2.connection
        Active database connection used to commit transactions.

    Returns
    -------
    None
    """
    for query in drop_table_queries:
        cur.execute(query)
        conn.commit()


def create_tables(cur, conn):
    """
    Creates database tables using predefined SQL creation statements.

    This function iterates over a collection of SQL CREATE TABLE queries and
    executes each one using the provided database cursor, committing changes
    after each execution.

    Parameters
    ----------
    cur : psycopg2.cursor
        Database cursor used to execute SQL statements.
    conn : psycopg2.connection
        Active database connection used to commit transactions.

    Returns
    -------
    None
    """
    for query in create_table_queries:
        cur.execute(query)
        conn.commit()


def main():
    """
    Initializes the database connection and manages table setup workflow.

    This function reads database configuration parameters, establishes a
    connection to the data warehouse, drops existing tables, recreates them,
    and then closes the connection to ensure a clean setup.

    Returns
    -------
    None
    """
    config = configparser.ConfigParser()
    config.read('dwh.cfg')

    conn = psycopg2.connect("host={} dbname={} user={} password={} port={}".format(*config['CLUSTER'].values()))
    cur = conn.cursor()

    drop_tables(cur, conn)
    create_tables(cur, conn)

    conn.close()


if __name__ == "__main__":
    main()