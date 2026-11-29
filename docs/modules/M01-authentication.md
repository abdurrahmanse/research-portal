# M01 Authentication and Authorization

**Status: in review.** The acceptance journeys pass locally. Delivery through a
real Brevo account has not been tested.

Follows
[functional section 8](../University_Research_Portal_Architecture.md#8-authentication-as-the-first-feature),
[technical section 7](../University_Research_Technical_Architecture.md#7-authentication-across-apps-m01)
and the
[acceptance criteria](../University_Research_Technical_Architecture.md#12-first-implementation-acceptance-criteria).

## Acceptance status

| Requirement                                                  | Behaviour                                                                            | Status        |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------------ | ------------- |
| No student or public registration                            | Exact-email invitation                                                               | Done          |
| Institutional affiliation checked apart from email ownership | An administrator invites and then approves; there is no automated eligibility source | Done, manual  |
| Registration with an emailed, expiring code                  | Done                                                                                 | Done          |
| Administrator approval, role assignment, activation          | Approve or reject in `apps/admin` or the command line; roles are granted at approval | Done          |
| Login, logout, recovery                                      | Done                                                                                 | Done          |
| Suspension and revocation                                    | Sessions and trusted devices end at once                                             | Done          |
| Opaque sessions, secure cookies, CSRF, rotation              | A new sign-in replaces the browser's old session; `Secure` cookies in production     | Done          |
| Cross-app session behaviour                                  | One origin for `auth`, `portal` and `admin`                                          | Done          |
| Codes: short-lived, single-use, keyed digest, attempt limit  | Done                                                                                 | Done          |
| Rate limits by account and address, resend cooldown          | Enforced by the server                                                               | Done          |
| Safe retry for email                                         | Encrypted outbox, up to 5 attempts with backoff                                      | Done          |
| No account enumeration                                       | Same answers for code requests and sign-in failures                                  | Done          |
| Audit without passwords or codes                             | Append-only, in the same transaction                                                 | Done          |
| Role enforcement by the API                                  | Central permission policy with denial tests                                          | Done          |
| Stronger authentication for privileged roles                 | A code at every sign-in, no trusted devices, 8-hour sessions                         | Done          |
| Department, assignment and committee scopes                  | Need M03, M06 and M10                                                                | Later         |
| Real email delivery                                          | Needs a Brevo account                                                                | **To verify** |

## Roles

Account roles from
[functional section 3](../University_Research_Portal_Architecture.md#3-roles-and-boundaries):
Super Admin, Research Administrator, Department Coordinator, Faculty and
Research Office Staff. One account may hold several, and ended assignments are
kept. Supervisor, Co-supervisor, Committee Member and Chairperson belong to a
project or committee and arrive with M06 and M10.

Today only Super Admin has account-administration permissions. Each later module
adds its permissions to the same policy.

The migration turned the earlier `TEACHER` role into Faculty, and `COORDINATOR`
and `DEPARTMENT_HEAD` into Department Coordinator.

## Who can register

Only a person whose exact email address has an open invitation. A university
email domain is not enough, because students may share it. Invitations last 30
days and work once. Each invitation is emailed with the registration address. The link
carries no secret: only the invited mailbox can finish registration.

A Super Admin manages invitations and accounts at `/admin`. The command line
does the same and creates the first Super Admin:

```sh
pnpm teacher invite name@university.edu                # proposed role: FACULTY
pnpm teacher invite head@university.edu SUPER_ADMIN
pnpm teacher approve name@university.edu [ROLE ...]    # defaults to the proposed role
pnpm teacher reject name@university.edu
pnpm teacher suspend name@university.edu               # ends all sessions
pnpm teacher reactivate name@university.edu
pnpm teacher revoke name@university.edu                # unused invitation
pnpm teacher list
```

## Flows

**Registration:** enter email, receive a code, then enter the code, name and
password. No account exists until the code is verified, so nobody can reserve
another person's address with their own password. The account then waits for
approval.

**Sign-in:** email and password, then an emailed code. "Trust this device" skips
the code on that browser for 30 days. The password is still required.

**Password reset:** enter email, receive a code, set a new password. This ends all
sessions, trusted devices and half-finished sign-ins.

## Endpoints (`/api/v1/auth`)

| Method and path        | Purpose                            |
| ---------------------- | ---------------------------------- |
| `POST /register/code`  | Send a registration code           |
| `POST /register`       | Create the account                 |
| `POST /login`          | Check the password                 |
| `POST /login/code`     | Resend the sign-in code            |
| `POST /login/verify`   | Check the code and start a session |
| `GET /me`              | Current user                       |
| `POST /logout`         | End the session                    |
| `POST /password/code`  | Send a reset code                  |
| `POST /password/reset` | Set a new password                 |

Administration (`/api/v1/admin`, permission required):

| Method and path                              | Purpose                                         |
| -------------------------------------------- | ----------------------------------------------- |
| `GET /accounts`                              | List accounts by status, with cursor pagination |
| `POST /accounts/{id}/approval`               | Approve with roles                              |
| `POST /accounts/{id}/rejection`              | Reject                                          |
| `POST` or `DELETE /accounts/{id}/suspension` | Suspend or reactivate                           |
| `GET` or `POST /invitations`                 | List or create invitations                      |
| `DELETE /invitations/{id}`                   | Revoke an unused invitation                     |

## Security rules

| Rule                        | Detail                                                                              |
| --------------------------- | ----------------------------------------------------------------------------------- |
| Passwords                   | 10 to 128 characters with a letter and a number; Argon2id                           |
| Codes                       | 6 digits, 5 minutes, single use, 5 wrong guesses, stored as keyed hashes            |
| Code emails                 | 60 seconds between resends; at most 5 per address per 15 minutes                    |
| Queued email                | Encrypted at rest, erased after sending, failure or expiry                          |
| Safeguards                  | Nobody changes their own account; the last Super Admin cannot be suspended          |
| Wrong passwords             | 10 per account per 15 minutes                                                       |
| Requests per client address | 5 per minute to send codes; 10 per minute to sign in or check codes                 |
| Sessions                    | 7 days; 8 hours for privileged roles. Server-side; only token hashes are kept       |
| Cookies                     | HttpOnly, SameSite=Lax, Secure in production                                        |
| CSRF                        | State-changing requests need the portal's `Origin`                                  |
| Privacy                     | Code requests answer the same for every email; messages are sent after the response |
| Audit                       | Invitations, registration, sign-in success and failure, sign-out, reset, disable    |

## Account settings and security

At `/auth/account` a signed-in user can change their name and password (the
current password is required; other devices are signed out), see and end their
sessions, forget trusted devices and sign out everywhere. A Super Admin can
change the roles of an active account; ended roles stay in the history. Email
alerts follow a sign-in from a new browser, a password change, suspension,
reactivation and a role change. `/admin/email` shows delivery status without
message contents.

Every app sends a content security policy and related headers. The web policy
still allows inline scripts, which a per-request nonce would remove.

To test real email after the Brevo setup:

```sh
pnpm teacher test-email you@university.edu
```

## Backend use by later modules

```python
from app.modules.authentication.dependencies import CurrentUser, require_permission
from app.modules.authentication.public import Permission

@router.get("/students")
async def list_students(user: CurrentUser): ...

Viewer = Annotated[Principal, Depends(require_permission(Permission.ACCOUNTS_VIEW))]
```

Add new permissions to `Permission` and the role table in
`authentication/policies.py`. In a web app, call `requireUser()` or
`requirePermission()` from `@repo/auth/server` in every protected page.

## Brevo setup

1. Create a Brevo account and verify a sender address. Authenticate your domain
   for reliable delivery.
2. Create an API key (SMTP & API, then API Keys).
3. In the root `.env` set:

   ```env
   EMAIL_DRIVER=brevo
   BREVO_API_KEY=your-key
   EMAIL_FROM_ADDRESS=your-verified-sender@university.edu
   ```

4. Restart `pnpm dev` and request a code for an invited address.

With `EMAIL_DRIVER=console`, codes print in the worker output. Production
accepts only `brevo`. Check your Brevo plan's sending limit before a real rollout.

## Known limitations

- Delivery through a real Brevo account has not been tested. The request format is
  covered by a test with a simulated server.
- Email delivery is at least once: a worker crash can repeat a message.
- Someone who knows an email can lock its password sign-in for up to 15 minutes
  by guessing wrong repeatedly. Password reset clears the lock.
- Queuing a code does slightly more work than ignoring an unknown email, so
  response timing is not perfectly equal.
- There are no backup codes: sign-in depends on access to the mailbox.
- Behind the Next.js proxy all clients share one address for per-address limits.
  See the [production gateway](../ARCHITECTURE.md#production-gateway).
