# Phase 1 test harness – at least one trivial test so ctest exists early.
# sensor-service is built by sibling dir sensor-service/ and is globally visible.

add_test(NAME sensor_service_running
    COMMAND $<TARGET_FILE:sensor-service> --once
)
set_tests_properties(sensor_service_running PROPERTIES
    PASS_REGULAR_EXPRESSION "sensor-service: running"
    WORKING_DIRECTORY ${CMAKE_BINARY_DIR}
)

add_test(NAME phase1_sanity COMMAND ${CMAKE_COMMAND} -E echo "Phase 1 test harness OK")
