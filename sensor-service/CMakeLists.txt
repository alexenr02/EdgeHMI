# C++ systemd service – Phase 1 stub that logs "running".

include(GNUInstallDirs)
add_executable(sensor-service main.cpp)
target_link_libraries(sensor-service PRIVATE)

# Install binary
install(TARGETS sensor-service
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)

# Generate .service with actual install path, then install
configure_file(sensor-service.service.in sensor-service.service @ONLY)
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/sensor-service.service
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/systemd/system
    COMPONENT service
)
