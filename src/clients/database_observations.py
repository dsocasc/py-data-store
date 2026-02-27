from typing import List, Dict
from pydantic import BaseModel
from .sqlite import SQLiteClient, SQLAttribute, SQLDataTypes


class Observation(BaseModel):
    """
    Class for defining a Observation
    """

    timestamp: float
    temperature: float
    humidity: float
    dew_point: float
    soil_humidity: float
    water: int


class DatabaseObservations(SQLiteClient):
    """
    DatabaseObservations class for database used for observations
    """

    _TABLE_NAME: str = 'Observations'

    _TIMESTAMP: str = 'timestamp'
    _TEMPERATURE: str = 'temperature'
    _HUMIDITY: str = 'humidity'
    _DEW_POINT: str = 'dew_point'
    _SOIL_HUMIDITY: str = 'soil_humidity'
    _WATER: str = 'water'

    def __init__(self, database = 'database.db'):
        
        super().__init__(database)

        attributes: List[SQLAttribute] = [
            SQLAttribute(name = self._TIMESTAMP, type = SQLDataTypes.INTEGER, null = False, primary_key = True),
            SQLAttribute(name = self._TEMPERATURE, type = SQLDataTypes.REAL, null = False),
            SQLAttribute(name = self._HUMIDITY, type = SQLDataTypes.REAL, null = False),
            SQLAttribute(name = self._DEW_POINT, type = SQLDataTypes.REAL, null = False),
            SQLAttribute(name = self._SOIL_HUMIDITY, type = SQLDataTypes.REAL, null = False),
            SQLAttribute(name = self._WATER, type = SQLDataTypes.INTEGER, null = False),
        ]

        super().create_table(table_name = self._TABLE_NAME,
                             attributes = attributes)
        
    def close(self):
        """
        Connection close
        """
        super().close()

    def insert_observation(self,
                           observation: Observation) -> bool:
        """
        Insert an observation in the database
        
        :param observation: obsevation to insert in the database
        :type observation: Observation
        :return: Result of the operation
        :rtype: bool
        """
        
        return super().insert_data(table_name = self._TABLE_NAME,
                            data = observation.model_dump())
        