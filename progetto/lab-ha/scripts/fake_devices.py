"""Annuncia in mDNS dispositivi finti, come farebbero quelli veri in rete: un nodo ESPHome."""
import socket, time, sys
from zeroconf import Zeroconf, ServiceInfo
ip = socket.inet_aton(sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1")
zc = Zeroconf()
infos = [
    ServiceInfo("_esphomelib._tcp.local.", "presa-soggiorno._esphomelib._tcp.local.", addresses=[ip], port=6053,
                properties={"mac": "a4cf12ddeeff", "version": "2026.9.0", "platform": "ESP32", "friendly_name": "Presa soggiorno"},
                server="presa-soggiorno.local."),
]
for i in infos: zc.register_service(i)
print("annunciati", len(infos), flush=True)
try:
    while True: time.sleep(60)
finally:
    for i in infos: zc.unregister_service(i)
    zc.close()
