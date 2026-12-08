# venus-os-huawei-brovi-4g-gps
Integrates Huawei HiLink 4G/LTE USB modems into Victron Venus OS (GUI v1 &amp; v2) with live signal bars, operator info, and Cell-ID fallback GPS for VRM Portal

# Venus OS – Huawei / Brovi 4G HiLink Stick (Auto-Modeswitch, Live-Signal & Cell-ID GPS)

Dieses Projekt macht **Huawei- und Brovi-LTE-USB-Sticks im HiLink-Modus** (insbesondere den **Brovi / Huawei E3372-325** mit ID `12d1:1f01` → `12d1:155e`) vollautomatisch und **ohne zusätzliche Pakete** unter **Victron Venus OS** (Raspberry Pi / Cerbo GX) nutzbar.

## Was dieses Projekt löst
1. **Paketfreier USB-Modeswitch ohne Auswurf-Fehlermeldung:** Schaltet den Stick beim Einstecken und Booten per Python-`ioctl` vom CD-ROM-Laufwerk (`12d1:1f01`) in den HiLink-Netzwerkmodus (`12d1:155e`) um. Über den Kernel-Parameter `12d1:1f01:i` wird das virtuelle Laufwerk ignoriert, sodass Venus OS **keine Auswurf-Fehlermeldung** anzeigt.
2. **Live-Empfangsanzeige (`com.victronenergy.modem`):** Liest Signalbalken, Netztyp (LTE/3G/EDGE), Netzbetreiber und Roaming aus der EMUI/Vue.js-Weboberfläche (`192.168.8.1`) aus und zeigt sie in **GUI v1 (Classic)**, **GUI v2** und im **VRM-Portal** an.
3. **Standortbestimmung ohne GPS-Hardware (`com.victronenergy.gps.ttyUSB98`):** Ermittelt über `MCC`, `MNC`, `TAC/LAC` und `Cell-ID` via `api.mylnikov.org` die Position des Mobilfunkmasts für die **VRM-Karte**.
4. **Automatische USB-GPS-Erkennung:** Sobald ein echtes USB-GPS eingesteckt wird, pausiert das Cell-ID-GPS automatisch (`Connected = 0`) und übergibt an das exakte GPS.
5. **100 % Update- & Neustart-sicher:** Alle Skripte und udev-Regeln liegen unter `/data` und überleben jedes Venus OS Firmware-Update.

## Schnellinstallation (Einzeiler per SSH)

```bash
curl -sSL https://githubusercontent.com | bash
```

*(Hinweis: Ersetze `DEIN-BENUTZERNAME` vor dem Ausführen mit deinem GitHub-Namen.)*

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
