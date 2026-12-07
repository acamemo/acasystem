# Banco locale con Home Assistant vero

Serve a provare Acasystem contro un Home Assistant reale prima di dare una versione a qualcuno.
Home Assistant gira con l'integrazione `demo` (circa 120 entità finte: luci, tapparelle, clima, lettori...),
quindi le API sono quelle vere e i dispositivi sono simulati da HA stesso.

## Avvio (Linux, Docker)

```bash
docker compose -f progetto/lab-ha/compose.yaml up -d
python3 -m venv .venv && .venv/bin/pip install requests websockets zeroconf
.venv/bin/python progetto/lab-ha/scripts/setup_and_login.py   # primo avvio come la centrale: proprietario + login
.venv/bin/python progetto/lab-ha/scripts/ws_check.py          # WebSocket HA attraverso Acasystem, stati e comandi
.venv/bin/python progetto/lab-ha/scripts/fake_devices.py &    # annuncia in mDNS una presa ESPHome finta
.venv/bin/python progetto/lab-ha/scripts/discovery_check.py   # «Trova dispositivi»
node progetto/lab-ha/scripts/ui_check.cjs                     # browser: accesso, profilo, Trova dispositivi, Aggiungi
```

`discovery_check.py` prova «Aggiungi» via API solo finché l'account non ha creato il profilo nell'app;
dopo, Acasystem chiede che le azioni arrivino da un dispositivo collegato e la prova passa a `ui_check.cjs`
(serve Playwright con Chromium).

L'app è su http://127.0.0.1:3002 (utente `capo`, password `prova-lab-2026`, solo per il banco).

Senza accesso a ghcr.io si può avviare Acasystem dai sorgenti al posto del servizio `acasystem`:
da `progetto/acasystem`, `npm ci && npm rebuild better-sqlite3 && ACASYSTEM_VERSION=0.9.73.24 npm run build`,
poi in `backend` `node src/server.ts` con le stesse variabili d'ambiente del compose (percorsi locali per i dati).

## Limiti

- Su Windows/macOS Docker Desktop non inoltra il multicast: la scoperta mDNS va provata su Linux o sulla centrale.
- Il dispositivo finto viene trovato ma non si può collegare (non parla il protocollo ESPHome):
  l'abbinamento vero richiede un dispositivo fisico.
- Non prova l'installer Windows, VirtualBox, il passaggio NAT/bridge né l'aggiornamento automatico.
