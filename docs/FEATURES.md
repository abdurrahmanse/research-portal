# Feature plan

Module IDs, names and dependencies follow the
[module catalog](University_Research_Portal_Architecture.md#4-module-catalog-and-relationships).
Delivery order follows the
[technical milestones](University_Research_Technical_Architecture.md#10-module-ownership-and-delivery-order).
Develop one primary module at a time.

| Order | ID  | Module                                       | Backend folder       | Depends on                      | Milestone | Status    |
| ----- | --- | -------------------------------------------- | -------------------- | ------------------------------- | --------- | --------- |
| 1     | M01 | Authentication and Authorization             | `authentication`     | database, email, audit baseline | 1         | In review |
| 2     | M04 | System Administration (extends `apps/admin`) | `administration`     | M01                             | 2         | Partial   |
| 3     | M03 | Academic Structure                           | `academic_structure` | M04                             | 2         | Partial   |
| 4     | M02 | User and Faculty Management                  | `faculty`            | M01, M03                        | 2         | Partial   |
| 5     | M05 | Student Research Profile                     | `students`           | M03                             | 3         | Partial   |
| 6     | M06 | Supervisor Management                        | `supervisors`        | M02, M05                        | 3         | Partial   |
| 7     | M07 | Research Project Management                  | `research`           | M05, M06                        | 3         | Partial   |
| 8     | M08 | Research Workflow Engine                     | `workflow`           | M04, M07                        | 3         | Partial   |
| 9     | M14 | Document Management                          | `documents`          | M01, M07                        | 3         | Partial   |
| 10    | M09 | Proposal Management                          | `proposals`          | M07, M08, M14                   | 4         | Partial   |
| 11    | M10 | Committee Management                         | `committees`         | M02, M03                        | 4         | Partial   |
| 12    | M11 | Review and Approval                          | `reviews`            | M08, M09, M10                   | 4         | Partial   |
| 13    | M12 | Presentation and Defense                     | `presentations`      | M07, M10, M11                   | 4         | Partial   |
| 14    | M13 | Progress Monitoring                          | `progress`           | M06, M07, M08, M14              | 5         | Partial   |
| 15    | M15 | Thesis Management                            | `thesis`             | M08, M11, M12, M14              | 5         | Partial   |
| 16    | M16 | Publication Management                       | `publications`       | M07, M14                        | 5         | Partial   |
| 17    | M17 | Application and Certificate Generator        | `certificates`       | M05, M08, M11, M15              | 6         | Partial   |
| 18    | M18 | Research Archive and Global Search           | `archive`            | M05, M07, M14 to M17            | 6         | Partial   |
| 19    | M19 | Dashboard, Analytics and Notifications       | `dashboard`          | workflow and other modules      | 7         | Partial   |
| 20    | M20 | Audit and Activity Management                | `audit`              | from M01 onward                 | 7         | Partial   |

Audit capture, access control and basic notifications begin with M01. Milestone 7
adds the full dashboards and audit reporting.

The functional document groups these into six phases. Its Phase 1 covers
milestones 1 and 2; Phases 2 to 6 match milestones 3 to 7.

## What each module has, and what it lacks

"Partial" means it works with demo data but does not yet meet the blueprints.

| ID  | Working now                                                                                                   | Still missing                                                                  |
| --- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| M01 | Invitation, approval, two-step sign-in, recovery, sessions, emailed invitations                               | Live Brevo test                                                                |
| M02 | Faculty list and creation                                                                                     | Editing, profile photos, role changes for active accounts                      |
| M03 | Departments and programs                                                                                      | Editing, creating sessions in the UI                                           |
| M04 | Account approval, suspension, invitations                                                                     | Policies and settings                                                          |
| M05 | Student creation and unified profile                                                                          | Editing, a second enrollment from the UI                                       |
| M06 | Assignment, reassignment history, grouped view                                                                | Workload limits                                                                |
| M07 | Registration, teams, status, search                                                                           | Editing title and abstract                                                     |
| M08 | Versioned templates, transitions, revisions, timeline, reopening a rejected stage with authority and a reason | Template editor, waivers, quorum rules, conditional and withdrawn stage states |
| M09 | Proposal revisions and outcomes                                                                               | Link from a decision to the exact document version                             |
| M10 | Committees, members, project mandate                                                                          | Ending a membership, meetings and minutes                                      |
| M11 | Decisions with member snapshot, chair rule, no one decides on research they supervise                         | Individual reviews and voting                                                  |
| M12 | Scheduling, venue clash check, results                                                                        | Attendance and scoring                                                         |
| M13 | Progress reports                                                                                              | Milestones and overdue alerts                                                  |
| M14 | Checked, versioned, private uploads                                                                           | Malware scanning, retention, cleanup of orphaned files                         |
| M15 | Thesis status, similarity, completion                                                                         | Examiner assignment and correction rounds                                      |
| M16 | Publication records and status                                                                                | DOI lookup, ordered author records                                             |
| M17 | Letters, applications, certificates, QR verification, revocation                                              | Editable templates, signature policy, approval before issue                    |
| M18 | Permission-filtered search, archive view, legacy flags                                                        | Spreadsheet import and the verification workflow                               |
| M19 | Dashboard and reports, totals counted across all visible research                                             | Notifications, exports, report totals beyond 100 projects                      |
| M20 | Append-only audit and viewer                                                                                  | Filtering in the UI, audit reports                                             |

## Feature issue

Each module starts with an issue that describes: purpose, actors, permissions,
workflow, dependencies, exceptions, screens, acceptance criteria and regression
checks.

## Definition of done

- [ ] The API enforces role, department, assignment and committee permissions
- [ ] No endpoint bypasses the central authorization policy
- [ ] Migrations upgrade and downgrade cleanly on a disposable database
- [ ] Tests cover success, failure and permission denial
- [ ] Important actions are audited without passwords or codes
- [ ] `pnpm format:check`, `lint`, `check-types`, `test` and `build` pass
- [ ] Screens work by keyboard and on small screens, with readable contrast
- [ ] `docs/modules/<ID>-<name>.md`, this table and the
      [alignment tables](ARCHITECTURE.md#alignment-with-the-blueprints) are updated
- [ ] Stakeholders have reviewed it before release
- [ ] Code, interface text and documentation are in English
