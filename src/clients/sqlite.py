import sqlite3
from loguru import logger as log
from enum import Enum
from typing import List, Optional, Dict, Any, Tuple
from pydantic import BaseModel

class SQLDataTypes(Enum):
    """
    Enum to define the Data types for SQL
    """

    INTEGER = 'INTEGER'
    REAL = 'REAL'
    TEXT = 'TEXT'
    BLOB = 'BLOB'


class SQLAttribute(BaseModel):
    """
    Class for defining attributes for table creation

    name: Name of the attribute
    type: type of the attribute
    size: (optional) size of the attribute
    null: (optional) if the attribute can be null or not
    """
    name: str
    type: SQLDataTypes
    size: Optional[int] = None
    null: Optional[bool] = True
    primary_key: bool = False


class SQLiteClient:

    def __init__(self,
                 database: str = 'database.db') -> "SQLiteClient":
        """
        Constructor fro SQLiteClient
        
        :param database: database to connect to 
        :type database: str
        """

        self._connection: sqlite3.Connection = sqlite3.connect(database)
        self._cursor: sqlite3.Cursor
        log.debug('Database Initialized!')

    def close(self):
        """
        Close database connection
        """

        self._connection.close()

    def create_table(self,
                     table_name: str,
                     attributes: List[SQLAttribute]) -> bool:
        """
        Docstring for create_table
        
        :param table_name: Name of the table to create
        :type table_name: str
        :param attributes: Attributes to create in the database
        :type attributes: List[SQLAttribute]

        :return: If table creation is succesfull
        :rtype: bool
        """
        definitions = []

        for a in attributes:
            column_def = f"{a.name} {a.type.value}"

            if a.size is not None:
                column_def += f"({a.size})"

            if a.primary_key:
                column_def += " PRIMARY KEY"
            
            if not a.null:
                column_def += " NOT NULL"
            
            definitions.append(column_def)

        columns_string = ", ".join(definitions)
        query = f"CREATE TABLE {table_name} ({columns_string});"
        
        ret: bool = self._execute_generic_query(query)

        if ret:
            log.success(f"Table {table_name} created!")
        else:
            log.error(f"Table {table_name} creation failed")


    def insert_data(self,
                    table_name: str,
                    data: Dict[str, Any]) -> bool:
        """
        Insert a dictionary of data to a specific table.
        
        :param table_name: table name
        :type table_name: str
        :param data: Dictionary {attribute: value}
        :type table_name: Dict[str, Any]

        :return bool: status of data insertion
        """

        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        values = tuple(data.values())
        
        ret: bool = self._execute_generic_query(query, values)

        if ret:
            log.success(f"Data inserted in '{table_name}' succesfully.")
        else:
            log.error(f"Data inserted in '{table_name}' failed.")

    def _execute_generic_query(self,
                               query: str,
                               parameters: Tuple = ()):
        """
        Executes genric queries

        :param query: query to send
        :type query: str
        :param parameters: parameters to add to query
        :type parameters: Tuple
        """
        cursor = self._connection.cursor()

        try:
            cursor.execute(query, parameters)
            self._connection.commit()

        except sqlite3.Error as e:
            log.error(f"Error with query: {e}")
            self._connection.rollback()
            return False
        
        finally:
            cursor.close()  
            return True