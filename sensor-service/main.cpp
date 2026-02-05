// Sensor service – Phase 1 stub: runs under systemd and logs "running".
// No D-Bus or hardware yet; proves the service model.
// --once: print "running" and exit (used by ctest).

#include <iostream>
#include <chrono>
#include <thread>
#include <csignal>
#include <cstdlib>
#include <cstring>

static volatile sig_atomic_t g_running = 1;

static void signal_handler(int)
{
    g_running = 0;
}

int main(int argc, char *argv[])
{
    bool once = (argc >= 2 && std::strcmp(argv[1], "--once") == 0);

    signal(SIGINT, signal_handler);
    signal(SIGTERM, signal_handler);

    // Log "running" so journalctl can confirm the service is up
    std::cout << "sensor-service: running" << std::endl;
    std::cerr << "sensor-service: running" << std::endl;

    if (once)
        return 0;

    while (g_running)
        std::this_thread::sleep_for(std::chrono::seconds(1));

    std::cout << "sensor-service: exiting" << std::endl;
    return 0;
}
