import paho.mqtt.client as mqtt
import json

BROKER = "localhost"
TOPIC = "sensor/dht22"


def on_connect(client, userdata, flags, rc):
    print("Połączono z brokerem")
    client.subscribe(TOPIC)


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode("utf-8"))

        if "error" in payload:
            print("Błąd:", payload["error"])
        else:
            t = payload["temperature"]
            h = payload["humidity"]
            print(f"Odebrano -> T={t:.1f}°C | H={h:.1f}%")

    except Exception as e:
        print("Błąd parsowania:", e)


client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, 1883, 60)

try:
    client.loop_forever()

except KeyboardInterrupt:
    print("\nZamykanie klienta...")
    client.disconnect()