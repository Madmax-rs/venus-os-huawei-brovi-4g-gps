#!/usr/bin/env python3
import sys
import os
import re
import time
import json
import urllib.request
import http.cookiejar
import xml.etree.ElementTree as ET
import dbus
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

DBusGMainLoop(set_as_default=True)
sys.path.insert(1, '/opt/victronenergy/dbus-systemcalc-py/ext/velib_python')
from vedbus import VeDbusService

IP = '192.168.8.1'
GPS_SERVICE = 'com.victronenergy.gps.ttyUSB98'
last_cell = None
cached_gps = (0.0, 0.0, 0)

def is_stick_present():
    if os.path.exists('/sys/class/net/usb0'):
        return True
    try:
        with open('/proc/net/route', 'r') as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 3 and parts[1] == '0008A8C0':
                    return True
    except Exception:
        pass
    return False

def has_real_gps(bus):
    try:
        for name in bus.list_names():
            if name.startswith('com.victronenergy.gps') and name != GPS_SERVICE:
                return True
    except Exception:
        pass
    return False

def get_huawei_all(real_gps_active):
    global last_cell, cached_gps
    try:
        cj = http.cookiejar.CookieJar()
        op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        op.addheaders = [('User-Agent', 'Mozilla/5.0')]
        html = op.open(f'http://{IP}/', timeout=3).read().decode('utf-8', 'ignore')
        toks = re.findall(r'csrf_token" content="([^"]+)"', html)
        t0 = toks[0] if toks else ''
        t1 = toks[1] if len(toks) > 1 else t0

        # 1. Empfangsstatus auslesen
        req = urllib.request.Request(
            f'http://{IP}/api/monitoring/status',
            headers={'__RequestVerificationToken': t0}
        )
        xml_stat = ET.fromstring(op.open(req, timeout=3).read())
        sig_icon = int(xml_stat.findtext('SignalIcon') or 0)
        net_type = xml_stat.findtext('CurrentNetworkType') or ''
        conn_status = xml_stat.findtext('ConnectionStatus') or ''
        roaming = int(xml_stat.findtext('RoamingStatus') or 0)

        # 2. Netzbetreiber auslesen
        operator = 'LTE Modem'
        try:
            req2 = urllib.request.Request(
                f'http://{IP}/api/net/current-plmn',
                headers={'__RequestVerificationToken': t1}
            )
            xml_plmn = ET.fromstring(op.open(req2, timeout=2).read())
            operator = xml_plmn.findtext('FullName') or xml_plmn.findtext('ShortName') or 'LTE Modem'
        except Exception:
            pass

        # 3. Funkzelle (Cell-ID) nur abfragen, wenn kein echtes GPS angeschlossen ist
        if not real_gps_active:
            try:
                req3 = urllib.request.Request(
                    f'http://{IP}/api/device/signal',
                    headers={'__RequestVerificationToken': t0}
                )
                xml_sig = ET.fromstring(op.open(req3, timeout=2).read())
                cell_id = xml_sig.findtext('cell_id') or ''
                lac = xml_sig.findtext('tac') or xml_sig.findtext('lac') or ''
                plmn = xml_sig.findtext('plmn') or ''
                if cell_id and lac and len(plmn) >= 5:
                    mcc = int(plmn[:3])
                    mnc = int(plmn[3:])
                    cell_key = f"{mcc}-{mnc}-{lac}-{cell_id}"
                    if cell_key != last_cell:
                        api_url = (
                            f"https://mylnikov.org"
                            f"?v=1.1&data=open&mcc={mcc}&mnc={mnc}&lac={lac}&cellid={cell_id}"
                        )
                        res = json.loads(urllib.request.urlopen(api_url, timeout=4).read().decode('utf-8'))
                        if res.get('result') == 200 and 'data' in res:
                            lat = float(res['data']['lat'])
                            lon = float(res['data']['lon'])
                            cached_gps = (lat, lon, 1)
                            last_cell = cell_key
            except Exception:
                pass

        csq = int((sig_icon / 5.0) * 31)
        net_map = {
            '19': 'LTE', '101': 'LTE', '9': 'HSPA+',
            '7': 'HSPA', '4': '3G', '3': 'EDGE', '2': 'GPRS'
        }
        ntype = net_map.get(net_type, 'LTE')
        ppp = 2 if conn_status == '901' else 0
        reg = 5 if roaming == 1 else (1 if conn_status == '901' else 0)

        return csq, operator, ntype, ppp, reg, roaming, cached_gps
    except Exception:
        return None

def main():
    sys_bus = dbus.SystemBus()
    if sys_bus.name_has_owner('com.victronenergy.modem'):
        sys.exit(0)

    # Warten bis der Stick nach dem Einstecken unter 192.168.8.1 erreichbar ist (max. 30s)
    initial_data = None
    for _ in range(15):
        initial_data = get_huawei_all(False)
        if initial_data is not None:
            break
        time.sleep(2)

    if initial_data is None:
        sys.exit(0)

    m = VeDbusService('com.victronenergy.modem', register=False)
    m.add_path('/Mgmt/ProcessName', __file__)
    m.add_path('/Mgmt/ProcessVersion', '1.5')
    m.add_path('/Mgmt/Connection', 'Huawei HiLink')
    m.add_path('/DeviceInstance', 0)
    m.add_path('/ProductId', 0xB011)
    m.add_path('/ProductName', 'GX LTE 4G-E')
    m.add_path('/Model', 'Huawei LTE')
    m.add_path('/FirmwareVersion', '1.00')
    m.add_path('/Connected', 1)
    m.add_path('/SimStatus', 1000)
    m.add_path('/RegStatus', 1)
    m.add_path('/PPPStatus', 2)
    m.add_path('/SignalStrength', 0)
    m.add_path('/NetworkName', 'Suche Netz...')
    m.add_path('/NetworkType', 'LTE')
    m.add_path('/Roaming', 0)
    m.add_path('/IP', IP)
    m.add_path('/State', 3)
    m.add_path('/IMEI', '123456789012345')
    m.register()

    gps_bus = dbus.bus.BusConnection(dbus.bus.BusConnection.TYPE_SYSTEM)
    g = VeDbusService(GPS_SERVICE, bus=gps_bus, register=False)
    g.add_path('/Mgmt/ProcessName', __file__)
    g.add_path('/Mgmt/ProcessVersion', '1.5')
    g.add_path('/Mgmt/Connection', 'Huawei Cell-ID')
    g.add_path('/DeviceInstance', 288)
    g.add_path('/ProductId', 0xB000)
    g.add_path('/ProductName', 'Huawei Cell-ID GPS')
    g.add_path('/FirmwareVersion', '1.00')
    g.add_path('/Connected', 1)
    g.add_path('/Fix', 0)
    g.add_path('/NrOfSatellites', 0)
    g.add_path('/Position/Latitude', 0.0)
    g.add_path('/Position/Longitude', 0.0)
    g.add_path('/Altitude', 0.0)
    g.add_path('/Speed', 0.0)
    g.add_path('/Course', 0.0)
    g.register()

    loop = GLib.MainLoop()
    state = {'fails': 0}

    def apply_data(data):
        real_gps = has_real_gps(gps_bus)
        csq, op, ntype, ppp, reg, roam, (lat, lon, fix) = data
        m['/SignalStrength'] = csq
        m['/NetworkName'] = op
        m['/NetworkType'] = ntype
        m['/PPPStatus'] = ppp
        m['/RegStatus'] = reg
        m['/Roaming'] = roam

        if real_gps:
            g['/Connected'] = 0
            g['/Fix'] = 0
            g['/NrOfSatellites'] = 0
        else:
            g['/Connected'] = 1
            g['/Fix'] = fix
            g['/NrOfSatellites'] = 6 if fix else 0
            g['/Position/Latitude'] = lat
            g['/Position/Longitude'] = lon

    def update():
        if not is_stick_present():
            loop.quit()
            return False

        real_gps = has_real_gps(gps_bus)
        data = get_huawei_all(real_gps)
        if data is None:
            state['fails'] += 1
            if state['fails'] >= 2:
                loop.quit()
                return False
            return True

        state['fails'] = 0
        apply_data(data)
        return True

    apply_data(initial_data)
    GLib.timeout_add(3000, update)
    loop.run()
    sys.exit(0)

if __name__ == '__main__':
    main()
