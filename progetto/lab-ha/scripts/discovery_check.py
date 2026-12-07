"""Scoperta dispositivi: legge da Acasystem quello che Home Assistant ha trovato in rete (avviare prima fake_devices.py)."""
import os, json, time, requests
TOK = json.load(open(os.path.join(os.path.dirname(__file__), "..", "token.json")))["access_token"]
H = {"Authorization": "Bearer " + TOK}
ACA = "http://127.0.0.1:3002/api/dispositivi"
def step(n, ok, d=""): print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
st = requests.get(ACA + "/stato", headers=H).json()
step("servizio dispositivi attivo", st["service"]["active"] and st["features"]["flows"], f"HA {st['homeAssistant']['version']} verificata={st['homeAssistant']['verified']}")
found = []
for _ in range(10):
    found = requests.get(ACA + "/scoperti", headers=H).json()["devices"]
    if found: break
    time.sleep(3)
step("dispositivo trovato in rete", bool(found), ", ".join(f"{d['name']} [{d['handler']}/{d['source']}]" for d in found))
if found:
    r = requests.post(ACA + f"/scoperti/{found[0]['flowId']}/aggiungi", headers=H, json={}).json()
    if r.get("code") == "CLIENT_REQUIRED":
        print("INFO l'account ha già un profilo nell'app: «Aggiungi» va provato dall'app (ui_check.cjs)"); raise SystemExit
    step("«Aggiungi» apre il passo di conferma", r.get("type") == "form", r.get("stepId", ""))
    r = requests.post(ACA + f"/flussi/{found[0]['flowId']}", headers=H, json={"input": {}}).json()
    errs = [e["code"] for e in r.get("errors", [])]
    print("INFO conferma su dispositivo finto:", errs or r.get("type"), "(atteso connection_error: il finto non parla il protocollo ESPHome)")
    requests.delete(ACA + f"/flussi/{found[0]['flowId']}", headers=H)
