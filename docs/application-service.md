# Application Service

The Application Service is a thin D-Bus aggregator that provides a unified interface between the HMI and backend services in EdgeHMI.

## Purpose

The Application Service acts as a single point of contact for the HMI layer, simplifying client code and providing a centralized location for:

- Request routing and forwarding to backend services (sensor-service, mqtt-bridge)
- Future authentication and authorization logic
- Multi-client session management
- API versioning and backward compatibility

## Architecture Position

```
HMI (QML) -> Application Service -> Backend Services (sensor-service, mqtt-bridge)
                                 -> Hardware (via sensor-service -> HAL)
```

The HMI never talks directly to backend services. All communication flows through the Application Service on D-Bus.

## D-Bus Interface

- **Bus**: System bus (requires system D-Bus access)
- **Well-known name**: `com.edgehmi.Application`
- **Object path**: `/com/edgehmi/Application` (to be defined in Phase 2)
- **Interfaces**: To be defined in Phase 2 with D-Bus XML

## Implementation (Phase 2)

Phase 2 will add:

- D-Bus XML interface definitions for `com.edgehmi.Application`
- Method adaptors that forward sensor requests to `com.edgehmi.Sensor`
- Property/signal forwarding from backend services to HMI
- Unit tests for the forwarding logic

## Current Status (Phase 1)

The Application Service currently:

- Registers on the system bus as `com.edgehmi.Application`
- Runs as a systemd service with proper dependencies
- Logs startup and readiness
- Provides a foundation for Phase 2 implementation

## Building and Running

The Application Service is built as part of the main EdgeHMI build:

```bash
python3 build.py build
```

Binary location: `build/bin/app-service`

To run manually:

```bash
./build/bin/app-service
```

To install and run as a systemd service:

```bash
python3 build.py install
sudo systemctl daemon-reload
sudo systemctl enable app-service
sudo systemctl start app-service
```

Check status:

```bash
sudo systemctl status app-service
journalctl -u app-service -f
```

## Service Dependencies

The Application Service systemd unit:

- Starts `After=dbus.service sensor-service.service`
- Has `Wants=sensor-service.service` to ensure backend is available
- Should start before the HMI application

## Design Rationale

Option A (Application Service) was chosen over Option B (direct HMI to backend) because:

1. **Separation of concerns**: HMI only needs to know one D-Bus interface
2. **Flexibility**: Easy to add new backend services without changing HMI
3. **Future-proof**: Central point for auth, routing, and multi-client logic
4. **Testability**: Can mock the Application Service for HMI testing without backend

## See Also

- Main plan: `.cursor/plans/edgehmi_sensor_hub_phases_4d8e86bb.plan.md`
- Audit report: `docs/plan-audit.md` (Section 1: Architecture and Diagram Mismatch)
- README: `README.md` (Architecture section)
