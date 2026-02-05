// Application Service - D-Bus aggregator for EdgeHMI
// This service provides a unified interface between the HMI and backend services
// It forwards requests from the HMI to sensor-service and mqtt-bridge

#include <QCoreApplication>
#include <QDBusConnection>
#include <QDBusError>
#include <QDebug>
#include <iostream>

int main(int argc, char *argv[])
{
    QCoreApplication app(argc, argv);
    
    std::cout << "app-service: starting" << std::endl;
    
    // Connect to the system bus
    QDBusConnection bus = QDBusConnection::systemBus();
    if (!bus.isConnected()) {
        std::cerr << "app-service: cannot connect to D-Bus system bus: "
                  << bus.lastError().message().toStdString() << std::endl;
        return 1;
    }
    
    // Register the service name on the bus
    if (!bus.registerService("com.edgehmi.Application")) {
        std::cerr << "app-service: cannot register service name: "
                  << bus.lastError().message().toStdString() << std::endl;
        return 1;
    }
    
    std::cout << "app-service: registered on D-Bus as com.edgehmi.Application" << std::endl;
    std::cout << "app-service: running (Phase 2 stub - will forward to sensor-service when implemented)" << std::endl;
    
    // Service loop - will handle D-Bus method calls
    // In Phase 2, this will include adaptors that forward to com.edgehmi.Sensor
    return app.exec();
}
