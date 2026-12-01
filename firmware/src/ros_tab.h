#pragma once
// ROS tab: publish rates of a few topics (now /odom and /scan), from rosbridge on the robot.
// The connection is ros_link's; the tab subscribes only while it is open, so no topic data
// arrives while driving.

#include <Arduino.h>

void rosTabStart();      // the tab was opened: subscribe once rosbridge lists the topics
void rosTabStop();       // the tab was closed: unsubscribe
void rosTabLoop();       // call every loop while the tab is open
void rosTabDraw();       // draw the whole page
void rosTabOnConnect();  // rosbridge (re)connected: its subscriptions are gone
void rosTabMessage(uint8_t* payload, size_t length);  // a message from rosbridge
