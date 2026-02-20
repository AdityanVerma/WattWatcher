from flask import Flask, render_template
import requests

app = Flask(__name__)

# Replace this IP with the actual ESP32 IP
ESP32_IP = "http://192.168.1.34"  # Change to your ESP32 IP

@app.route("/")
def index():
    # Fetch LED status from the ESP32
    try:
        response = requests.get(f"{ESP32_IP}/ledstatus")
        led_status = response.text
    except requests.exceptions.RequestException as e:
        led_status = f"Error: {str(e)}"

    # Pass the LED status to the HTML page
    return render_template('index.html', led_status=led_status)

# @app.route("/")
# def index():
#     try:
#         response = requests.get(f"http://192.168.1.53/ledstatus")  # Update this with the correct IP
#         led_status = response.text
#     except requests.exceptions.RequestException as e:
#         led_status = f"Error: {str(e)}"

#     return render_template('index.html', led_status=led_status)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
