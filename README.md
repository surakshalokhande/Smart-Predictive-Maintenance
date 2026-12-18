# Dynamic Real-Hardware Package
Architecture: DC motor -> MPU6050 -> ESP32-C3 SuperMini -> Wi-Fi -> Flask -> SQLite + Isolation Forest/baseline -> live dashboard.

WIRING:
MPU6050 VCC -> ESP32 3V3
GND -> GND
SDA -> GPIO 8
SCL -> GPIO 9

BACKEND:
cd backend
python -m venv .venv
Windows: .venv\Scripts\activate
Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
Open http://127.0.0.1:5000

ESP32:
Open esp32/esp32_mpu6050.ino in Arduino IDE.
Install a compatible MPU6050 library.
Set Wi-Fi and SERVER_URL. SERVER_URL must use your laptop LAN IP, e.g. http://192.168.1.20:5000/api/sensor. ESP32 and laptop must be on the same Wi-Fi.
Upload and open Serial Monitor at 115200 baud. HTTP 200 means the backend received a reading.

AI:
Run the motor normally, collect at least 50 readings, then click CALIBRATE NORMAL BASELINE. The backend learns normal feature statistics and, when scikit-learn is available, trains Isolation Forest. Current windows are evaluated as NORMAL/WARNING/FAULT from baseline deviation, RMS ratio and anomaly score.

IMPORTANT:
Power the motor separately through a suitable supply/driver. Do not power the motor from an ESP32 GPIO. Do not intentionally damage the motor; demonstrate abnormal vibration only with a safe reversible setup or recorded data.

This dashboard is dynamic: the displayed values, charts, status and prediction are read from the Flask API and SQLite history, not hard-coded website values.
