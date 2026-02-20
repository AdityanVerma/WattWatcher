#include "camera_server.h"
#include <WiFi.h>
#include <WebServer.h>
#include <esp_camera.h>

// Declare WebServer object globally (so that it can be used in the functions)
extern WebServer server;

void startCameraServer() {
  server.on("/", HTTP_GET, [](){
    server.send(200, "text/html", "<html><body><h1>Camera Feed</h1><img src='/stream' /></body></html>");
  });

  server.on("/stream", HTTP_GET, [](){
    // Handle the camera stream here
    WiFiClient client = server.client();
    camera_fb_t *fb = esp_camera_fb_get();
    if (fb) {
      // Send the HTTP header
      server.sendHeader("Content-Type", "image/jpeg");
      server.sendHeader("Connection", "close");
      server.send(200);

      // Send the image data in chunks to the client
      client.write(fb->buf, fb->len);

      // Return the frame buffer back to the driver
      esp_camera_fb_return(fb);
    } else {
      server.send(500, "text/plain", "Failed to capture image");
    }
  });

  server.begin();
}

void handle_stream() {
  // Implement additional streaming handling logic here, if needed
}
