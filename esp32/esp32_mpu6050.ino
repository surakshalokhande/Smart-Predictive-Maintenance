#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <MPU6050.h>
const char* WIFI_SSID="YOUR_WIFI_NAME";
const char* WIFI_PASSWORD="YOUR_WIFI_PASSWORD";
const char* SERVER_URL="http://YOUR_LAPTOP_IP:5000/api/sensor";
#define SDA_PIN 8
#define SCL_PIN 9
MPU6050 mpu;
void setup(){Serial.begin(115200);Wire.begin(SDA_PIN,SCL_PIN);mpu.initialize();if(!mpu.testConnection()){Serial.println("MPU6050 ERROR");while(1)delay(1000);}mpu.setFullScaleAccelRange(MPU6050_ACCEL_FS_2);WiFi.begin(WIFI_SSID,WIFI_PASSWORD);while(WiFi.status()!=WL_CONNECTED){delay(500);Serial.print(".");}Serial.println();Serial.print("ESP32 IP: ");Serial.println(WiFi.localIP());}
void loop(){if(WiFi.status()!=WL_CONNECTED){WiFi.reconnect();delay(1000);return;}static unsigned long t=0;if(millis()-t>=250){t=millis();int16_t x,y,z;mpu.getAcceleration(&x,&y,&z);float s=9.80665/16384.0;float ax=x*s,ay=y*s,az=z*s;String p="{\"ax\":"+String(ax,4)+",\"ay\":"+String(ay,4)+",\"az\":"+String(az,4)+"}";HTTPClient h;h.begin(SERVER_URL);h.addHeader("Content-Type","application/json");int code=h.POST(p);Serial.printf("HTTP %d %s\n",code,p.c_str());h.end();}}
