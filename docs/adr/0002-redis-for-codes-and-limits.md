# ADR 0002: Redis for codes and rate limits

**Status:** Accepted

## Context

The technical blueprint says to introduce Redis only if justified. The project
owner has a local Redis server and asked for local development to use it. M01
needs short-lived data with atomic counting.

## Decision

Redis holds one-time codes, login challenges, rate-limit counters and password
failure counts. PostgreSQL stays authoritative for users, invitations, sessions,
trusted devices and audit records.

## Consequences

- Redis is required to run and test the API.
- Losing Redis data voids pending codes and resets limits, but not accounts or
  sessions.
- This record does not choose a job queue. The blueprint's starting point, a
  PostgreSQL-backed job or outbox, still applies. Using Redis for jobs would need
  a new record.
