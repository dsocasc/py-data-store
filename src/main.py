from loguru import logger as log
import json
import time
import sys
from queue import Queue
from pydantic import ValidationError
from clients import MQTTClient, DatabaseObservations, Observation

log.remove()
log.add(sys.stderr, level="DEBUG")

sensor_data = {
    "temperature": None,
    "humidity": None,
    "dew_point": None,
    "soil_moisture": None
}


queue: Queue = Queue()

def parse_tasmota(payload: str):
    """
    Parse JSON from tasmota.
    """
    try:
        data = json.loads(payload)
        
        dht11 = data['sn']['DHT11']
        
        sensor_data["temperature"] = float(dht11['Temperature'])
        sensor_data["humidity"] = float(dht11['Humidity'])
        sensor_data["dew_point"] = float(dht11['DewPoint'])
        
    except (KeyError, json.JSONDecodeError) as e:
        log.error(f"Error reading JSON: {e}")

def parse_simple_sensor(payload: str):
    """
    Parse message from soil sensor
    """

    try:
        val = float(payload)
        sensor_data["soil_moisture"] = val
        
    except ValueError as e:
        log.error(f"Error leyendo sensor simple: {e}")

def callback(topic: str, payload: bytes, client):
    """
    Función principal que recibe TODOS los mensajes MQTT
    """

    payload_str = payload.decode('utf-8')
    water: int = 0
    
    if "tasmota/discovery" in topic:
        parse_tasmota(payload_str)
        
    elif topic == "sensors/humidity":
        parse_simple_sensor(payload_str)

    elif topic == 'sensors/water':
        water = 1
        
    try:
        obs: Observation = Observation(timestamp = int(time.time()),
                                    temperature = sensor_data['temperature'],
                                    humidity = sensor_data['humidity'],
                                    dew_point = sensor_data['dew_point'],
                                    soil_humidity = sensor_data['soil_moisture'],
                                    water = water)
        
        queue.put(obs)

    except ValidationError:
        log.error("Some values of observation are invalid")


if __name__ == '__main__':

    mqttc: MQTTClient = MQTTClient(host = 'IP',
                                   callback = callback)
    databasec: DatabaseObservations = DatabaseObservations(database = './share/database.db')

    try:
        mqttc.subscribe('tasmota/discovery/[ID]/sensors')
        mqttc.subscribe('sensors/humidity')
        mqttc.subscribe('sensors/water')
        mqttc.start()

        while(1):

            if queue.not_empty:
                databasec.insert_observation(queue.get())
                log.debug('Saving observation in database')

            time.sleep(1)
    except KeyboardInterrupt:
        log.info('Closing down!')

    finally:
        mqttc.stop()
        databasec.close()