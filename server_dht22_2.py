import RPi.GPIO as GPIO
import time
import json
import paho.mqtt.client as mqtt

PIN = 4
BROKER = "localhost"
TOPIC = "sensor/dht22"

GPIO.setmode(GPIO.BCM)

client = mqtt.Client()
client.connect(BROKER, 1883, 60)
client.loop_start()


def _wait_for_state(state, timeout=0.02):
    start = time.perf_counter()
    while GPIO.input(PIN) != state:
        if time.perf_counter() - start > timeout:
            return False
    return True


def _read_bits():
    bits = []

    for _ in range(40):
        if not _wait_for_state(GPIO.HIGH):
            return None

        t_start = time.perf_counter()

        if not _wait_for_state(GPIO.LOW):
            return None

        pulse_len = time.perf_counter() - t_start
        bits.append(1 if pulse_len > 0.000045 else 0)

    return bits


def read_sensor():
    GPIO.setup(PIN, GPIO.OUT)

    GPIO.output(PIN, GPIO.HIGH)
    time.sleep(0.05)

    GPIO.output(PIN, GPIO.LOW)
    time.sleep(0.001)
    GPIO.output(PIN, GPIO.HIGH)

    GPIO.setup(PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    if not _wait_for_state(GPIO.LOW):
        return None
    if not _wait_for_state(GPIO.HIGH):
        return None
    if not _wait_for_state(GPIO.LOW):
        return None

    bits = _read_bits()
    if bits is None or len(bits) != 40:
        return None

    values = []
    for i in range(5):
        byte = 0
        for b in bits[i*8:(i+1)*8]:
            byte = (byte << 1) | b
        values.append(byte)

    if ((values[0] + values[1] + values[2] + values[3]) & 0xFF) != values[4]:
        return None

    humidity = ((values[0] << 8) | values[1]) / 10.0

    temp_raw = ((values[2] & 0x7F) << 8) | values[3]
    temperature = temp_raw / 10.0
    if values[2] & 0x80:
        temperature *= -1

    return temperature, humidity


def read_with_retry(attempts=5):
    for _ in range(attempts):
        result = read_sensor()
        if result:
            return result
        time.sleep(0.2)
    return None


try:
    while True:
        data = read_with_retry()

        if data:
            t, h = data
            payload = {
                "temperature": t,
                "humidity": h
            }

            client.publish(TOPIC, json.dumps(payload))
            print(f"Wysłano -> T={t:.1f}°C | H={h:.1f}%")

        else:
            client.publish(TOPIC, json.dumps({"error": "Błąd odczytu"}))
            print("Błąd odczytu")

        time.sleep(2)

except KeyboardInterrupt:
    print("\nZamykanie serwera...")

finally:
    GPIO.cleanup()
    client.loop_stop()
    client.disconnect()