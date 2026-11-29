# Research Portal

**A platform for publishing and discovering research.**

Research Portal is being built as one place where researchers can share their work and others can find and read it. It is intended for researchers, faculty members, students, reviewers and administrators.

> **Status:** Research Portal is in early development. The features described below are planned and are not available yet.

## Goals

- **Share research:** give researchers and students a place to publish their work.
- **Make research easy to find:** help readers search, discover and read research papers.
- **Support review:** organize how submitted work is evaluated.
- **Encourage collaboration:** help research teams work together on projects.

## Who It Is For

| User                  | What they will be able to do                                      |
| --------------------- | ----------------------------------------------------------------- |
| Researchers & faculty | Share research, manage projects and maintain a researcher profile |
| Students              | Find and read research, join projects and submit their own work   |
| Reviewers             | Evaluate assigned submissions and give feedback                   |
| Administrators        | Manage users, roles and content                                   |

## Planned Features

### Research Library

- Upload and organize research papers
- Search for papers
- Read published research

### Submission and Review

- Submit research work
- Assign reviewers to submissions
- Give feedback and record decisions

### Projects and Teamwork

- Create project pages
- Add project members
- Track progress
- Share project files

### Profiles and Administration

- Sign in to an account
- Maintain a researcher profile
- Manage users and their roles

## How Publishing Will Work

1. **Submit:** an author uploads their research.
2. **Assign:** one or more reviewers are assigned to the submission.
3. **Review:** reviewers evaluate the work and give feedback.
4. **Decide:** a decision on the submission is recorded.
5. **Publish:** accepted research is added to the library, where others can find and read it.

## Run Locally

You need Node.js 24 or later and pnpm.

```sh
git clone https://github.com/abdurrahmanse/research-portal.git
cd research-portal
pnpm install
pnpm dev
```

The authentication app runs at <http://localhost:3000> and the admin app at <http://localhost:3001>. Both currently show starter pages.

## Author and Contact

Created and maintained by **Abdur Rahman**.

- GitHub: [@abdurrahmanse](https://github.com/abdurrahmanse)

## License

This project is licensed under the [MIT License](LICENSE).
