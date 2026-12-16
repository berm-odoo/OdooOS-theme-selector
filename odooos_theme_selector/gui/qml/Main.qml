import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Kirigami.ApplicationWindow {
    id: root

    // Start from what the user has now; a theme that is not ours selects nothing.
    property string selectedLayout: backend.initialLayout
    property string selectedAppearance: backend.initialAppearance || "light"
    readonly property bool canApply: selectedLayout !== "" && !backend.busy

    title: qsTr("Odoo-OS Desktop")
    width: Kirigami.Units.gridUnit * 52
    height: Kirigami.Units.gridUnit * 40
    minimumWidth: Kirigami.Units.gridUnit * 26
    minimumHeight: Kirigami.Units.gridUnit * 24

    pageStack.globalToolBar.style: Kirigami.ApplicationHeaderStyle.None
    pageStack.initialPage: Kirigami.ScrollablePage {
        id: page

        title: qsTr("Choose your desktop")

        ColumnLayout {
            spacing: Kirigami.Units.largeSpacing

            Kirigami.Heading {
                Layout.fillWidth: true
                level: 1
                text: backend.firstLogin ? qsTr("Welcome to Odoo-OS") : qsTr("Choose your desktop")
                wrapMode: Text.WordWrap
            }

            QQC2.Label {
                Layout.fillWidth: true
                text: backend.firstLogin
                    ? qsTr("Pick how your desktop looks and works. You can change it again at any time from Odoo-OS Desktop in the application menu.")
                    : qsTr("Pick a layout and an appearance. You can change them again at any time.")
                wrapMode: Text.WordWrap
            }

            Kirigami.InlineMessage {
                id: resultMessage

                Layout.fillWidth: true
                showCloseButton: true
                visible: false
            }

            Kirigami.Heading {
                Layout.topMargin: Kirigami.Units.largeSpacing
                level: 2
                text: qsTr("Layout")
            }

            GridLayout {
                Layout.fillWidth: true
                columns: width > Kirigami.Units.gridUnit * 34 ? 2 : 1
                columnSpacing: Kirigami.Units.largeSpacing
                rowSpacing: Kirigami.Units.largeSpacing

                Repeater {
                    model: backend.layouts

                    // The whole card selects the layout; the radio button says which one is selected.
                    delegate: Kirigami.AbstractCard {
                        id: layoutCard

                        required property var modelData
                        readonly property bool isSelected: root.selectedLayout === modelData.name

                        Layout.fillWidth: true
                        Layout.preferredWidth: 1  // equal columns, whatever the text length
                        Layout.fillHeight: true
                        highlighted: isSelected
                        enabled: !backend.busy
                        onClicked: root.selectedLayout = modelData.name
                        Accessible.ignored: true  // the radio button inside speaks for the card

                        Rectangle {
                            anchors.fill: parent
                            border.color: Kirigami.Theme.highlightColor
                            border.width: 2
                            color: "transparent"
                            radius: Kirigami.Units.cornerRadius
                            visible: layoutCard.isSelected
                        }

                        contentItem: ColumnLayout {
                            spacing: Kirigami.Units.largeSpacing

                            QQC2.RadioButton {
                                Layout.fillWidth: true
                                checked: layoutCard.isSelected
                                font.bold: true
                                text: layoutCard.modelData.title
                                // A mouse click checks and clicks. Of the accessibility actions (screen readers, AT-SPI),
                                // "Press" only clicks and "Toggle" only checks: follow both.
                                onClicked: root.selectedLayout = layoutCard.modelData.name
                                onCheckedChanged: if (checked) root.selectedLayout = layoutCard.modelData.name
                                Accessible.description: layoutCard.modelData.description
                            }

                            Image {
                                Layout.fillWidth: true
                                Layout.preferredHeight: width * 9 / 16
                                asynchronous: true
                                fillMode: Image.PreserveAspectFit
                                mipmap: true
                                source: root.selectedAppearance === "dark" ? layoutCard.modelData.darkPreview : layoutCard.modelData.lightPreview
                                sourceSize.width: 960
                            }

                            QQC2.Label {
                                Layout.fillWidth: true
                                text: layoutCard.modelData.description
                                wrapMode: Text.WordWrap
                            }

                            Item {
                                Layout.fillHeight: true
                            }
                        }
                    }
                }
            }

            Kirigami.Heading {
                Layout.topMargin: Kirigami.Units.largeSpacing
                level: 2
                text: qsTr("Appearance")
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.largeSpacing

                QQC2.ButtonGroup {
                    id: appearanceGroup
                }

                Repeater {
                    model: backend.appearances

                    delegate: QQC2.Button {
                        required property var modelData

                        Layout.fillWidth: true
                        Layout.preferredWidth: 1
                        checkable: true
                        checked: root.selectedAppearance === modelData.name
                        enabled: !backend.busy
                        QQC2.ButtonGroup.group: appearanceGroup
                        display: QQC2.AbstractButton.TextUnderIcon
                        icon.name: modelData.iconName
                        icon.width: Kirigami.Units.iconSizes.medium
                        icon.height: Kirigami.Units.iconSizes.medium
                        text: modelData.title
                        // Both, as for the layout radio buttons.
                        onClicked: root.selectedAppearance = modelData.name
                        onCheckedChanged: if (checked) root.selectedAppearance = modelData.name
                        Accessible.role: Accessible.RadioButton  // one of three, like the layout cards
                        Accessible.description: modelData.description
                        QQC2.ToolTip.text: modelData.description
                        QQC2.ToolTip.visible: hovered
                        QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
                    }
                }
            }

            QQC2.Label {
                Layout.fillWidth: true
                text: backend.appearances.find(appearance => appearance.name === root.selectedAppearance).description
                horizontalAlignment: Text.AlignHCenter
                opacity: 0.7
                wrapMode: Text.WordWrap
            }
        }

        footer: QQC2.ToolBar {
            position: QQC2.ToolBar.Footer

            contentItem: RowLayout {
                spacing: Kirigami.Units.largeSpacing

                QQC2.Label {
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                    text: backend.busy ? qsTr("Applying…") : (root.selectedLayout === "" ? qsTr("Pick a layout first.") : qsTr("Applying replaces your panels with the layout's own."))
                    opacity: 0.7
                }

                QQC2.BusyIndicator {
                    Layout.preferredHeight: applyButton.implicitHeight
                    running: backend.busy
                    visible: running
                }

                QQC2.Button {
                    id: applyButton

                    enabled: root.canApply
                    icon.name: "dialog-ok-apply"
                    text: qsTr("Apply")
                    onClicked: {
                        resultMessage.visible = false;
                        backend.apply(root.selectedLayout, root.selectedAppearance);
                    }
                }
            }
        }
    }

    Connections {
        target: backend

        function onApplyFinished(succeeded, message, details) {
            resultMessage.type = !succeeded ? Kirigami.MessageType.Error : (details ? Kirigami.MessageType.Warning : Kirigami.MessageType.Positive);
            resultMessage.text = details ? message + "\n" + details : message;
            resultMessage.visible = true;
        }
    }
}
