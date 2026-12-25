<p align="center"><img src="assets/logo.png" alt="Blood Mock" width="280"></p>

# Blood Mock

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the fixture file and `Stdio`. The listener binds **127.0.0.1 only**.
**Writing:** Communion (first batch). Mock speaks to COM-11 (execution evidence) as practice: its receipts are a live run, not a claim. No COM gate is marked passed by this chapter; the battery stands 0/12.

A deterministic HTTP test server — the test server every later Communion spell tests against. Mock serves canned responses from a fixture file: path → status, headers, body. The same fixture file always earns the same responses, byte for byte. A path with no fixture earns a deterministic 404.

## The honest shape

The whole spell is Blood. The server is the first-party `pkg/http` package's own server side — the `http.Handler` trait and `http.serve_handler`. There is no companion runner and no shell trick. This spell supplies the fixture table and the handler; `pkg/http` supplies the wire.

Two honest qualifications, stated in the open:

- `pkg/http`'s capability ask is wide — it declares Clock, Fs, Net, Process, Random, and Scheduler for its TLS and runtime machinery. The stance line above reports that declared set as a fact. What this spell's own code does is narrower: listen on loopback, read one fixture file, print one startup line.
- The loopback bind is enforced by construction: `pkg/http`'s `listen()` binds the loopback address, and this spell never calls `listen_on` with any other address.

## Protocol

```
$ blood_mock fixtures/fixtures.json 8797
MOCK listening on 127.0.0.1:8797 fixtures=3

$ curl -i http://127.0.0.1:8797/hello
HTTP/1.1 200 OK
Content-Type: text/plain
X-Mock: blood-mock
Content-Length: 23

Hello from Blood Mock.

$ curl -i http://127.0.0.1:8797/missing
HTTP/1.1 404 Not Found
Content-Type: text/plain
Content-Length: 36

blood-mock: no fixture for /missing
```

(Date headers, added by `pkg/http`, are omitted above.) Routes match the request path exactly; the first matching route wins; fixtures are method-agnostic in v1. The fixture format and the startup errors are specified in [SPELL.md](SPELL.md).

## Caller

`mock.py` is the independent cross-check, and it is a live one: it reads the fixture file, predicts every response on its own, starts the Blood server, fetches each fixture path plus an unlisted path, and compares.

- `python3 mock.py check` — start, verify, and stop the server; every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **4/4** (fixture parsing, validation, route lookup, port parsing — the handler itself is proven by the live run below, not by unit tests)
- Binary: `blood_mock`, 685,104 bytes, native ELF
- Live run: startup line `MOCK listening on 127.0.0.1:8797 fixtures=3`; `/hello` → 200 with both fixture headers and the exact body; `/data.json` → 200 `application/json`, exact body; `/teapot` → 418, exact body; `/missing` → 404 with the deterministic body; server then killed
- Cross-check: `mock.py check` — **AGREE** on the startup line and all four responses (status, fixture headers, Content-Length, and body bytes)

## The law

Blood is early pre-alpha: no backward compatibility before 1.0, an ownership checker with known gaps, unaudited cryptography/TLS. Everything in this org is **laboratory work** — no keys, no payments, no production. Mock serves fixtures on loopback only; it is a test double, not a server to deploy. Claims are only what the receipts show.
