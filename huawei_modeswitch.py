#!/usr/bin/env python3
import os
import glob
import fcntl
import struct
import ctypes
import subprocess

def switch_huawei():
    # 1. Virtuelles CD-ROM-Laufwerk ignorieren (verhindert Auswurf-Fehlermeldung in Venus OS)
    try:
        with open("/sys/module/usb_storage/parameters/quirks", "w") as f:
            f.write("12d1:1f01:i")
    except Exception:
        pass

    # 2. Laufenden usb-storage Treiber vom Stick trennen
    for path in glob.glob("/sys/bus/usb/drivers/usb-storage/*"):
        dev = os.path.basename(path)
        parent = dev.split(":")[0]
        vid_file = f"/sys/bus/usb/devices/{parent}/idVendor"
        pid_file = f"/sys/bus/usb/devices/{parent}/idProduct"
        if os.path.exists(vid_file) and os.path.exists(pid_file):
            try:
                vid = open(vid_file).read().strip()
                pid = open(pid_file).read().strip()
                if vid == "12d1" and pid == "1f01":
                    with open("/sys/bus/usb/drivers/usb-storage/unbind", "w") as u:
                        u.write(dev)
            except Exception:
                pass

    # 3. Umschalt-Kommando per USBDEVFS_BULK ioctl senden (ohne externes usb_modeswitch)
    for dev in glob.glob("/dev/bus/usb/*/*"):
        try:
            fd = os.open(dev, os.O_RDWR)
            if os.read(fd, 18)[8:12] == b"\xd1\x12\x01\x1f":
                fcntl.ioctl(fd, 0x8004550f, struct.pack("i", 0))
                msg = bytes.fromhex("55534243123456780000000000000011062000000100000000000000000000")
                buf = ctypes.create_string_buffer(msg)
                fcntl.ioctl(fd, 0xc0105502, struct.pack("IIIP", 0x01, len(msg), 1000, ctypes.addressof(buf)))
            os.close(fd)
        except Exception:
            pass

    # 4. Modem- & GPS-Dienst starten, falls noch nicht aktiv
    res = subprocess.run(["pgrep", "-f", "[h]uawei_modem.py"], stdout=subprocess.DEVNULL)
    if res.returncode != 0 and os.path.exists("/data/huawei_modem.py"):
        subprocess.Popen(
            ["python3", "/data/huawei_modem.py"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )

if __name__ == "__main__":
    switch_huawei()
