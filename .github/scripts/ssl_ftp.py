"""FTPS helper for the Let's Encrypt proof file (3 Dec 2026). Never prints the password.
   put <local> <remote> | del <remote> | auth | cleanup (certbot hooks read CERTBOT_TOKEN / CERTBOT_VALIDATION)."""
import ftplib, io, os, ssl, sys

def conn():
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE  # GoDaddy FTPS cert is for the server name
    f = ftplib.FTP_TLS(context=ctx, timeout=60)
    f.connect(os.environ["FTP_SERVER"], 21); f.login(os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"]); f.prot_p()
    return f

def mkdirs(f, path):
    for part in path.split("/")[:-1]:
        if not part: continue
        try: f.mkd(part)
        except ftplib.error_perm: pass
        f.cwd(part)

def put(remote, data):
    f = conn(); mkdirs(f, remote); f.storbinary("STOR " + remote.split("/")[-1], io.BytesIO(data)); f.quit()

def delete(remote):
    f = conn()
    try: f.delete(remote)
    except ftplib.error_perm: pass
    f.quit()

cmd = sys.argv[1]
if cmd == "put": put(sys.argv[3], open(sys.argv[2], "rb").read())
elif cmd == "del": delete(sys.argv[2])
elif cmd == "auth": put(".well-known/acme-challenge/" + os.environ["CERTBOT_TOKEN"], os.environ["CERTBOT_VALIDATION"].encode())
elif cmd == "cleanup": delete(".well-known/acme-challenge/" + os.environ["CERTBOT_TOKEN"])
print("ftp", cmd, "ok")
