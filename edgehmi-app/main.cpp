// EdgeHMI Qt Quick app – loads QML and runs the main window.
// Compatible with Qt 6.2+

#include <QGuiApplication>
#include <QQmlApplicationEngine>
#include <QUrl>

int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    QQmlApplicationEngine engine;

    // Load main QML from module resource (Qt 6.2+ compatible)
    const QUrl url(QStringLiteral("qrc:/qt/qml/EdgeHMI/qml/Main.qml"));
    engine.load(url);

    if (engine.rootObjects().isEmpty())
        return -1;

    return app.exec();
}
