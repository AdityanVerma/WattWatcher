#include "camera_server.h"  // Include camera server header
#include "esp_camera.h"
#include <WiFi.h>
#include <WebServer.h>  // Include the WebServer library

// ===================
// Select camera model
// ===================
#define CAMERA_MODEL_AI_THINKER // Has PSRAM
#include "camera_pins.h"

// ===========================
// Enter your WiFi credentials
// ===========================
const char *ssid = "HOME WIFI-4G";
const char *password = "8368617961";

WebServer server(80); // Create a server object that listens on port 80

// LED pins
const int ledPin2 = 12;  // Green LED
const int ledPin3 = 14;  // Blue LED

// Button pins
const int btnPin2 = 5;   // Button for Green LED
const int btnPin3 = 6;   // Button for Blue LED

void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(true);
  Serial.println();

  // Set up the LED pins as output
  pinMode(ledPin2, OUTPUT);
  pinMode(ledPin3, OUTPUT);

  // Set up the button pins as input
  pinMode(btnPin2, INPUT_PULLUP); // Button for Green LED
  pinMode(btnPin3, INPUT_PULLUP); // Button for Blue LED

  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.frame_size = FRAMESIZE_UXGA;
  config.pixel_format = PIXFORMAT_JPEG;
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  config.fb_location = CAMERA_FB_IN_PSRAM;
  config.jpeg_quality = 12;
  config.fb_count = 1;

  if (config.pixel_format == PIXFORMAT_JPEG) {
    if (psramFound()) {
      config.jpeg_quality = 10;
      config.fb_count = 2;
      config.grab_mode = CAMERA_GRAB_LATEST;
    } else {
      config.frame_size = FRAMESIZE_SVGA;
      config.fb_location = CAMERA_FB_IN_DRAM;
    }
  } else {
    config.frame_size = FRAMESIZE_240X240;
  }

  // Camera initialization
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x", err);
    return;
  }

  // Flip the camera image vertically (if needed)
  sensor_t *s = esp_camera_sensor_get();
  s->set_vflip(s, 1);

  // Connect to WiFi
  WiFi.begin(ssid, password);
  WiFi.setSleep(false);

  unsigned long startMillis = millis();
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    if (millis() - startMillis > 10000) {  // Timeout after 10 seconds
      Serial.println("WiFi connection timeout!");
      break;
    }
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi connected");
    startCameraServer(); // Start the camera web server
    Serial.print("Camera Ready! Use 'http://");
    Serial.print(WiFi.localIP());
    Serial.println("' to connect");
  } else {
    Serial.println("WiFi connection failed!");
  }
}

void loop() {
  // Handle incoming HTTP requests
  server.handleClient();

  // Read the button states and control LEDs
  if (digitalRead(btnPin2) == LOW) {  // Button pressed for Green LED
    digitalWrite(ledPin2, HIGH);  // Turn on Green LED
  } else {
    digitalWrite(ledPin2, LOW);   // Turn off Green LED
  }

  if (digitalRead(btnPin3) == LOW) {  // Button pressed for Blue LED
    digitalWrite(ledPin3, HIGH);  // Turn on Blue LED
  } else {
    digitalWrite(ledPin3, LOW);   // Turn off Blue LED
  }

  delay(50);  // Debounce delay for button presses
  yield();    // Ensure the watchdog timer is reset
}
