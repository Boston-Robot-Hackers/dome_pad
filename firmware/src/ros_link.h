#pragma once
// The pad's one connection to ROS: Wi-Fi, then a WebSocket to rosbridge on the robot (the Pi).
// The Drive tab publishes /joy through it and the ROS tab subscribes through it.
// Wi-Fi credentials and the rosbridge address are in secrets.h (see secrets.h.sample).

#include <ArduinoJson.h>

// Where the connection stands, for the status bar's Wi-Fi indicator.
enum class RosLink {
  OFF,           // not started (only with USE_BLE, where Wi-Fi runs just for the ROS tab)
  JOINING,       // joining Wi-Fi
  CONNECTING,    // on Wi-Fi, connecting to rosbridge
  ONLINE,        // connected to rosbridge
  UNCONFIGURED,  // WIFI_SSID or ROSBRIDGE_HOST missing from secrets.h
};
RosLink rosLinkState();

void rosLinkStart();  // turn Wi-Fi on and start connecting
void rosLinkStop();   // close the WebSocket and turn Wi-Fi off
void rosLinkLoop();   // call every loop
// Sends one rosbridge message. Returns false, sending nothing, unless ONLINE.
bool rosLinkSend(const JsonDocument& doc);

// Called from rosLinkLoop each time rosbridge (re)connects. rosbridge forgets a client's
// advertisements and subscriptions when it disconnects. Defined in main.cpp.
void rosLinkOnConnect();
