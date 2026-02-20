import cv2
from flask import Flask, Response
import torch

app = Flask(__name__)

# Load YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'custom', path='../yolov5-nano/yolov5s.pt')

# Open the laptop's webcam
camera = cv2.VideoCapture(0)  # Use 0 for the laptop webcam

@app.route('/')
def index():
    """Home page with links to both streams."""
    return '''
    <html>
        <head>
            <title>AI and Normal Stream</title>
        </head>
        <body>
            <h1>AI and Normal Stream</h1>
            <div>
                <h2>Normal Stream</h2>
                <img src="/normal_stream" width="640" height="480">
            </div>
            <div>
                <h2>AI Stream</h2>
                <img src="/ai_stream" width="640" height="480">
            </div>
        </body>
    </html>
    '''

@app.route('/normal_stream')
def normal_stream():
    """Endpoint for normal video stream."""
    return Response(generate_normal_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')

def generate_normal_stream():
    """Stream normal video feed without AI processing."""
    while True:
        success, frame = camera.read()
        if not success:
            print("Failed to grab frame from camera")
            break

        # Encode the frame to JPEG
        _, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/ai_stream')
def ai_stream():
    """Endpoint for AI-processed video stream."""
    return Response(generate_ai_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')

def generate_ai_stream():
    """Stream YOLOv5-processed video feed."""
    while True:
        success, frame = camera.read()
        if not success:
            print("Failed to grab frame from camera")
            break
        
        # Run YOLOv5 model inference
        results = model(frame)

        # Render results
        ai_frame = results.render()[0]  # Get the processed frame
        _, buffer = cv2.imencode('.jpg', ai_frame)
        ai_frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + ai_frame_bytes + b'\r\n')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
