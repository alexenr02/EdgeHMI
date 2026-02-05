# Qt 6 Quick app – single screen "EdgeHMI – Running".
# Compatible with Qt 6.2+

find_package(Qt6 REQUIRED COMPONENTS Quick)

# Manual setup for Qt < 6.3 (no qt_standard_project_setup)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTOUIC ON)
set(CMAKE_AUTORCC ON)

qt_add_executable(edgehmi-app
    main.cpp
)

qt_add_qml_module(edgehmi-app
    URI EdgeHMI
    VERSION 1.0
    QML_FILES
        qml/Main.qml
)

target_link_libraries(edgehmi-app PRIVATE Qt6::Quick)

# Install app and QML resources for deployment
install(TARGETS edgehmi-app
    RUNTIME DESTINATION bin
)

# Optional: install for BBB; adjust prefix when cross-installing
if(CMAKE_INSTALL_PREFIX_INITIALIZED_TO_DEFAULT)
    set(CMAKE_INSTALL_PREFIX "/usr/local" CACHE PATH "Install prefix" FORCE)
endif()
