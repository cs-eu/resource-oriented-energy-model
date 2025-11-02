# Resource-Oriented Energy Analysis for IoT Sensors (ESP32)

This project implements a **resource-oriented energy analysis methodology** for the **Espressif ESP32** microcontroller platform.
It provides fine-grained tracing of task execution and resource states to estimate **per-task and per-resource energy consumption**, enabling developers to identify energy hotspots and optimize IoT firmware for battery-powered deployments.

---

## Overview

Traditional energy measurement techniques capture only the total system power.
This project extends the analysis by attributing energy consumption to **specific software tasks and hardware resources**.

The methodology includes:

* **Firmware instrumentation** for tracing task and resource state changes.
* **Protobuf-based message encoding** for efficient trace collection.
* **Python-based unpacking and modeling tools** for energy estimation.
* **Grafana dashboards** for visualization of power, energy, and resource usage.

---

## Repository Structure

```
ESP32-Energy-Analysis/
├── firmware/            # ESP32 firmware components
│   ├── trace_task/      # Task-level tracing macros and logic
│   ├── trace_resource/  # Resource-level tracing instrumentation
│   ├── ssd1306/         # OLED driver (extended for substate tracing)
│   └── CMakeLists.txt
├── protobuf/            # TraceMessage definitions and generated files
│   └── tracemessage.proto
├── host/                # Host-side scripts for unpacking and visualization
│   └── unpack.py
├── docs/                # Documentation, diagrams, and thesis materials
├── ESP-Tracing.json     # Grafana dashboard for visualization
└── README.md            # You are here
```

---

## Software Requirements

To reproduce and use the energy analysis workflow, the following software must be installed:

* [ESP-IDF](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/get-started/)
* [OpenOCD](http://openocd.org/)
* Telnet
* [InfluxDB](https://www.influxdata.com/)
* [Grafana](https://grafana.com/)

---

## Project Configuration

1. Place the following folders under your ESP-IDF project’s `components/` directory:

   ```
   trace_resource/
   trace_task/
   protobuf/
   ssd1306/
   ```

2. In all source files where resource tracing is required, include:

   ```c
   #include "trace_resource.h"
   ```

3. Modify FreeRTOS to enable task-switch tracing:

   ```c
   #ifdef CONFIG_ENERGY_TRACING
   #include "energy_trace_macros.h"
   #endif
   ```

   Insert the above into:
   `<esp_installation_directory>/components/freertos/tasks.c`

4. Enable tracing in `menuconfig`:

   * Set `APPTRACE_DEST_JTAG = "JTAG"`
   * Enable `ENERGY_TRACING`

---

## Tracing of Resources

Use the function `trace_resource()` at each resource state transition:

```c
esp_err_t trace_resource(Resource resource, State state, char *substate);
```

**Enumerations:**

```c
typedef enum _Resource {
  RESOURCE__BH1750 = 0,
  RESOURCE__DHT11 = 1,
  RESOURCE__LED_EXTERN = 2,
  RESOURCE__GPS = 3,
  RESOURCE__OLED = 4,
  RESOURCE__ULTRASONIC = 5,
  RESOURCE__RELAY = 6,
  RESOURCE__LORA = 7,
  RESOURCE__WIFI = 8,
  RESOURCE__NVS = 9,
  RESOURCE__ESP32 = 10,
  RESOURCE__ESP32_CORE0 = 11,
  RESOURCE__ESP32_CORE1 = 12
} Resource;

typedef enum _State {
  STATE__UNINITIALIZED = 0,
  STATE__INITIALIZING  = 1,
  STATE__IDLE          = 2,
  STATE__RUNNING       = 3,
  STATE__SLEEP         = 4,
  STATE__ERR           = 5
} State;
```

**Example:**

```c
trace_resource(RESOURCE__DHT11, STATE__RUNNING, "");
esp_err_t ret = dht_read_float_data(CAPS_DHT_TYPE, CAPS_DHT_GPIO, &humidity, &temperature);
```

To ensure complete trace coverage from boot:

```c
while (trace_resource(RESOURCE__ESP32, STATE__RUNNING, "") != ESP_OK) {
  vTaskDelay(pdMS_TO_TICKS(50));
}
```

---

## Connecting ESP32 with ESP-PROG

Connect your ESP32 board and ESP-PROG via JTAG according to Espressif’s schematic.
Both devices should be connected to your PC via USB.

---

## Execution Steps

1. **Open terminal 1:**
   Flash and run the firmware:

   ```bash
   idf.py -p /dev/ttyUSB0 flash openocd monitor
   ```

2. **Open terminal 2:**
   Connect to the target via Telnet:

   ```bash
   telnet localhost 4444
   ```

3. **Start trace collection:**

   ```bash
   esp apptrace start file://trace/trace.log 0 -1 -1 0 0
   ```

4. **Stop trace collection:**

   ```bash
   esp apptrace stop
   ```

---

## Using the Energy Model

1. **Set up InfluxDB and Grafana**
   Follow installation guides:

   * [Grafana + InfluxDB Setup](https://grafana.com/docs/grafana/latest/getting-started/get-started-grafana-influxdb/)
   * [InfluxDB Documentation](https://docs.influxdata.com/influxdb/v2.7/tools/grafana/)

2. **Import Grafana dashboard**

   * Navigate to **Dashboards → Import**
   * Upload `ESP-Tracing.json`

3. **Configure Python script**

   * In `host/unpack.py`, edit **line 12** to include your InfluxDB credentials.

4. **Run unpacking and upload**

   ```bash
   python3 host/unpack.py trace.log
   ```

5. **Visualize results**
   Adjust Grafana’s time window to match your trace timestamps (near Unix epoch).

---

## Trace Message Format

Trace messages are defined in **Protocol Buffers**:

```protobuf
message TraceMessage {
  required Resource resource = 1;
  required State state = 2;
  required string task = 3;
  required uint64 timestamp = 4;
  required string substate = 5;
}
```

Each message describes which **task** set which **resource** to which **state**, with an optional **substate**.
Messages are sent via `esp_apptrace_write()` and flushed with `esp_apptrace_flush()` for JTAG communication.

---

## Visualization Example

Grafana displays:

* **Total system power** over time
* **Per-task inclusive energy** breakdown
* **State timelines** for tasks and resources (OLED, Wi-Fi, etc.)
* Correlations between **program actions and power spikes**

---

## Extended Components

The `ssd1306` component has been extended to support **pixel-based substate tracing**.
It overrides the standard pixel-writing methods to count illuminated pixels and report them for energy attribution.


