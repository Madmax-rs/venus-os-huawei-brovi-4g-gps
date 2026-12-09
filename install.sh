#!/bin/bash
SUB="raw"
HOST="githubusercontent.com"
USER="Madmax-rs"
PROJECT="venus-os-huawei-brovi-4g-gps"
REPO="https://$SUB.$HOST/$USER/$PROJECT/main"

echo "=== Installiere Venus OS Huawei / Brovi 4G & GPS ==="

pkill -f huawei_modem 2>/dev/null
mkdir -p /data/udev

# Dateien herunterladen
curl -sSL "$REPO/99-brovi-4g.rules" -o /data/udev/99-brovi-4g.rules
curl -sSL "$REPO/huawei_modeswitch.py" -o /data/huawei_modeswitch.py
curl -sSL "$REPO/huawei_modem.py" -o /data/huawei_modem.py

chmod +x /data/huawei_modeswitch.py /data/huawei_modem.py

# udev-Regel aktivieren
cp /data/udev/99-brovi-4g.rules /etc/udev/rules.d/
udevadm control --reload-rules

# Classic GUI Setting registrieren
dbus -y com.victronenergy.settings /Settings AddSettings '%[{"path": "/Modem/DeviceInstance", "default": 0, "min": 0, "max": 100}]' >/dev/null 2>&1

# Update-sicheren Autostart in /data/rc.local einrichten
if [ ! -f /data/rc.local ]; then
    echo "#!/bin/sh" > /data/rc.local
fi
grep -q "99-brovi-4g.rules" /data/rc.local || echo "cp /data/udev/99-brovi-4g.rules /etc/udev/rules.d/ 2>/dev/null && udevadm control --reload-rules 2>/dev/null" >> /data/rc.local
grep -q "huawei_modeswitch.py" /data/rc.local || echo "python3 /data/huawei_modeswitch.py" >> /data/rc.local
chmod +x /data/rc.local

# Sofort ausführen & starten
python3 /data/huawei_modeswitch.py
echo "Installation abgeschlossen! Stick, Live-Balken und GPS sind aktiv."
