# py-data-store

Programa para escuchar los datos enviados por el dispositivo Tasmota por MQTT y los almacena en una base de datos local SQLite para su posterior análisis.

## Estructura
El proyecto tiene la siguiente estructura:
```
.
├── devops
├── resources
└── src
    ├── clients
```

- [**devops**](./devops/): Carpeta para el despliegue en contenedor del programa.
- [**resources**](./resources/): Carpeta para ficheros extra que necesite el programa.
- [**src**](./src/): Carpeta para el código fuente.
    - [**clients**](./src/clients/): Carpeta para el código de los clientes utilizados en el programa (MQTT, SQLite).

## Despliegue 
Para su despliegue existe un fichero [Makefile](./Makefile) en el que se definen comandos para construir al imagen de docker con ```make build``` y para ejecutar el contenedor de docker podemos utilizar el comando ```make run``` o ```make deploy``` para ejecutarlo en segundo plano.