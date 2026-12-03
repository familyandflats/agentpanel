"""Installs the Let's Encrypt certificate in cPanel (UAPI SSL::install_ssl) for familyandflats.com (3 Dec 2026).
   The private key is sent only to cPanel over HTTPS and never printed."""
import json, os, sys, urllib.parse, urllib.request

d = sys.argv[1]
read = lambda n: open(os.path.join(d, n)).read()
body = urllib.parse.urlencode({"domain": os.environ["DOMAIN"], "cert": read("cert.pem"), "key": read("privkey.pem"), "cabundle": read("chain.pem")}).encode()
req = urllib.request.Request(f"https://{os.environ['CPANEL_HOST']}:2083/execute/SSL/install_ssl", data=body, method="POST",
                             headers={"Authorization": f"cpanel {os.environ['CPANEL_USER']}:{os.environ['CPANEL_TOKEN']}"})
r = json.load(urllib.request.urlopen(req, timeout=120))
if not r.get("status"):
    print("::error::cPanel refused the certificate:", "; ".join(r.get("errors") or [])); sys.exit(1)
print("Installed in cPanel:", "; ".join(r.get("messages") or ["ok"]))
