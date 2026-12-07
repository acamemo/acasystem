"""API WebSocket di HA attraverso il tunnel /ha/api/websocket di Acasystem (lo stesso percorso dell'app)."""
import os
import asyncio, json, collections, websockets
TOK = json.load(open(os.path.join(os.path.dirname(__file__), "..", "token.json")))["access_token"]
def step(n, ok, d=""): print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
async def main():
    async with websockets.connect("ws://127.0.0.1:3002/ha/api/websocket", origin="http://127.0.0.1:3002") as ws:
        hello = json.loads(await ws.recv()); step("tunnel WS aperto", hello["type"] == "auth_required", hello.get("ha_version"))
        await ws.send(json.dumps({"type": "auth", "access_token": TOK}))
        step("auth WS", json.loads(await ws.recv())["type"] == "auth_ok")
        n = 0; events = []
        async def call(msg):
            nonlocal n; n += 1; msg["id"] = n; await ws.send(json.dumps(msg))
            while True:
                r = json.loads(await ws.recv())
                if r.get("type") == "event": events.append(r)
                if r.get("id") == n and r["type"] == "result": return r
        cfg = await call({"type": "get_config"}); step("get_config", cfg["success"], cfg["result"]["location_name"])
        st = await call({"type": "get_states"}); states = st["result"]
        c = collections.Counter(e["entity_id"].split(".")[0] for e in states)
        step("get_states", st["success"] and len(states) > 50, f"{len(states)} entità: " + ", ".join(f"{k}={v}" for k, v in c.most_common(10)))
        await call({"type": "subscribe_events", "event_type": "state_changed"})
        light = next(e for e in states if e["entity_id"].startswith("light."))
        before = light["state"]
        r = await call({"type": "call_service", "domain": "light", "service": "toggle", "target": {"entity_id": light["entity_id"]}})
        step(f"call_service light.toggle {light['entity_id']}", r["success"])
        new = None
        for _ in range(50):
            ev = events.pop(0) if events else json.loads(await asyncio.wait_for(ws.recv(), 5))
            if ev.get("type") == "event" and ev["event"]["data"]["entity_id"] == light["entity_id"]:
                new = ev["event"]["data"]["new_state"]["state"]; break
        step("evento state_changed ricevuto", new is not None and new != before, f"{before} -> {new}")
        await call({"type": "call_service", "domain": "light", "service": "toggle", "target": {"entity_id": light["entity_id"]}})
        cover = next((e for e in states if e["entity_id"].startswith("cover.")), None)
        if cover:
            r = await call({"type": "call_service", "domain": "cover", "service": "stop_cover", "target": {"entity_id": cover["entity_id"]}})
            step(f"call_service cover.stop_cover {cover['entity_id']}", r["success"])
        clim = next((e for e in states if e["entity_id"].startswith("climate.")), None)
        if clim:
            r = await call({"type": "call_service", "domain": "climate", "service": "set_temperature", "target": {"entity_id": clim["entity_id"]}, "service_data": {"temperature": 21}})
            step(f"call_service climate.set_temperature {clim['entity_id']}", r["success"], r.get("error", {}).get("message", ""))
asyncio.run(main())
