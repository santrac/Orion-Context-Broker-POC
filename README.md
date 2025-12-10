# FIWARE Orion Demo con Servicio de Notificación

Esta demo muestra cómo usar **FIWARE Orion Context Broker** para gestionar contexto en tiempo real, usando como ejemplo drones desplegados en un entorno táctico. Incluye un servicio en Python que envía notificaciones automáticas cuando cambia la posición o batería de los drones.

## Componentes del proyecto

* **MongoDB**: Base de datos utilizada por Orion para persistencia.
* **FIWARE Orion Context Broker**: Gestor de contexto que mantiene el estado actual de las entidades y envía cambios a servicios suscritos.
* **Servicio de notificación (Python + Flask)**: Recibe notificaciones cuando Orion detecta cambios en entidades de contexto.

## Pasos para ejecutar la demo

1. Levantar los contenedores:

```bash
docker-compose up --build
```

2. Cada objeto que se quiera representar (radar, vehículo, persona, etc.) se define como una **entidad de contexto**. En este ejemplo se crean y envían dos entidades de contexto al broker.

### Entidad 1: Drone_Alpha
```bash
curl -iX POST 'http://localhost:1026/v2/entities' -H 'Content-Type: application/json' -d '{
  "id": "Drone_Alpha",
  "type": "TacticalDrone",
  "position": {"value": {"lat": 40.4168, "lon": -3.7038}, "type": "geo:json"},
  "battery": {"value": 87, "type": "Number"},
  "status": {"value": "IN_OPERATION", "type": "Text"}
}'
```

### Entidad 2: Drone_Bravo
```bash
curl -iX POST 'http://localhost:1026/v2/entities' -H 'Content-Type: application/json' -d '{
  "id": "Drone_Bravo",
  "type": "TacticalDrone",
  "position": {"value": {"lat": 40.4175, "lon": -3.7050}, "type": "geo:json"},
  "battery": {"value": 62, "type": "Number"},
  "status": {"value": "IN_OPERATION", "type": "Text"}
}'
```

> Los datos de contexto sobre las entidades se pueden consultar en su estado actual mediante:  
```bash
curl -X GET 'http://localhost:1026/v2/entities/Drone_Alpha'
```

3. Crear una **suscripción de contexto** para que el broker notifique automáticamente a otro servicio cuando cambien atributos de las entidades. En el ejemplo se crea una suscripción para monitorizar cambios en los atributos `position` y `battery`.

```bash
curl -iX POST 'http://localhost:1026/v2/subscriptions' -H 'Content-Type: application/json' -d '{
  "description": "Avisar cuando cambien posición o batería de los drones",
  "subject": {
    "entities": [
      {"idPattern": "Drone_.*", "type": "TacticalDrone"}
    ],
    "condition": {"attrs": ["position", "battery"]}
  },
  "notification": {
    "http": {
      "url": "http://notify-service:5000/notify"
    },
    "attrs": ["id", "position", "battery", "status"]
  },
  "throttling": 5
}'
```

> Esto significa: *"Si cambia la posición o batería de cualquier dron, envíame un aviso a http://notify-service:5000/notify"*.

4. Enviar nueva información de contexto para un dron y observar cómo actúa el servicio de notificación:

```bash
curl -iX PATCH 'http://localhost:1026/v2/entities/Drone_Alpha/attrs' -H 'Content-Type: application/json' -d '{
  "position": {"value": {"lat": 40.4180, "lon": -3.7055}},
  "battery": {"value": 82}
}'
```

5. Ver los logs del servicio de notificación:

```bash
docker logs -f notify-service
```

## Nota
**FIWARE Orion** actúa como una capa de gestión del contexto en tiempo real entre los productores y los consumidores de información.
