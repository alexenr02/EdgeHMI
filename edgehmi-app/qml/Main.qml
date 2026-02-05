// Single screen for Phase 1: "EdgeHMI – Running"

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window

Window {
    width: 640
    height: 480
    visible: true
    title: "EdgeHMI"

    Frame {
        anchors.centerIn: parent
        padding: 24

        ColumnLayout {
            spacing: 12

            Label {
                text: "EdgeHMI – Running"
                font.pixelSize: 22
                Layout.alignment: Qt.AlignHCenter
            }

            Label {
                text: "Phase 1 minimal app"
                font.pixelSize: 14
                opacity: 0.8
                Layout.alignment: Qt.AlignHCenter
            }
        }
    }
}
