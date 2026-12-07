# REP-20261207-001 — Banco locale con Home Assistant vero

**Richiesta (Mattia, 2026-12-07):** ambiente locale con test per provare Acasystem e la connessione alle API di Home Assistant, prima di dare al capo una versione con installer automatico che trovi i dispositivi.

**Perimetro:** solo banco di prova (`progetto/lab-ha/`) e questo report. Nessuna modifica all'app, nessuna pubblicazione, nessun merge.

## Ambiente provato

- Home Assistant Core 2026.9.4 (Docker Hub `homeassistant/home-assistant`, stessa Core di `installation.json` della v0.9.73.24) con `demo:`, configurazione vergine.
- Acasystem dai sorgenti di `main` a `22eca26` (commit sorgente della v0.9.73.24), build `ACASYSTEM_VERSION=0.9.73.24`, Node 22.23. L'immagine ghcr non era scaricabile dal banco cloud (proxy), il sorgente è lo stesso.

## Risultati (2026-12-07)

| Controllo | Esito |
|---|---|
| `/api/setup/status` su HA vergine | `owner-required` |
| Creazione proprietario via Acasystem, login HA attraverso `/ha`, token, `/api/setup/complete` | PASS, stato `ready` |
| Servizio dispositivi dopo il setup | attivo, HA 2026.9.4 verificata, flows/power attivi |
| Tunnel WebSocket `/ha/api/websocket`: auth, `get_config`, `get_states` (122 entità) | PASS |
| `call_service` luce (con evento `state_changed` on→off), tapparella, clima | PASS |
| Scoperta: presa ESPHome finta annunciata in mDNS → `/api/dispositivi/scoperti` | PASS, `esphome/zeroconf`, aggiungibile |
| «Aggiungi» → passo `discovery_confirm`; conferma → `connection_error` in italiano | atteso con dispositivo finto |
| App nel browser: accesso, profilo, Home con meteo demo, «Trova dispositivi» con «Da collegare (1)» e «Pronti (33)» | PASS, zero errori pagina |
| Stesso flusso dall'app: tocco sulla presa → «Conferma» → messaggio di collegamento non riuscito con campi Host/Porta | PASS (atteso) |
| `npm test -w backend` | 54 file, 817/817 PASS |

## Limiti

Nessun dispositivo fisico, nessun abbinamento completo, nessuna prova dell'installer Windows, di VirtualBox, del passaggio NAT/bridge o dell'aggiornamento automatico. Il restyle della PR #1 non è incluso (non unito a `main`).

## Ripresa

Per dare la versione al capo: decidere se unire la PR #1 e pubblicare una nuova build, poi ripetere questo banco sulla build nuova e un'installazione con `ACA-System-Setup-0.2.3.exe` su un PC pulito.

## Ripetizione sulla 0.9.73.25 — 2026-12-07

Dopo il merge della PR #1 (restyle Luci, `2083927c`), la pipeline ha pubblicato la candidata banco `v0.9.73.25`; il bundle web pubblicato contiene le classi `is-cell-*` del restyle. Banco ripetuto da zero (configurazione HA azzerata) sui sorgenti `2083927c`, build `ACASYSTEM_VERSION=0.9.73.25`: setup fino a `ready`, WebSocket (120 entità), comandi luce/tapparella/clima con evento, scoperta mDNS e «Aggiungi» fino a `discovery_confirm`, `connection_error` atteso alla conferma: tutti PASS. Nell'app «Trova dispositivi» si apre con «Da collegare (1)», zero errori pagina.

Nota CI: il primo tentativo del job `windows-client` è fallito su `localAppBootstrap.test.ts` («serve soltanto i due endpoint…», 403 invece di 200), non toccato dalla PR. Riprodotto in locale sotto carico anche su `main` precedente (8 su 24 esecuzioni parallele): `/complete` arriva prima che `finish` della risposta dell'archivio imposti `archiveSent`. Un solo rilancio è passato. Una correzione che anticipa `archiveSent` apre un'altra gara (chiusura del server prima di `finish`), quindi non è stata applicata: proposta da valutare.
