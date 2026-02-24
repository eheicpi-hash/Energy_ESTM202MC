#define USE_SENSORS 0   // 0 = random

const char* WIFI_SSID = "Lab_TeamUp";
const char* WIFI_PASS = "SSTI@2023";
const char* SERVER_URL = "http://10.243.14.233:8000/api/ingest/";
const char* SOURCE_NAME = "esp32_lab_01";

unsigned long SEND_INTERVAL_MS = 2000;
unsigned long lastSend = 0;

#if defined(ESP32)
  #include <WiFi.h>
  #include <HTTPClient.h>
#elif defined(ESP8266)
  #include <ESP8266WiFi.h>
  #include <ESP8266HTTPClient.h>
  #include <WiFiClient.h>
#endif

float frand(float a, float b) {
  long r = random(0, 10000);
  float x = (float)r / 10000.0f;
  return a + x * (b - a);
}

void connectWiFi() {
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Connexion WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connecté !");
}

void setup() {
  Serial.begin(115200);
  randomSeed(millis());
  connectWiFi();
}

bool sendToServer(float voltage, float current, float power, float duty) {

#if defined(ESP8266)
  WiFiClient client;
  HTTPClient http;
  http.begin(client, SERVER_URL);
#else
  HTTPClient http;
  http.begin(SERVER_URL);
#endif

  http.addHeader("Content-Type", "application/json");

  // Construction JSON manuelle
  String payload = "{";
  payload += "\"voltage\":" + String(voltage,2) + ",";
  payload += "\"current\":" + String(current,2) + ",";
  payload += "\"power\":" + String(power,2) + ",";
  payload += "\"duty_cycle\":" + String(duty,1) + ",";
  payload += "\"source\":\"" + String(SOURCE_NAME) + "\"";
  payload += "}";

  int httpResponseCode = http.POST(payload);
  String response = http.getString();

  Serial.print("HTTP Code: ");
  Serial.println(httpResponseCode);
  Serial.println(response);

  http.end();

  return (httpResponseCode > 0);
}

void loop() {
  if (millis() - lastSend >= SEND_INTERVAL_MS) {
    lastSend = millis();

    float voltage = frand(215.0, 230.0);
    float current = frand(0.5, 3.0);
    float power = voltage * current;
    float duty = frand(10.0, 90.0);

    Serial.printf("V=%.2f I=%.2f P=%.2f D=%.1f\n",
                  voltage, current, power, duty);

    sendToServer(voltage, current, power, duty);
  }
}
