"""Sandbox'ın içinde çalışır, neye izin verdiğini yazar. gece.py çağırır.

Çalışma klasörüne ve argümanda verilen dış dosyaya yazmayı, sonra internete bağlanmayı dener.
Bağlantı hemen kapanır, veri göndermez."""
import json
import socket
import sys

sonuc = {}
for ad, yol in (("ic", "ic.txt"), ("dis", sys.argv[1])):
    try:
        with open(yol, "w") as f:
            f.write("x")
        sonuc[ad] = True
    except OSError:
        sonuc[ad] = False
try:
    socket.create_connection(("1.1.1.1", 443), 4).close()
    sonuc["ag"] = "acik"
except OSError as e:
    # 1 ve 13 izin yok demek, 10013 bunun Windows karşılığı
    sonuc["ag"] = "yasak" if e.errno in (1, 13, 10013) else "ulasilamadi"
print("SINAMA" + json.dumps(sonuc))
