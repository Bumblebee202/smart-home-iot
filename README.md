# Smart Home IoT

An educational IoT project focused on improving residential energy efficiency through adaptive heating, automated lighting, occupancy detection, edge computing, and cloud analytics.

Developed as part of a university course project (variants 1/9/9).

## Overview

The system monitors environmental conditions and controls heating and lighting according to room occupancy, temperature, and illuminance.

The embedded system is simulated using Wokwi. Data processing, storage, and analysis are performed in a Docker-based Python environment.

No physical hardware is required.

## Architecture

```mermaid
flowchart TD
    A[Sensors] --> B[ESP32 / MicroPython]
    B --> C[Heating and Lighting]
    B --> D[OLED Display]
    B --> E[MQTT Broker]
    E --> F[Edge Computing]
    G[Synthetic Data Generator] --> F
    F --> H[(SQLite)]
    F --> I[Data Analysis]
    I --> J[Matplotlib]
    I --> K[Data Compression]
    K --> L[Firebase Realtime Database]
    L --> M[Google Colab / REST API]
```

The embedded controller operates independently of network availability. MQTT communication is handled separately from local control logic.

## Technologies

| Component | Technology |
|---|---|
| Microcontroller | ESP32 |
| Firmware | MicroPython |
| Hardware simulation | Wokwi |
| Communication | MQTT |
| Local MQTT broker | Eclipse Mosquitto |
| External MQTT broker | HiveMQ |
| Edge processing | Python 3.12 |
| Local storage | SQLite |
| Visualization | Matplotlib |
| Compression | gzip, zlib, bzip2 |
| Cloud storage | Firebase Realtime Database |
| Cloud authentication | OAuth 2.0 |
| Cloud analytics | Google Colab, Pandas, NumPy |
| Testing | pytest |
| Development environment | Docker, VS Code Dev Containers |

## Hardware configuration

| Component | ESP32 GPIO |
|---|---|
| Indoor DS18B20 | 4 |
| Outdoor DS18B20 | 19 |
| Photoresistor | 34 |
| PIR motion sensor | 27 |
| Lighting relay | 25 |
| Heating relay | 26 |
| OLED SDA | 21 |
| OLED SCL | 22 |

### Control parameters

| Parameter | Value |
|---|---:|
| Comfort temperature | 22 °C |
| Economy temperature | 18 °C |
| Temperature hysteresis | 0.5 °C |
| Lighting activation threshold | 250 lx |
| Lighting deactivation threshold | 350 lx |
| Occupancy timeout | 120 s |
| Sensor polling interval | 1 s |
| Telemetry interval | 10 s |
| Base power consumption | 5 W |
| Heating power | 1500 W |
| Lighting power | 15 W |

Power consumption is calculated using a simulated load model rather than measured by a physical energy meter.

## Repository structure

```text
.
├── .devcontainer/
│   └── devcontainer.json
├── data/
├── edge/
│   ├── main.py
│   ├── simulation.py
│   └── storage.py
├── experiment/
│   ├── cloud.py
│   ├── main.py
│   └── model.py
├── firmware/
│   ├── config.py
│   ├── controllers.py
│   ├── diagram.json
│   ├── main.py
│   ├── publisher.py
│   ├── sensors.py
│   └── ssd1306.py
├── mosquitto/
│   └── mosquitto.conf
├── notebooks/
│   └── smart_home_analysis.ipynb
├── tests/
├── .dockerignore
├── .env.example
├── .gitignore
├── compose.yaml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Requirements

- Docker Engine or Docker Desktop with Docker Compose
- VS Code with the Dev Containers extension
- Wokwi account or access to the online simulator
- Firebase project for cloud integration
- Google Colab for cloud analytics

## Getting started

Open the repository in VS Code and execute:

`Dev Containers: Reopen in Container`

All required Python dependencies and Git are installed automatically during the Docker image build.

The project can also be built directly:

```bash
docker compose build
```

## Local telemetry

Generate 60 synthetic telemetry records:

```bash
python -m edge.main generate --count 60
```

The readings are stored in `data/telemetry.db`.

Start the MQTT receiver inside the Dev Container:

```bash
python -m edge.main listen
```

The local Mosquitto broker is started automatically by the Dev Container configuration.

## Wokwi simulation

1. Create an ESP32 MicroPython project in Wokwi.
2. Copy the contents of the `firmware/` directory into the project.
3. Replace the default `diagram.json` with the provided configuration.
4. Configure the MQTT broker and topic in `config.py`.
5. Start the simulation.
6. Modify sensor values to observe heating and lighting behavior.

To receive telemetry from an external MQTT broker:

```bash
MQTT_HOST=broker.hivemq.com \
MQTT_TOPIC=your-unique-topic/telemetry \
python -m edge.main listen
```

The MQTT topic must match the firmware configuration.

Public MQTT brokers should only be used for educational, non-sensitive telemetry.

## Energy efficiency experiment

Run a deterministic 30-day experiment:

```bash
python -m experiment.main --days 30 --seed 42
```

The experiment generates synthetic environmental and occupancy data at one-minute intervals.

The processing pipeline includes:

- Synthetic telemetry generation
- Missing value and outlier detection
- Data cleaning and interpolation
- SQLite storage
- Statistical analysis
- Energy consumption comparison
- Daily visualization
- Lossless compression

Generated experiment files are stored under `data/experiment/`.

## Experimental results

The following results were obtained using a 30-day simulation with random seed 42.

| Metric | Result |
|---|---:|
| Simulation duration | 30 days |
| Sampling interval | 1 minute |
| Total records | 43,200 |
| Repaired values | 15,618 |
| Remaining missing values | 0 |
| Conventional system consumption | 803.775 kWh |
| IoT system consumption | 672.502 kWh |
| Energy saved | 131.273 kWh |
| Relative energy savings | 16.332% |
| Occupancy and daily consumption correlation | 0.99 |

### Compression results

| Method | Size (bytes) | Size reduction |
|---|---:|---:|
| Original CSV | 2,536,782 | 0% |
| gzip | 529,700 | 79.12% |
| zlib | 541,342 | 78.66% |
| bzip2 | 377,102 | 85.13% |
| bzip2 + Base64 | 502,804 | 80.18% |

bzip2 achieved the smallest compressed dataset in this experiment.

Base64 encoding is used to store compressed binary data in Firebase Realtime Database.

## Firebase integration

Create a Firebase project with Realtime Database and configure a service account.

Store the service account JSON file locally:

```text
secrets/firebase-key.json
```

Configure the database URL:

```bash
export FIREBASE_DATABASE_URL="https://your-database-url"
```

Upload the experiment:

```bash
python -m experiment.cloud upload
```

Download and verify the experiment:

```bash
python -m experiment.cloud verify
```

The cloud module targets the 30-day experiment with seed 42.

Data integrity is verified using SHA-256 checksums and byte-by-byte comparison of the original and downloaded datasets.

## Google Colab

Open `notebooks/smart_home_analysis.ipynb` in Google Colab.

Configure the Firebase database URL in the notebook if using a different Firebase project.

Add a Colab secret named `FIREBASE_KEY_JSON` containing the service account JSON and enable notebook access.

Run all notebook cells.

The notebook uses the Firebase REST API with OAuth 2.0 authentication and performs:

- Remote dataset retrieval
- Base64 decoding
- bzip2 decompression
- SHA-256 verification
- Timestamp validation
- Descriptive statistics
- Independent energy consumption calculations
- Daily energy and occupancy visualization
- Correlation analysis

No additional Firebase Admin SDK installation is required in Colab.

## Testing

Run automated tests:

```bash
python -m pytest -q
```

Expected result:

```text
6 passed
```

Check Python dependency consistency inside the Dev Container:

```bash
python -m pip check
```

## Security

- Never commit Firebase service account credentials.
- Keep private keys inside the ignored `secrets/` directory.
- Store Colab credentials using Colab Secrets.
- Keep Firebase database access restricted.
- Use unique MQTT topics when connecting to public brokers.
- Do not transmit sensitive information through public MQTT brokers.
- The local Mosquitto broker permits anonymous access for educational purposes only.
- The local MQTT port is bound to localhost.

## Limitations

- Hardware operation is simulated in Wokwi.
- Energy consumption is calculated rather than physically measured.
- The thermal model is illustrative and has not been calibrated against a real building.
- Experimental results depend on the selected model parameters and occupancy patterns.
- Interpolation may introduce small nonzero illuminance values during nighttime.
- MQTT telemetry may be lost during network interruptions.
- The reported energy savings should not be interpreted as guaranteed savings in real residential buildings.

## Conclusion

The project demonstrates an end-to-end IoT architecture combining autonomous embedded control, edge processing, local storage, lossless compression, cloud integration, and statistical analysis.

Under the selected simulation conditions, adaptive heating and lighting reduced modeled energy consumption by approximately 16.33% compared with the conventional system.