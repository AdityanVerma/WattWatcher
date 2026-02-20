import cv2
from flask import Flask, Response, render_template
import urllib.request
import numpy as np
import torch
import time

app = Flask(__name__)

# Load YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'custom', path='../../yolov5-nano/yolov5/yolov5s.pt')

# Base URL for ESP32-CAM
ESP32_CAM_URL = 'http://192.168.186.250'  # Main interface URL for the ESP32-CAM


@app.route("/")
def index():
    return render_template('stream.html')


@app.route('/video_feed_esp32')
def video_feed_esp32():
    """Video streaming route for ESP32-CAM."""
    return Response(generate_esp32(), mimetype='multipart/x-mixed-replace; boundary=frame')


def generate_esp32():
    """Simulate streaming frames from ESP32-CAM."""
    while True:
        try:
            # Fetch single frame as JPEG from the ESP32-CAM
            img_resp = urllib.request.urlopen(ESP32_CAM_URL + '/capture')
            img_np = np.array(bytearray(img_resp.read()), dtype=np.uint8)
            frame = cv2.imdecode(img_np, -1)

            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

            # Add delay to simulate streaming (e.g., 10 FPS)
            time.sleep(0.2)  # Adjust as needed

        except Exception as e:
            print(f"Error fetching ESP32-CAM frame: {e}")
            time.sleep(1)  # Wait before retrying to avoid rapid failure


@app.route('/ai_stream')
def ai_stream():
    """Endpoint for AI-processed video stream."""
    return Response(generate_ai_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')


def generate_ai_stream():
    """Stream YOLOv5-processed video feed from ESP32-CAM."""
    while True:
        try:
            # Fetch single frame as JPEG from the ESP32-CAM
            img_resp = urllib.request.urlopen(ESP32_CAM_URL + '/capture')
            img_np = np.array(bytearray(img_resp.read()), dtype=np.uint8)
            frame = cv2.imdecode(img_np, -1)

            # Run YOLOv5 model inference
            results = model(frame)

            # Render results
            ai_frame = results.render()[0]  # Get the processed frame
            _, buffer = cv2.imencode('.jpg', ai_frame)
            ai_frame_bytes = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + ai_frame_bytes + b'\r\n')

            # Add delay to simulate streaming (e.g., 10 FPS)
            time.sleep(0.2)  # Adjust as needed

        except Exception as e:
            print(f"Error processing AI stream: {e}")
            time.sleep(1)  # Wait before retrying to avoid rapid failure


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)  # Debug mode enabled
