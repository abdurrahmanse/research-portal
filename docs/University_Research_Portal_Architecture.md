# University Research Lifecycle Management System (UniResearch)

## 1. Purpose and scope

A faculty-driven university research portal for managing undergraduate and postgraduate research from enrollment through supervision, review, thesis completion, certification and publication tracking. Students are records, not authenticated users. Preserve active and historical records, including the previous 5–7 years where available. This is a functional architecture, not a database, API or coding specification.

## 2. Architecture

Use a modular monolith: one FastAPI backend in the existing `api` folder, with clearly separated business modules and a Next.js frontend. Prefer one frontend with distinct authentication, faculty, committee, administration and repository workspaces initially. Separate frontend applications only if institutional deployment or access requirements justify them. All workspaces share identity, permissions, workflow and research records. Modules communicate through explicit business operations and events; no module should bypass another module's approval rules. Brevo supplies transactional email and OTP delivery. GitHub manages incremental development.

```mermaid
flowchart TD
 A[Authentication and permissions] --> B[Faculty workspace]
 A --> C[Committee workspace]
 A --> D[Administration workspace]
 B --> E[Student research profile]
 C --> F[Workflow and decisions]
 D --> F
 E --> F
 F --> G[Documents and thesis]
 F --> H[Certification]
 G --> I[Archive and search]
 H --> I
 G --> J[Publication tracking]
 J --> I
 F --> K[Notifications and audit]
```

## 3. Roles and boundaries

Super Admin: system governance. Research Administrator: research policy and oversight. Department Coordinator: departmental records and assignments. Faculty/Supervisor/Co-Supervisor: assigned research and feedback. Committee Member: assigned reviews. Chairperson: authorized committee decisions. Research Office Staff: approved documents and certificates. Students: no account or login. A faculty member may hold several scoped roles; committee membership alone must not grant access to all research. Restrict access by department, assignment and committee mandate. Preserve historical role and committee membership at the time of each decision.

## 4. Module catalog and relationships

| ID  | Module                               | Responsibility                                                                   | Main dependencies / consumers |
| --- | ------------------------------------ | -------------------------------------------------------------------------------- | ----------------------------- |
| M01 | Authentication & Authorization       | Restricted invitation/registration, login, OTP, recovery, sessions, access       | All modules                   |
| M02 | User & Faculty Management            | Faculty identity, designation, account lifecycle                                 | M01, M03; M06, M10            |
| M03 | Academic Structure                   | Departments, programs, sessions and academic years                               | M04; M02, M05                 |
| M04 | System Administration                | Policies, settings, access governance                                            | M01; all modules              |
| M05 | Student Research Profile             | Student identity and consolidated research history                               | M03; M06, M07, M18            |
| M06 | Supervisor Management                | Assignment, workload, reassignment history                                       | M02, M05; M07, M13            |
| M07 | Research Project Management          | Research topic, team, project ownership and status                               | M05, M06; M08–M16             |
| M08 | Research Workflow Engine             | Configurable stages, prerequisites, transitions, exceptions                      | M04, M07; M09–M17             |
| M09 | Proposal Management                  | Proposal submission and revision                                                 | M07, M08, M14; M11            |
| M10 | Committee Management                 | Committee types, members, mandates, membership history                           | M02, M03; M11, M12            |
| M11 | Review & Approval                    | Reviews, feedback, decisions and authorized voting                               | M08, M09, M10; M15, M17       |
| M12 | Presentation & Defense               | Scheduling, attendance, evaluation and defense                                   | M07, M10, M11; M15            |
| M13 | Progress Monitoring                  | Milestones, progress reports and supervisor feedback                             | M06, M07, M08, M14            |
| M14 | Document Management                  | File access, versions, classification and retention                              | M01, M07; M09, M13, M15       |
| M15 | Thesis Management                    | Thesis submission, corrections, defense outcome and completion                   | M08, M11, M12, M14            |
| M16 | Publication Management               | Journal/conference, DOI, submission and acceptance tracking                      | M07, M14; M18                 |
| M17 | Application & Certificate Generator  | Approved templates, applications, letters, certificate issuance and verification | M05, M08, M11, M15            |
| M18 | Research Archive & Global Search     | Historical import, authorized search and archived records                        | M05, M07, M14–M17             |
| M19 | Dashboard, Analytics & Notifications | Role-specific tasks, statistics, email and in-app alerts                         | Workflow and other modules    |
| M20 | Audit & Activity Management          | Protected history of changes, access and decisions                               | Cross-cutting from M01 onward |

## 5. Research lifecycle

Proposed configurable stages: enrollment → supervisor assignment → proposal and presentation → committee review and approval → research and progress monitoring → thesis submission and final defense → completion and certification. Publication tracking may run in parallel or after completion according to policy. ACPC/RAC names, sequence, quorum, authority and requirements must be confirmed with the university. Support pending, in review, revision required, resubmitted, conditionally approved, approved, rejected, withdrawn and completed states where appropriate. A revision preserves the earlier submission and decision. A rejection or exception follows institutional rules, not automatic progression. Workflow templates may differ by program and cohort; changes must not silently alter historical decisions.

## 6. Unified student profile

Student ID search opens a permission-filtered profile: overview, academic details, research projects, supervisors, timeline, proposal versions, committee membership and decisions, presentations, progress reports, thesis, publications, applications and certificates. One student may have multiple research projects; a project may have multiple participants. Keep project-specific records distinct while presenting a consolidated student history. Search must respect permissions, including results and previews.

## 7. Example cross-module interaction

A supervisor creates a research project for a student, uploads a proposal through Document Management, and submits it through the Workflow Engine. Committee Management determines eligible reviewers. Review & Approval records decisions against the exact submitted version. The workflow advances only when required approvals are met. Notifications inform responsible staff; Audit records the actions. Thesis Management verifies completion requirements; Certificate Generator issues a certificate only after authorized approval. Archive & Search exposes the permitted history through the student profile.

## 8. Authentication as the first feature

Restricted invitation or verified faculty registration, university email verification, email OTP through Brevo, administrator approval where required, login, password recovery, logout, session management, account suspension and role-scoped access. No student or public self-registration. Verify institutional affiliation independently of email ownership. OTPs expire, are single-use and rate-limited; privileged roles require stronger authentication where feasible. Audit security events without recording passwords or OTPs. Acceptance: unauthorized users cannot enter; approved faculty can authenticate and recover access; role restrictions apply consistently; revoked users lose access; email failures have a safe retry path. This document specifies behavior only, not implementation.

## 9. Design system and navigation

Academic minimalism with restrained glassmorphism: translucent navigation and summary surfaces, opaque readable tables and forms, subtle borders, generous spacing and consistent icons. Suggested palette: navy #142D4E, indigo #5146A6, teal #087F82, light background #F5F7FB, dark text #17243A. Semantic colors: green approved, amber pending, red rejected, blue in review; always pair color with text or icon. Support keyboard navigation, visible focus, responsive layouts and accessible contrast. Light mode first; optional dark mode later.

Navigation: Overview; Students; Research Projects; Supervision; Proposals; Committees; Reviews; Presentations; Progress; Thesis; Publications; Documents & Certificates; Archive; Reports; Administration. Filter navigation by role. Global search, notifications and account controls remain in the top bar. Dashboard shows actionable pending tasks, deadlines, active research and recent activity. Student detail uses tabs and a chronological timeline. Committee workspace prioritizes assigned reviews, exact document version and decision history. Avoid decorative glass effects on dense data surfaces.

## 10. Historical records and governance

Import legacy records with source provenance, duplicate checking, verified student identity, missing-data indicators and authorized review before archival. Never fabricate missing approvals or dates. Mark imported records as historical; distinguish recorded event dates from import dates. Preserve original files and decision history. Define retention, access, backup, restoration, certificate revocation and correction policies with the institution. Use authorized corrections rather than silently overwriting finalized records. Protect sensitive student records and avoid sending confidential documents in email alerts.

## 11. GitHub feature roadmap

Use a single repository, feature issues, milestones, feature branches, pull requests, acceptance checks and tagged releases. Develop one primary module at a time, with cross-cutting permissions and audit foundations from the start. Suggested dependency-aware order:

- Phase 1: M01, M04 baseline, M03, M02. Authentication first; minimal audit and access governance included.
- Phase 2: M05, M06, M07, M08, M14. Establish core research records, workflow and documents.
- Phase 3: M09, M10, M11, M12. Complete review and approval flows.
- Phase 4: M13, M15, M16. Research execution, thesis and publication.
- Phase 5: M17, M18. Academic services and legacy migration.
- Phase 6: M19, M20. Full analytics, notifications and audit reporting; basic events and alerts begin earlier where needed.

Each feature issue should describe purpose, actors, permissions, workflow, dependencies, exceptions, UI screens, acceptance criteria and regression checks. Release only after integration tests and stakeholder review. Avoid microservices until actual scaling or organizational needs justify them.

## 12. Decisions requiring university confirmation

Actual ACPC/RAC approval sequence and names; degree-specific requirements; committee quorum and decision authority; faculty eligibility and account approval; publication requirements; certificate templates, signatories and verification policy; historical record quality and retention; departmental access boundaries. The architecture deliberately leaves these configurable. No code, database schema or endpoint design is included, as requested.
