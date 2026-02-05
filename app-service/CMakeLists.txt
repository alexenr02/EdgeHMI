# Application Service - D-Bus aggregator for EdgeHMI
# Provides unified interface between HMI and backend services

cmake_minimum_required(VERSION 3.16)

project(app-service VERSION 1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find Qt6 for D-Bus support
find_package(Qt6 REQUIRED COMPONENTS Core DBus)

# Create the executable
add_executable(app-service
    main.cpp
)

# Link Qt6 libraries
target_link_libraries(app-service
    PRIVATE
        Qt6::Core
        Qt6::DBus
)

# Install the binary
install(TARGETS app-service
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)

# Install systemd unit file
configure_file(
    app-service.service.in
    ${CMAKE_CURRENT_BINARY_DIR}/app-service.service
    @ONLY
)

install(FILES ${CMAKE_CURRENT_BINARY_DIR}/app-service.service
    DESTINATION ${CMAKE_INSTALL_PREFIX}/lib/systemd/system
)
