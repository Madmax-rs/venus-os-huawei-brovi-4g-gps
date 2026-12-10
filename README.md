# venus-os-huawei-brovi-4g-gps
Integrates Huawei HiLink 4G/LTE USB modems into Victron Venus OS (GUI v1 &amp; v2) with live signal bars, operator info, and Cell-ID fallback GPS for VRM Portal

<p align="left">
  <img src="Images/gui-v2-4G.png" alt="Venus OS huawei brovi 4g gps" width="75%">
</p>

# Venus OS – Huawei / Brovi E3372-325 4G Stick (Auto-Modeswitch, Live-Signal & Cell-ID GPS)

Dieses Projekt macht den **Brovi / Huawei E3372-325 LTE-USB-Stick** (und kompatible HiLink-Sticks mit ID `12d1:1f01` → `12d1:155e`) vollautomatisch und **ohne zusätzliche Pakete** unter **Victron Venus OS** (Raspberry Pi / Cerbo GX) nutzbar.

## Warum dieser Stick?
Der **Brovi / Huawei E3372-325** ist eine extrem günstige und zuverlässige Alternative zum teuren originalen Victron GX LTE 4G-Modem:
- **Preis:** Ca. **45 €** im Handel.
- **Plug & Play dank dieses Projekts:** Normalerweise meldet sich der Stick unter Linux/Venus OS nur als virtuelles CD-ROM-Laufwerk an und erzeugt beim Umschalten eine Fehlermeldung. Dieses Skript löst beides vollautomatisch.

## Funktionen
1. **Paketfreier USB-Modeswitch ohne Auswurf-Fehlermeldung:** Schaltet den Stick beim Einstecken und Booten per Python-`ioctl` vom CD-ROM-Laufwerk (`12d1:1f01`) in den HiLink-Netzwerkmodus (`12d1:155e`) um. Über den Kernel-Parameter `12d1:1f01:i` wird das virtuelle Laufwerk ignoriert, sodass Venus OS **keine Auswurf-Fehlermeldung** anzeigt.
2. **Live-Empfangsanzeige (`com.victronenergy.modem`):** Liest echte Signalbalken, Netztyp (LTE/3G/EDGE), Netzbetreiber und Roaming aus der Weboberfläche (`192.168.8.1`) aus und zeigt sie in **GUI v1 (Classic)**, **GUI v2** und im **VRM-Portal** an.
3. **Standortbestimmung über den Sendemast (Cell-ID GPS):** Ermittelt über `MCC`, `MNC`, `TAC/LAC` und `Cell-ID` via `api.mylnikov.org` die Koordinaten für die **VRM-Karte**.
   - **Wichtiger Hinweis:** Da der USB-Stick keinen eigenen GPS-Chip besitzt, handelt es sich hierbei um die **ungefähren GPS-Daten des aktuellen Mobilfunk-Sendemastes** (je nach Funkzellendichte ca. 200 m bis 2 km genau) – ideal zur groben Standort- und Routenverfolgung im VRM-Portal ohne Zusatzhardware.
4. **Automatische Erkennung eines echten GPS-Empfängers:** Sobald ein echtes USB-GPS angeschlossen wird, wird dieses **automatisch bevorzugt** und das integrierte Sendemast-GPS deaktiviert (`Connected = 0`). Wird das USB-GPS wieder entfernt, übernimmt das Sendemast-GPS automatisch wieder als Backup.
5. **100 % Update- & Neustart-sicher:** Alle Skripte und udev-Regeln liegen im Ordner `/data` und überleben jedes Venus OS Firmware-Update.

## Schnellinstallation (Einzeiler per SSH)

```bash
curl -sSL https://raw.githubusercontent.com/Madmax-rs/venus-os-huawei-brovi-4g-gps/main/install.sh | bash
```

## Wartung & Deinstallation

### Prüfen, ob das Modem- & GPS-Skript läuft
```bash
pgrep -af huawei_modem
```

### Alles sauber stoppen und entfernen
```bash
pkill -f huawei_modem
rm -rf /data/huawei_modem.py /data/huawei_modeswitch.py /data/udev/99-brovi-4g.rules /etc/udev/rules.d/99-brovi-4g.rules
sed -i '/huawei_modem.py/d;/huawei_modeswitch.py/d;/99-brovi-4g.rules/d;/12d1:1f01/d' /data/rc.local
```


---

# English Documentation

## Venus OS – Huawei / Brovi E3372-325 4G Stick (Auto-Modeswitch, Live Signal & Cell-ID GPS)

This project enables automatic, dependency-free operation of the **Brovi / Huawei E3372-325 LTE USB stick** (and compatible HiLink sticks like `12d1:1f01` → `12d1:155e`) on **Victron Venus OS** devices (such as Raspberry Pi or Cerbo GX) at a fraction of the cost of official Victron modems.

### Key Features
1. **Dependency-free USB Modeswitch:** Uses a native Python `ioctl` call and kernel quirks to switch the stick from CD-ROM mode to HiLink network mode automatically on boot without eject errors.
2. **Live Signal Display (`com.victronenergy.modem`):** Reads signal bars, network type, carrier, and roaming status from `192.168.8.1` for display in GUI v1, GUI v2, and the VRM Portal.
3. **Cell-Tower Positioning (Cell-ID GPS):** Derives approximate coordinates (~200m–2km accuracy based on cell density) via `api.mylnikov.org` for the VRM map when no physical GPS is present.
4. **Automatic Real GPS Fallback:** Automatically prioritizes dedicated USB GPS receivers when plugged in and falls back to Cell-ID GPS when removed.
5. **100% Update & Reboot Safe:** Persists across Venus OS firmware updates via `/data` storage.

### Quick Installation (One-Liner via SSH)
```bash
curl -sSL https://raw.githubusercontent.com/Madmax-rs/venus-os-huawei-brovi-4g-gps/main/install.sh | bash
```

### Maintenance & Uninstallation
* **Check status:** `pgrep -af huawei_modem`
* **Remove everything:** `pkill -f huawei_modem` followed by cleaning up scripts and udev rules from `/data` and `/etc/udev/rules.d/`.

### Credits
Created and tested on real Victron hardware by **Madmax-rs** with AI assistance.
