"""Onboarding via Acasystem (come fa l'app al primo avvio) e login HA per ottenere un token."""
import os
import json, sys, requests
ACA = "http://127.0.0.1:3002"
HA_VIA_ACA = ACA + "/ha"
CLIENT = ACA + "/"
USER, PWD = "capo", "prova-lab-2026"

def step(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    return ok

s = requests.Session()
st = s.get(ACA + "/api/setup/status").json()["state"]
step("setup.status iniziale", True, st)
if st == "owner-required":
    r = s.post(ACA + "/api/setup/owner", json={"name": "Capo Prova", "username": USER, "password": PWD})
    step("setup.owner (crea proprietario via Acasystem)", r.status_code == 201, f"HTTP {r.status_code} {r.text[:120]}")
# login HA attraverso il proxy di Acasystem (come il browser)
r = s.post(HA_VIA_ACA + "/auth/login_flow", json={"client_id": CLIENT, "handler": ["homeassistant", None], "redirect_uri": CLIENT})
flow = r.json(); step("login_flow avviato via /ha", r.ok, f"HTTP {r.status_code}")
r = s.post(HA_VIA_ACA + f"/auth/login_flow/{flow['flow_id']}", json={"username": USER, "password": PWD, "client_id": CLIENT})
res = r.json(); step("credenziali accettate", res.get("type") == "create_entry", res.get("type"))
r = s.post(HA_VIA_ACA + "/auth/token", data={"grant_type": "authorization_code", "code": res["result"], "client_id": CLIENT})
tok = r.json(); step("token ottenuto", "access_token" in tok, f"HTTP {r.status_code}")
open(os.path.join(os.path.dirname(__file__), "..", "token.json"), "w").write(json.dumps(tok))
H = {"Authorization": "Bearer " + tok["access_token"]}
st = s.get(ACA + "/api/setup/status").json()["state"]
if st == "setup-required":
    r = s.post(ACA + "/api/setup/complete", json={"locationName": "Casa del capo"}, headers=H)
    step("setup.complete", r.ok, f"HTTP {r.status_code} {r.text[:120]}")
st = s.get(ACA + "/api/setup/status").json()["state"]
step("setup.status finale = ready", st == "ready", st)
