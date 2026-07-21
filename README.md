# DHT22 MQTT Temperature & Humidity Monitor

A simple IoT project that reads temperature and humidity data from a **DHT22 sensor** connected to a **Raspberry Pi** and sends the measurements using the **MQTT protocol**.

The project consists of two applications:

- **`server_dht22_2.py`** – reads data from the DHT22 sensor and publishes measurements to an MQTT broker.
- **`client_dht22_2.py`** – subscribes to the MQTT topic and displays received temperature and humidity values.

## System Architecture

DHT22 Sensor
|
|
Raspberry Pi
|
| MQTT Publish
↓
MQTT Broker
|
| MQTT Subscribe
↓
Client


## Technologies Used

- Python 3
- Raspberry Pi
- DHT22 temperature and humidity sensor
- MQTT protocol
- Eclipse Mosquitto MQTT Broker
- `paho-mqtt`
- `RPi.GPIO`

## Hardware Requirements

- Raspberry Pi
- DHT22 sensor
- Connecting wires

### DHT22 Wiring

| DHT22 Pin | Raspberry Pi |
|-----------|--------------|
| VCC | 3.3V |
| DATA | GPIO 4 |
| GND | GND |

The GPIO pin used in the project:
PIN = 4

Installation:

Install Mosquitto:

sudo apt update
sudo apt install mosquitto mosquitto-clients

Start MQTT broker:

sudo systemctl start mosquitto

Enable automatic startup:

sudo systemctl enable mosquitto

Install required libraries:

pip install paho-mqtt RPi.GPIO

Configuration:
The default MQTT configuration:

BROKER = "localhost"
TOPIC = "sensor/dht22"

Running the Application
Run:

python3 server_dht22_2.py

The server:

initializes GPIO communication,
reads data from the DHT22 sensor,
validates sensor data using checksum verification,
converts measurements into JSON format,
publishes data using MQTT.

Example output:

Sent -> T=23.4°C | H=45.8%
Sent -> T=23.5°C | H=45.7%

Example MQTT message:

{
    "temperature": 23.4,
    "humidity": 45.8
}
Start Client

In another terminal run:

python3 client_dht22_2.py

The client:

connects to the MQTT broker,
subscribes to the sensor/dht22 topic,
receives JSON messages,
displays current temperature and humidity.

Example output:

Connected to broker
Received -> T=23.4°C | H=45.8%
Error Handling

If the sensor reading fails, the server sends:

{
    "error": "Read error"
}

The client displays:

Error: Read error

The server automatically retries sensor readings several times before reporting an error.

Project Structure
.
├── server.py      # DHT22 sensor reader and MQTT publisher
├── client.py      # MQTT subscriber and data display
└── README.md
Communication Flow
The server connects to the MQTT broker.
The DHT22 sensor sends 40 bits of data:
16 bits for humidity,
16 bits for temperature,
8 bits for checksum validation.
The received data is verified.
Measurements are converted into JSON format.
The server publishes data to:
sensor/dht22
The client receives and displays the measurements.

To stop the application press:

CTRL + C

The server then:

cleans up GPIO resources,
stops the MQTT loop,
disconnects from the broker.
