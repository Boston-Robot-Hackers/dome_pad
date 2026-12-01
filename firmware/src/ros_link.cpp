// Wi-Fi and the rosbridge WebSocket. See ros_link.h.
//
// While rosbridge can't be reached, each retry blocks the loop (and touch) for up to
// WEBSOCKETS_TCP_TIMEOUT (platformio.ini), once every RECONNECT_MS.

#include "ros_link.h"

#include <WebSocketsClient.h>
#include <WiFi.h>

#include "ros_tab.h"
#include "secrets.h"

#ifndef ROSBRIDGE_PORT
#define ROSBRIDGE_PORT 9090
#endif

namespace {

constexpr uint32_t RECONNECT_MS = 5000;
// Stopping waits this long after the WebSocket close before turning Wi-Fi off. Without it
// rosbridge never sees the close and keeps streaming to a dead socket; its pings (see
// launch/robot.launch.py) are the backstop for resets and power loss.
constexpr uint32_t CLOSE_FLUSH_MS = 100;

enum class Wifi { OFF, JOINING, ONLINE };

WebSocketsClient ws;
bool wsBegun = false;
bool connected = false;
bool justConnected = false;
Wifi wifi = Wifi::OFF;

bool hasWifi() { return WIFI_SSID[0] != '\0'; }
bool hasHost() { return ROSBRIDGE_HOST[0] != '\0'; }

void onEvent(WStype_t type, uint8_t* payload, size_t length) {
  switch (type) {
    case WStype_CONNECTED:
      connected = true;
      justConnected = true;
      Serial.printf("Link: rosbridge connected, RSSI %d dBm\n", WiFi.RSSI());
      break;
    case WStype_DISCONNECTED:
      if (connected) Serial.println("Link: rosbridge disconnected");
      connected = false;
      break;
    case WStype_TEXT:
      rosTabMessage(payload, length);
      break;
    default:
      break;
  }
}

}  // namespace

RosLink rosLinkState() {
  if (wifi == Wifi::OFF) return RosLink::OFF;
  if (!hasWifi() || !hasHost()) return RosLink::UNCONFIGURED;
  if (wifi == Wifi::JOINING) return RosLink::JOINING;
  return connected ? RosLink::ONLINE : RosLink::CONNECTING;
}

void rosLinkStart() {
  wifi = Wifi::JOINING;
  connected = false;
  if (hasWifi()) {
    WiFi.mode(WIFI_STA);
#if !USE_BLE
    // Modem sleep naps the radio between beacons, which stalled /joy for a second or two at
    // a time. With BLE it must stay on: the two share the radio.
    WiFi.setSleep(false);
#endif
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  }
}

void rosLinkStop() {
  if (wifi == Wifi::OFF) return;
  if (wsBegun && connected) {
    ws.disconnect();
    delay(CLOSE_FLUSH_MS);
  }
  connected = false;
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
  wifi = Wifi::OFF;
}

void rosLinkLoop() {
  if (wifi == Wifi::OFF) return;
  bool wifiUp = WiFi.status() == WL_CONNECTED;
  if (wifi == Wifi::JOINING && wifiUp) {
    wifi = Wifi::ONLINE;
    Serial.printf("Link: Wi-Fi joined, RSSI %d dBm\n", WiFi.RSSI());
  }
  if (wifi == Wifi::ONLINE && !wifiUp) {
    wifi = Wifi::JOINING;
    connected = false;
    Serial.printf("Link: Wi-Fi lost, status %d\n", WiFi.status());
  }
  if (wifi != Wifi::ONLINE || !hasHost()) return;

  if (!wsBegun) {
    ws.begin(ROSBRIDGE_HOST, ROSBRIDGE_PORT, "/");
    ws.onEvent(onEvent);
    ws.setReconnectInterval(RECONNECT_MS);
    wsBegun = true;
  }
  ws.loop();
  if (justConnected && connected) rosLinkOnConnect();
  justConnected = false;
}

bool rosLinkSend(const JsonDocument& doc) {
  if (rosLinkState() != RosLink::ONLINE) return false;
  String out;
  serializeJson(doc, out);
  return ws.sendTXT(out);
}
