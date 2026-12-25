# Blood Mock — the spell

**Status:** Cast

## Purpose

The spell is a deterministic HTTP test server. The spell serves canned responses from a fixture file. The same fixture file always earns the same responses. Later Communion spells test against this spell instead of against a live network. The spell is a test double. The spell is not a server to deploy.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source declares Fs (the fixture read) and Stdio through `main`'s services. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Enforced restriction:** the listener binds 127.0.0.1 only. `pkg/http`'s `listen()` binds the loopback address by construction. This spell never calls `listen_on`. The bind is a property of the code path, verified by reading the package source and by the live run's startup line.
- **Stated plainly:** the spell's own code opens no other address, reads only the fixture file named in its first argument, and writes only its startup line. Those narrower behaviors are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## What is Blood and what is not

The whole spell is Blood. The fixture parsing, the route lookup, the handler, and the socket serving are Blood code. The server machinery is the first-party `pkg/http` package: the `http.Handler` trait and `http.serve_handler`. No companion runner exists. No part of the serving path is another language.

## Protocol

Usage: `blood_mock <fixture-file> [port]`. The default port is 8797.

Startup prints one line, then the spell serves until it is killed:

```
MOCK listening on 127.0.0.1:<port> fixtures=<n>
```

A missing fixture argument prints a usage line on stderr, exit 2. An unreadable fixture file, a malformed fixture file, an invalid route, or an unusable port prints `MOCK_ERROR ...` on stderr, exit 2.

## Fixture format

The fixture file is JSON:

```json
{ "routes": [
  { "path": "/hello", "status": 200,
    "headers": [{"name": "Content-Type", "value": "text/plain"}],
    "body": "Hello from Blood Mock.\n" } ] }
```

- A route path must start with `/`. A route status must sit in 100..=599. A file that breaks these rules fails startup.
- Routes match the request path exactly. The query is not part of the match. The first matching route wins.
- Fixtures are method-agnostic in v1. Any method earns the fixture response.
- A fixture may set its own Content-Length. Otherwise the spell computes the length from the body.
- A path with no fixture earns status 404, content type `text/plain`, and the body `blood-mock: no fixture for <path>` plus a newline.

## Limits

The spell holds the fixture table in memory. The spell sets a connection cap of 64 for its listener. The spell has no shutdown command: the caller kills the process.

## Failure modes

- A malformed fixture file is a startup error, never a partial table.
- The spell serves fixtures. The spell never proxies, never fetches, and never answers from anywhere but the table.

## Communion battery

This spell speaks to COM-11 (execution evidence) as practice: its chapter carries a live run as its receipt. This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
