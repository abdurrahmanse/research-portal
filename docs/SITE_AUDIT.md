# Site audit: what is missing and what a complete portal needs

Audited: branch `feature/m02-m20-research-lifecycle`, commit `7c9a876`.

> This report lists unfixed weaknesses. The repository is public, so decide
> whether to publish it before committing it.

## How it was checked

| Method                                                                                       | Used for           |
| -------------------------------------------------------------------------------------------- | ------------------ |
| Temporary API tests against local PostgreSQL and Redis (removed afterwards)                  | Defects 1 to 4     |
| Reading the code and listing API operations                                                  | The other findings |
| Screenshots from the end-to-end run (dashboard, project, student profile, students, reviews) | Interface notes    |
| Response headers from the running development servers                                        | Security headers   |

**Not checked:** an automated accessibility and mobile audit of every page was
stopped by the assistant's permission safeguard and was not retried another way.
Accessibility, small screens, performance under load and real email delivery are
therefore unverified.

## Verdict

The portal is a working **demonstration**. The data model, record-level access
and main workflow exist. It is **not ready for real university records**: there
are workflow and authorization defects, most records cannot be corrected, and
several daily tasks have no screen.

## 1. Defects to fix first

| #   | Severity | Defect                                                                                                                                                                                | Evidence                                          |
| --- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| 1   | Critical | A supervisor who is also a coordinator can approve their own student's stage. The self-approval block covers only the committee chair path, so administrators are not blocked either. | The decision request returned 201                 |
| 2   | High     | A rejected stage is a dead end. It cannot be resubmitted and the project stays Active forever.                                                                                        | Resubmission returned 409; status stayed `ACTIVE` |
| 3   | High     | Registering research at the same moment fails. Codes come from a row count. Certificate serial numbers use the same method.                                                           | 3 of 6 parallel registrations failed              |
| 4   | High     | A committee chair cannot decide in the browser. The API allows it, but the button appears only for staff who manage the department.                                                   | Code of the workflow screen                       |
| 5   | High     | A Research Administrator cannot open the admin app, although they hold structure, faculty and audit permissions. The app requires account permission, which only Super Admin has.     | Admin layout and role table                       |
| 6   | Medium   | Global search misses a student who has no research yet, although the student list shows them. An exact student ID then fails to open the profile.                                     | List found 1, search found 0                      |
| 7   | Medium   | Selection boxes load at most 100 students or teachers, and reports count at most 100 projects. With real data, people silently disappear from forms.                                  | Page queries                                      |
| 8   | Medium   | The dashboard "Students" figure counts enrollments, so a person with two degrees counts twice.                                                                                        | Dashboard query                                   |
| 9   | Medium   | Invitations are not emailed. The administrator must send the link by hand.                                                                                                            | Invitation code queues no email                   |

Earlier statements that a supervisor cannot approve their own student's work
were true only for ordinary faculty (defect 1). The existing tests did not cover
a privileged supervisor.

### Status after step 1

All nine defects are fixed on branch `fix/step-1-correctness`. Each has a
regression test in `apps/api/tests/test_step1_defects.py` that failed before the
fix; defects 4 and 5 also have browser journeys in `e2e/research.spec.ts`.
Defect 2 uses a provisional rule that the university must confirm.

## 2. Authentication

**Present:** invitation-only registration, administrator approval, emailed codes,
trusted devices, password recovery, server-side sessions, rate limits, role
permissions, audit.

| Missing for a professional system                                                         | Priority                |
| ----------------------------------------------------------------------------------------- | ----------------------- |
| Account settings: profile, change password while signed in                                | High                    |
| Active sessions and trusted devices: list, revoke, sign out everywhere                    | High                    |
| Change the roles of an active account                                                     | High                    |
| Invitation email with a single-use link                                                   | High                    |
| Live delivery through Brevo, with a delivery status view                                  | High                    |
| Email alerts for new sign-in, password change and suspension                              | High                    |
| Authenticator app (TOTP) and backup codes; sign-in now depends only on email              | Medium                  |
| Breached-password check and a strength hint                                               | Medium                  |
| Show or hide password, code entry that accepts paste and submits itself, expiry countdown | Medium                  |
| Bot protection on public forms                                                            | Medium                  |
| Per-person client addresses behind the gateway (now shared in development)                | Required for production |
| University single sign-on                                                                 | Later                   |

## 3. Security and operations

| Finding                                                                           | Action                                      |
| --------------------------------------------------------------------------------- | ------------------------------------------- |
| No `Content-Security-Policy`, `Strict-Transport-Security` or `Permissions-Policy` | Add at the gateway and in the apps          |
| The web apps send `X-Powered-By: Next.js`                                         | Turn the header off                         |
| Uploaded files are not scanned for malware                                        | Add a scanner with quarantine               |
| No backup or tested restore for the database and files                            | Required before real data                   |
| No production deployment, TLS, process supervision, monitoring or error alerts    | Required before launch                      |
| Certificates are issued by one person with one click                              | Add approval and an agreed signature policy |
| Retention and privacy rules are undefined                                         | Decide with the university                  |
| Local PostgreSQL accepts connections without a password (`trust`)                 | Require passwords on any server             |

## 4. Multiple applications

| Application                     | Today                                            |
| ------------------------------- | ------------------------------------------------ |
| `apps/api` and its email worker | All modules in one backend                       |
| `apps/auth`                     | Sign-in, registration, recovery                  |
| `apps/portal`                   | Every research screen, plus public verification  |
| `apps/admin`                    | Accounts, invitations, structure, faculty, audit |

The technical blueprint asks for `auth`, `portal` and `admin`, with an optional
`docs` app, and places faculty, supervisor and committee **workspaces inside the
portal**. The functional document names distinct faculty, committee,
administration and repository workspaces.

**Gap:** those workspaces do not really exist. Every role sees the same fourteen
menu entries; only the Administration link depends on permission. There is no
committee workspace and no separate repository workspace.

**Recommendation**

1. Build role-aware workspaces in the portal: Faculty and Supervisor, Committee,
   Research Office.
2. Add `apps/verify` for public certificate checking. It serves anonymous
   visitors and should not share an application with private records.
3. Add `apps/docs` for user guides when the screens settle.
4. Do not create one app per role: people hold several roles, and screens would
   be duplicated. If separate apps are required, a committee app is the best
   first candidate. Record that choice as a decision record.

## 5. Features by area

Every module M02 to M20 is a first version. The full list is in the
[feature plan](FEATURES.md#what-each-module-has-and-what-it-lacks).

| Area                          | Missing                                                                                                                                                                                             |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| All records                   | **Editing and correction with reasons and history.** The API has 28 read and 36 write operations, and no general update operations for students, faculty, programs, projects, committees or reports |
| Workflow                      | Template editor, waiver, withdrawal, resubmission after rejection, quorum, individual votes, conditions to be met, deadlines                                                                        |
| Committees                    | Ending membership, meetings, agenda, attendance, minutes, resolutions                                                                                                                               |
| Examination                   | Examiner assignment, external examiner access, scores, defense result, correction rounds                                                                                                            |
| Proposals and documents       | Link each decision to the exact file version; preview; retention                                                                                                                                    |
| Supervision                   | Load limits, meeting log, private notes, reassignment request and approval                                                                                                                          |
| Applications and certificates | Editable templates, request and approval flow, university letterhead and signatures                                                                                                                 |
| Past records                  | Spreadsheet import, dry run, duplicate check, second-person verification, attaching scans. This was a central requirement; today legacy records exist only as demo data                             |
| Publications                  | Ordered authors, DOI lookup, indexing details, evidence upload                                                                                                                                      |
| Notifications                 | In-app centre, email for pending reviews and upcoming defenses, preferences                                                                                                                         |
| Reports                       | Filters, date ranges, Excel and PDF export, supervisor load, time per stage, overdue research                                                                                                       |

## 6. Interface and experience

Observed in screenshots and code:

- The visual base is consistent and readable.
- No loading screens; slow pages give no feedback.
- Only the portal has a "not found" screen; errors share one general message.
- Lists cannot be sorted and have few filters (no program, session, department or
  supervisor filter on students). Rows are ordered by creation, so student IDs
  look unordered.
- Paging offers only "next" and "first", with no total.
- Dates are formatted in most places but raw in the student's supervision history.
- The student profile has ten tabs that wrap to a second line, and no summary of
  the current stage, next action or progress at the top.
- "Waiting for a decision" does not show how long each item has waited.
- To decide, a reviewer must leave the review list and open the project; the
  submitted file is not shown beside the decision.
- Reports are bar lists only.
- No breadcrumbs, user menu, help text or onboarding.
- Demo data repeats some research titles.

## 7. What makes it complete

In the order recommended. Each step ends with tests, a commit, a push and a
passing CI run.

### Step 1: Make it correct

Defects 1 to 9, each with a test that fails before the fix.

_Done when:_ nobody can decide on research they supervise; every stage state has
a way forward; parallel requests succeed; each role can do its job in the
browser; forms and totals are correct with 1,000 students.

### Step 2: Professional authentication and accounts

The high-priority items of section 2, security headers, and a live Brevo test.

### Step 3: Make records maintainable

Editing with reason and history for every record; filters, sorting, totals;
loading, empty and error states; role-aware workspaces.

### Step 4: Complete the academic process

Template editor and rules, meetings and minutes, voting, examination, exact
document version, application approval flow.

### Step 5: Bring in real history

Import with validation, duplicate checks and verification. Test with a sample of
real records, with permission to use them.

### Step 6: Communication and insight

Notifications, deadlines, reports and exports.

### Step 7: Production readiness

Accessibility and mobile audit, security review, malware scanning, backup and
restore drill, deployment, monitoring, user guide and a pilot with one
department.

## 8. Decisions needed from the university

The workflow cannot be finished on assumptions. Confirm the ACPC and RAC sequence
and authority, quorum and voting, what happens after rejection, who may issue and
sign certificates, who may see which records, the form of old records, and where
the system will be hosted. The full list is in both architecture documents.
