# EdgeHMI

Embedded Linux Sensor Hub for BeagleBone Black: Qt 6 QML HMI, C++ backend services, MQTT, and I2C/SPI/ADC sensors. Development is phased from a minimal runnable system to a full industrial-style stack.

**Phase 1** delivers: build system, minimal Qt 6 Quick app, one systemd service (sensor-service stub), and a CTest harness.

---

## Architecture

EdgeHMI uses a layered architecture with clear separation of concerns:

- **HMI Layer**: Qt Quick/QML application. Talks to the Application Service over D-Bus. No direct hardware or MQTT logic.
- **Application Service Layer**: Thin D-Bus aggregator (com.edgehmi.Application) that provides a unified interface to the HMI. Forwards requests to backend services. Introduced in Phase 2 to simplify HMI client code and provide a single point for future auth, routing, or multi-client logic.
- **Backend Services**: C++ services (sensor-service, mqtt-bridge) that handle hardware access and MQTT connectivity. Exposed via D-Bus.
- **Hardware Access**: HAL (Hardware Abstraction Layer) for I2C/SPI/ADC; used only by sensor-service.

Data flow: HMI -> Application Service -> Sensor Service -> HAL -> Hardware

---

## Repo layout (Phase 1)

```
EdgeHMI/
├── README.md
├── CMakeLists.txt
├── edgehmi-app/       Qt 6 Quick application (single "EdgeHMI – Running" screen)
├── app-service/       Application Service - D-Bus aggregator (Phase 2)
├── sensor-service/    C++ systemd service (stub that logs "running")
├── tests/             CTest harness; one trivial test
└── docs/              Plan and audit notes
```

---

## Prerequisites

- **Build host:** Linux (Debian/Ubuntu or similar) for native build.
- **Qt 6.2+** with Quick/QML:  
  `apt install qt6-base-dev qt6-declarative-dev`  
  Or install via [Qt Online Installer](https://www.qt.io/download-qt-installer) and set `CMAKE_PREFIX_PATH` to the Qt install.
- **OpenGL dev** (required by Qt6 Gui/Quick on Linux):  
  `apt install libgl1-mesa-dev libglx-dev`
- **CMake 3.16+**, C++17-capable compiler (GCC/Clang).

---

## Build

### Quick build (recommended)

Use the build script for automated builds with 8 parallel jobs:

```bash
python build.py clean-build    # Clean and build
python build.py build          # Build only
python build.py test           # Run tests
python build.py full           # Clean, build, and test
python build.py help           # Show all options
python build.py                # Interactive menu
```

### Manual build

```bash
mkdir build && cd build
cmake ..
cmake --build .
```

Binaries:

- `build/bin/edgehmi-app` — Qt Quick app
- `build/bin/sensor-service` — systemd service binary

---

## Run on host

**Qt app**

```bash
./build/bin/edgehmi-app
```

**Sensor service (foreground)**

```bash
./build/bin/sensor-service
```

Stop with Ctrl+C. Under systemd it runs until signaled.

**Tests**

```bash
python build.py test
# or manually:
cd build && ctest --output-on-failure
```

At least `phase1_sanity` and `sensor_service_running` should pass.

---

## Install and run under systemd

Install prefix defaults to `/usr/local`. To install under `/usr`:

```bash
# Using build script (recommended):
python build.py install

# Or manually:
cd build
cmake .. -DCMAKE_INSTALL_PREFIX=/usr
cmake --build .
sudo cmake --install .
```

Then enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable sensor-service
sudo systemctl start sensor-service
```

Check that it is running and logs "running":

```bash
journalctl -u sensor-service -f
```

You should see: `sensor-service: running`.

---

## Target: BeagleBone Black-

**Image**

Use an official BeagleBoard Debian image (Debian 12+ Bookworm or later) from [beagleboard.org](https://beagleboard.org/latest-images). Prefer the IoT image when available. For a custom BSP or reproducible image, use Yocto; Phase 1 does not define a custom image recipe.

**Rootfs**

The image should provide:

- Qt 6 (Quick, QML), X11 or Wayland/Weston
- systemd, build tools if you build on-device

Build on the host (native or cross-compile) and copy `edgehmi-app` and `sensor-service` onto the BBB, or build on the BBB if Qt and CMake are installed there.

**Run on BBB**

1. Copy `build/bin/edgehmi-app` and `build/bin/sensor-service` to the BBB (e.g. `/usr/local/bin` or `/usr/bin`).
2. Install and enable the `.service` file as in “Install and run under systemd” above, adjusting paths if your prefix is not `/usr`.
3. Run the Qt app manually from a desktop or SSH session:
   ```bash
   ./edgehmi-app
   ```
   Or run it at login: add a systemd user service or a `.desktop` file in an autologin session (see your display manager / Weston docs).

---

## Run Qt app at boot (optional)

- **systemd user service:** Create a user unit that runs after the graphical session and starts `edgehmi-app`.
- **Autologin + .desktop:** In the autologin user’s session, add a `.desktop` file that runs `edgehmi-app` (e.g. in `~/.config/autostart/` or the session’s startup list).

Exact steps depend on whether you use X11 or Wayland and which session/display manager is used; the plan does not prescribe one method.

---

## Phase 1 validation

- BBB boots from image/SD; systemd starts.
- `sensor-service` is enabled and active; `journalctl -u sensor-service` shows “running” (or equivalent).
- Qt app starts manually or via autostart and shows the minimal “EdgeHMI – Running” screen.
- README is enough for another engineer to build and run app + service on BBB.
- `ctest` runs and at least one test (e.g. `sensor_service_running`) passes.

**Phase 1 Status:** PASSED ([audit report](docs/phase1-audit.md))

---

## Documentation

- [Phase Development Plan](.cursor/plans/edgehmi_sensor_hub_phases_4d8e86bb.plan.md) - Full phased development plan
- [Plan Audit](docs/plan-audit.md) - Audit findings and improvements
- [Phase 1 Audit](docs/phase1-audit.md) - Phase 1 validation report
- [Application Service](docs/application-service.md) - Architecture and design of the Application Service layer

## Later phases (plan only)

- **Phase 2:** D-Bus contract; Application Service aggregator; HMI calls Application Service.
- **Phase 3:** HAL and one I2C sensor.
- **Phase 4:** Multi-sensor, ADC/SPI, channel model.
- **Phase 5:** MQTT bridge service.
- **Phases 6–8:** HMI screens, alarms/logging, packaging and docs.

See [Phase Development Plan](.cursor/plans/edgehmi_sensor_hub_phases_4d8e86bb.plan.md) for the full plan.
