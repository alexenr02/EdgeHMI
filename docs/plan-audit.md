# Plan Audit: Embedded Linux Sensor Hub Phases

Audit of the phased development plan for EdgeHMI. Findings are grouped by category with concrete improvements.

---

## 1. Architecture and Diagram Mismatch

**Issue:** The architecture diagram shows QML -> **Application Service** -> Sensor Service and MQTT Bridge. The plan never introduces a dedicated "Application Service" as a deliverable. Phase 2 has QML calling the backend (sensor-service) directly; `com.edgehmi.Application` is optional.

**Improvement:** Choose one and document it:

- **Option A:** Add an explicit "Application Service" in Phase 2: a thin D-Bus aggregator that the HMI talks to; it forwards to sensor-service and mqtt-bridge. Then the diagram matches. Deliverables: `app-service/` or extend `sensor-service` with an app-facing interface. **[IMPLEMENTED - Feb 2026]**
- **Option B:** Change the diagram so QML talks directly to Sensor Service and (if needed) MQTT Bridge for status. Remove or rename "AppSvc" to "HMI" and show HMI -> SensorSvc, HMI -> MqttSvc for status only.

Recommendation: Option B is simpler for 8 phases; Option A pays off if you later add auth, routing, or multi-client logic in one place.

**Implementation Status:** Option A was chosen and implemented. The Application Service (`app-service/`) acts as a thin D-Bus aggregator on the system bus (`com.edgehmi.Application`) that provides a unified interface to the HMI and forwards requests to backend services.

---

## 2. Phase 1 – Foundation

| Finding | Improvement |
|--------|-------------|
| **Debian versions** | "Buster/Bullseye" is outdated. Current BBB images are Debian 12 (Bookworm) and 13. Use "Debian 12+ (Bookworm or later)" or reference beagleboard.org IoT images explicitly. |
| **Image choice** | "Yocto or debian-based" is broad. Add one line: "Recommended: official BeagleBoard Debian IoT image for faster iteration; Yocto when a custom BSP or reproducible image is required." |
| **Qt app startup** | Validation says "Qt app launches" but not when. Clarify: "App can be started manually or via autostart/session (e.g. systemd user service or .desktop in autologin session)." Add to README deliverables: how to run at boot (optional). |
| **D-Bus bus** | Not in Phase 1, but when you add D-Bus in Phase 2, decide session vs system bus early. For a single-user, display-attached device, **system bus** is usual. State in Phase 2: "Use system bus; document bus name and well-known name in README." |

---

## 3. Phase 2 – D-Bus Contract

| Finding | Improvement |
|--------|-------------|
| **Application vs sensor** | If you keep "Application" optional, add: "If Application is skipped, QML connects directly to `com.edgehmi.Sensor`; document object path and interface names in README." |
| **Service discovery** | Add to deliverables: "Document D-Bus well-known name (e.g. `com.edgehmi.Sensor`), object path (e.g. `/com/edgehmi/Sensor`), and required interfaces so HMI and future MQTT bridge can discover the service." |

---

## 4. Phase 3 – First Sensor

| Finding | Improvement |
|--------|-------------|
| **HAL naming** | Components say "libedgehal or in-tree HAL"; repo layout uses `hal/` only. Use one convention: e.g. "In-tree `hal/` (or optional `libedgehal` if split later)." Deliverables: use `hal/` consistently. |
| **BBB ADC** | Phase 4 mentions "BBB's internal ADC". For clarity in Phase 3, add: "HAL is designed so a future BBB built-in ADC driver (IIO/sysfs, e.g. `/sys/bus/iio/devices/iio:device0/in_voltage*_raw`) can be added in Phase 4 without changing the SensorDriver interface." |
| **Device tree** | "Device tree overlay and/or udev rules if needed" is vague. Add: "Document the exact overlay (e.g. BB-I2C1 or BB-ADC) and udev rules if HAT/cape naming is used; reference beagleboard.org overlays." |

---

## 5. Phase 4 – Multi-Sensor

| Finding | Improvement |
|--------|-------------|
| **Config format** | Components say "JSON or keyfile"; deliverables say "sensors.json (or .conf)". Pick a default: e.g. "Primary: `sensors.json`. Optional: keyfile/INI if preferred for deployment." Avoid drifting between "JSON or keyfile" and ".conf" without defining both. |
| **ADC in scope** | Explicitly list "BBB built-in ADC (IIO sysfs) and/or external ADC chip" in deliverables so "at least two sensor types" unambiguously includes one non-I2C path. |
| **Channel schema** | D-Bus "Channels (array of {id, value, unit, status})" is good. Add: "Define status enum (e.g. ok, error, offline) and document in D-Bus API section of README." |

---

## 6. Phase 5 – MQTT Bridge

| Finding | Improvement |
|--------|-------------|
| **systemd deps** | Deliverables say "build, systemd unit" but not ordering. Add: "systemd unit with `After=sensor-service.service` and `Wants=sensor-service.service` (or `Requires=` if broker must always see data)." |
| **Data flow** | "subscribes (or polls)" leaves two designs. Prefer one: "MQTT bridge subscribes to D-Bus signals from the sensor service for real-time updates; document fallback to polling (e.g. if signals are unavailable) as optional." |
| **Broker placement** | Validation says "Mosquitto runs on BBB or host". Add one line: "Recommend running broker on BBB for standalone operation; document broker install and config (e.g. `/etc/mosquitto/`) in README." |

---

## 7. Phase 6 – HMI Screens

| Finding | Improvement |
|--------|-------------|
| **Parallelism** | Phase 6 does not depend on Phase 5 (HMI stays off MQTT). Add: "Phase 6 can start as soon as Phase 4 is done; order after Phase 5 is for narrative only." |
| **Reference resolution** | You mention 480x272 and 800x480. Add: "Pick one reference resolution (e.g. 800x480) as primary; verify 480x272 with scaling or layout rules." |

---

## 8. Phase 7 – Alarms and Robustness

| Finding | Improvement |
|--------|-------------|
| **Alarm config location** | Specify where limits live: "Alarm thresholds and hysteresis live in the same channel config (e.g. per channel in `sensors.json`) or in a separate `alarms.json`; choose one and document in README." |
| **24h soak** | "No resource leaks after 24h soak" is a strong validation. Add: "Consider 24h soak as stretch; minimum: clean restart and no leaks after 1h run and several restart cycles." |
| **Alarm semantics** | Add: "Define alarm lifecycle: active/cleared, optional acknowledge; document in Operations so HMI and MQTT clients align." |

---

## 9. Phase 8 – Packaging and Docs

| Finding | Improvement |
|--------|-------------|
| **One-click vs README** | Goal says "one-click deploy"; validation says "fresh clone + README allows build, package, install". Align: e.g. "Single-command or minimal-step deploy from a fresh clone (e.g. `make install` or `./install.sh` plus README)." |
| **License** | "license" in deliverables is vague. Add: "Include a license file (e.g. MIT or Apache-2.0) and mention it in README." |

---

## 10. Gaps – Security, Testing, CI

| Gap | Improvement |
|-----|-------------|
| **Security** | No phase covers TLS (MQTT, broker), D-Bus policy (e.g. `com.edgehmi.*`), or config/file sanity. Add to Practices or Phase 8: "Security: TLS for MQTT and D-Bus policies are out of scope for the initial phases; document as future work and avoid storing credentials in repo." |
| **Tests** | Practices say "unit tests for HAL and D-Bus where practical" but no phase owns the first test or CI. Add to Phase 1 or 2: "Add a CMake target for tests (e.g. `ctest`) and at least one unit test (e.g. HAL interface mock or D-Bus stub) so the test harness exists early." |
| **CI** | Optional but useful for portfolio: "Consider a single CI job (e.g. build on push, run tests) and note in README." |

---

## 11. Repo Layout and Table

| Finding | Improvement |
|--------|-------------|
| **Layout title** | "Recommended Repo Layout (by end of Phase 4)" includes `mqtt-bridge-service/`, which is from Phase 5. Use "by end of Phase 5" or show two snapshots: "After Phase 4" (no mqtt-bridge) and "After Phase 5" (with mqtt-bridge). |
| **Summary table** | The Phase Summary Table has extra pipes/spaces (e.g. `\|-------\|`), which can break some Markdown renderers. Use standard `| --- |` style for column alignment. |

---

## 12. Practices – Small Additions

- **Config:** Add: "No hardcoded hostnames, IPs, or device paths; all in config or env."
- **Errors:** Already strong; add: "On fatal config or init failure, services exit with non-zero and log a single clear reason."
- **Comments:** Already aligned with "simple developer recall"; no change.

---

## 13. Summary of Priorities

| Priority | Action |
|----------|--------|
| **High** | Resolve Application Service vs direct HMI–sensor wiring and fix the diagram (Section 1). |
| **High** | Set Debian 12+ and system bus in Phases 1–2 (Section 2, 3). |
| **High** | Fix repo layout title and summary table (Section 11). |
| **Medium** | Unify config format and alarm config location (Sections 5, 8). |
| **Medium** | Add systemd ordering for mqtt-bridge and prefer D-Bus signals over polling (Section 6). |
| **Medium** | Add a short Security and Test-harness policy (Section 10). |
| **Low** | Clarify Qt autostart, reference resolution, 24h soak, one-click wording (Sections 2, 6, 7, 8). |

---

*Audit applies to the plan as of the audit date; adjust choices (e.g. Application Service vs direct D-Bus) to match how you want the system to evolve.*

---

**Status:** Audit findings were applied to the plan. The plan file was updated to reflect the improvements above (architecture diagram, Phase 1–8 deliverables/validation, repo layout, practices).

**Update (Feb 2026):** Option A (Application Service) has been implemented. Architecture diagram, Phase 2 deliverables, and repo layout have been updated. The `app-service/` directory includes implementation, systemd unit file, and CMake integration.

---

## Latest Audit (Jan 2025)

Second pass to catch remaining gaps, inconsistencies, and errors. Fixes applied to the plan:

| Finding | Fix applied |
|--------|-------------|
| **Phase 2 unit test wording** | "HAL mock" is wrong in Phase 2 (HAL is Phase 3). Changed to "service mock" in Phase 2 deliverables and in Practices. |
| **Phase 4 / Phase 5 data flow** | Phase 5 says the MQTT bridge subscribes to D-Bus signals; Phase 4 did not state that the sensor service emits them. Added to Phase 4 Components: "and signals on channel updates so the MQTT bridge (Phase 5) can subscribe." |
| **Phase 4 deliverable** | Phase 4 deliverable line could explicitly mention "signals on channel updates for MQTT bridge (Phase 5)". Components already state it; some plan lines use Unicode curly quotes, which can block in-place edits—consider normalizing to ASCII quotes in the plan for easier editing. |
| **Phase 5 MQTT bridge D-Bus** | Architecture allows "HMI optionally MQTT bridge for status" but Phase 5 did not define that API. Added to Phase 5 Components: "Optional D-Bus interface for bridge status (e.g. `ConnectionStatus`, `BrokerConnected`) if the HMI needs to show MQTT connectivity; document in README when used." |
| **Phase 7 watchdog scope** | "service publishes alive" was ambiguous. Clarified to: "sensor-service (and optionally mqtt-bridge) publishes 'alive' or responds to D-Bus 'Ping'." |
| **Phase Summary Table** | Table rows had double leading pipes and blank rows between each row, which can break Markdown. Normalized to standard `\| --- \|` separator and single-line rows. |
| **Practices test example** | Practices still said "D-Bus stub or HAL mock"; aligned with Phase 2 by changing to "D-Bus stub or service mock." |

**Still consistent:** Architecture (Option B) and diagram match. Debian 12+, system bus, repo layout "by end of Phase 5", config format, alarm location, and 24h soak wording all match the first audit. No new contradictions found.
