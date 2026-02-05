# EdgeHMI – Phase 1: app, sensor-service, tests.
# Target: BeagleBone Black | Debian 12+ | Qt 6 QML | C++ backend | systemd

cmake_minimum_required(VERSION 3.16)
project(EdgeHMI VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Output and install dirs
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)

# Subprojects
add_subdirectory(edgehmi-app)
add_subdirectory(app-service)
add_subdirectory(sensor-service)

# Tests (ctest); at least one trivial test so harness exists early
enable_testing()
add_subdirectory(tests)
