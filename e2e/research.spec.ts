// Every workspace page must show the demo research, through the real stack.
import { expect, test, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { API_ENV } from "./env";
import { open, signIn } from "./helpers";

const PASSWORD = "Demo-e2e-password-1";
const SHOTS = process.env.SCREENSHOT_DIR;

test.describe.configure({ mode: "serial" });

let page: Page;
const failures: string[] = [];

test.beforeAll(async ({ browser }) => {
  execFileSync(
    "uv",
    ["run", "--directory", "apps/api", "python", "-m", "app.seed", "--reset"],
    {
      env: { ...process.env, ...API_ENV, DEMO_PASSWORD: PASSWORD },
      stdio: "pipe",
    },
  );
  page = await (
    await browser.newContext({ viewport: { width: 1366, height: 900 } })
  ).newPage();
  page.on("response", (response) => {
    if (response.status() >= 500)
      failures.push(`${response.status()} ${response.url()}`);
  });
});

test.afterAll(async () => {
  await page.context().close();
});

const shot = async (name: string) => {
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${name}.png` });
};

test("the dashboard shows research figures", async () => {
  await signIn(page, "research.admin@demo.example.edu", PASSWORD);
  await expect(
    page.getByText("Research projects", { exact: true }).first(),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Recent activity" }),
  ).toBeVisible();
  await expect(page.getByText("Nothing is waiting")).toHaveCount(0);
  await shot("dashboard");
});

const LISTS: [string, string][] = [
  ["/students", "students"],
  ["/projects", "projects"],
  ["/proposals", "proposals"],
  ["/reviews", "reviews"],
  ["/presentations", "presentations"],
  ["/progress", "progress"],
  ["/thesis", "thesis"],
  ["/publications", "publications"],
  ["/documents", "certificates"],
  ["/documents?tab=files", "files"],
  ["/archive", "archive"],
];

for (const [path, name] of LISTS) {
  test(`${name} lists records`, async () => {
    await open(page, path);
    await expect(page.locator("main tbody tr").first()).toBeVisible();
    if (["students", "reviews"].includes(name)) await shot(name);
  });
}

test("committees, supervision and reports have content", async () => {
  await open(page, "/committees");
  await expect(page.getByRole("heading", { name: "CSE ACPC" })).toBeVisible();
  await open(page, "/supervision");
  await expect(
    page.getByRole("heading", { name: /active\)$/ }).first(),
  ).toBeVisible();
  await open(page, "/reports");
  await expect(
    page.getByText("Computer Science and Engineering").first(),
  ).toBeVisible();
  await shot("reports");
});

test("moving between pages does not reload the application", async () => {
  await open(page, "/");
  await page.evaluate(() => Object.assign(window, { notReloaded: true }));
  const stayed = () => page.evaluate(() => "notReloaded" in window);
  const menu = page.getByRole("navigation", { name: "Main" }).first();

  for (const [link, heading] of [
    ["Students", "Students"],
    ["Research Projects", "Research projects"],
    ["Progress", "Progress"],
    ["Thesis", "Thesis"],
    ["Committees", "Committees"],
  ] as const) {
    await menu.getByRole("link", { name: link, exact: true }).click();
    await expect(
      page.getByRole("heading", { name: heading, level: 1 }),
    ).toBeVisible();
    expect(await stayed(), link).toBe(true);
  }
  await page
    .getByRole("textbox", { name: "Search by student ID, name or title" })
    .fill("study");
  await page.keyboard.press("Enter");
  await expect(
    page.getByRole("heading", { name: "Search", level: 1 }),
  ).toBeVisible();
  expect(await stayed(), "search").toBe(true);
});

test("a student ID opens the complete profile", async () => {
  await open(page, "/students");
  const studentNo = (
    await page.locator("main tbody tr td").first().innerText()
  ).trim();
  await page
    .getByRole("textbox", { name: "Search by student ID, name or title" })
    .fill(studentNo);
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/students\/[0-9a-f-]{36}$/);
  await expect(
    page.getByRole("heading", { name: "Supervision history" }),
  ).toBeVisible();
  await shot("student-profile");
  for (const tab of [
    "Timeline",
    "Committee decisions",
    "Documents",
    "Presentations",
    "Thesis",
  ]) {
    await page
      .getByRole("navigation", { name: "Sections" })
      .getByRole("link", { name: tab, exact: true })
      .click();
    await page.waitForLoadState("networkidle");
    await expect(page.getByText("This page could not be loaded")).toHaveCount(
      0,
    );
  }
});

test("a decision recorded in the browser advances the workflow", async () => {
  await open(page, "/reviews");
  const row = page.locator("main tbody tr").first();
  await row.getByRole("link").first().click();
  await expect(
    page.getByRole("button", { name: "Record decision" }),
  ).toBeVisible();
  await shot("project-workflow");
  await page.getByRole("button", { name: "Record decision" }).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByLabel("Outcome").selectOption("APPROVED");
  await dialog.getByLabel("Decided by").fill("End-to-end committee");
  await dialog
    .getByLabel("Comment")
    .fill("Approved during the end-to-end test.");
  await dialog.getByRole("button", { name: "Confirm" }).click();
  await expect(page.getByText("Decision recorded.")).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Record decision" }),
  ).toHaveCount(0);
});

test("a certificate downloads and verifies without signing in", async ({
  browser,
}) => {
  await open(page, "/documents");
  const download = page.waitForEvent("download");
  await page.getByRole("link", { name: "Download PDF" }).first().click();
  expect((await download).suggestedFilename()).toMatch(/^CERT-.*\.pdf$/);
  const url = await page
    .getByRole("link", { name: "Verification page" })
    .first()
    .getAttribute("href");
  const stranger = await (await browser.newContext()).newPage();
  await stranger.goto(url!);
  await expect(stranger.getByText("This document is valid.")).toBeVisible();
  await stranger.context().close();
});

test("administration pages show structure, faculty and the audit log", async ({
  browser,
}) => {
  // These need Super Admin, created by the authentication journeys.
  const context = await browser.newContext();
  const admin = await context.newPage();
  await signIn(admin, "admin@uni.edu", "correct-horse-42");
  for (const [path, heading] of [
    ["/admin/academic", "Academic structure"],
    ["/admin/faculty", "Faculty"],
    ["/admin/audit", "Audit log"],
  ] as const) {
    await open(admin, path);
    await expect(
      admin.getByRole("heading", { name: heading, level: 1 }),
    ).toBeVisible();
    await expect(admin.locator("main tbody tr").first()).toBeVisible();
  }
  await context.close();
});

test("research is registered by searching for people", async () => {
  await open(page, "/projects");
  await page.getByRole("button", { name: "Register research" }).click();
  const dialog = page.getByRole("dialog");
  const title = "A study registered from the browser";
  await dialog.getByLabel("Title").fill(title);
  await dialog
    .getByLabel("Program")
    .selectOption({ label: "BSc in Computer Science and Engineering" });
  const students = dialog.getByRole("group", { name: "Students" });
  await expect(students.getByRole("checkbox").first()).toBeVisible();
  await students.getByRole("checkbox").first().check();
  const supervisor = dialog.getByRole("group", { name: "Supervisor" });
  await supervisor.getByRole("searchbox").fill("Nadia");
  await supervisor.getByRole("radio", { name: /Nadia Karim/ }).check();
  await dialog.getByRole("button", { name: "Confirm" }).click();
  await expect(page.getByText("Research registered.")).toBeVisible();
  await expect(
    page.getByRole("link", { name: new RegExp(title) }),
  ).toBeVisible();
});

test("a Research Administrator can use the administration app", async () => {
  await open(page, "/");
  await page.getByRole("link", { name: "Administration" }).first().click();
  await expect(page).toHaveURL(/\/admin\/academic$/);
  await expect(
    page.getByRole("heading", { name: "Academic structure", level: 1 }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Faculty" }).first(),
  ).toBeVisible();
  await expect(page.getByRole("link", { name: "Accounts" })).toHaveCount(0);
});

test("a committee chair can record a decision in the browser", async ({
  browser,
}) => {
  const context = await browser.newContext();
  const chair = await context.newPage();
  await signIn(chair, "chair.cse@demo.example.edu", PASSWORD);
  const waiting = (await (
    await chair.request.get("/api/v1/reviews/pending")
  ).json()) as { project_id: string }[];
  let target = "";
  for (const item of waiting) {
    const detail = await (
      await chair.request.get(`/api/v1/projects/${item.project_id}`)
    ).json();
    if (detail.can_decide) {
      expect(detail.decides_for_department).toBe(false);
      target = item.project_id;
      break;
    }
  }
  expect(target, "demo data has a stage this chair can decide").not.toBe("");

  await open(chair, `/projects/${target}`);
  await chair.getByRole("button", { name: "Record decision" }).click();
  const dialog = chair.getByRole("dialog");
  await dialog.getByLabel("Outcome").selectOption("REJECTED");
  await dialog.getByLabel("Committee").selectOption({ index: 1 });
  await dialog.getByLabel("Decided by").fill("End-to-end chair");
  await dialog
    .getByLabel("Comment")
    .fill("Rejected during the end-to-end test.");
  await dialog.getByRole("button", { name: "Confirm" }).click();
  await expect(chair.getByText("Decision recorded.")).toBeVisible();
  // Reopening needs departmental authority, which a chair does not have.
  await expect(chair.getByRole("button", { name: "Reopen stage" })).toHaveCount(
    0,
  );
  await context.close();

  await open(page, `/projects/${target}`);
  await page.getByRole("button", { name: "Reopen stage" }).click();
  await page
    .getByRole("dialog")
    .getByLabel("Reason")
    .fill("Appeal accepted in the test");
  await page
    .getByRole("dialog")
    .getByRole("button", { name: "Confirm" })
    .click();
  await expect(page.getByText("Stage reopened.")).toBeVisible();
});

test("a faculty member sees only their own research", async ({ browser }) => {
  const all = await (await page.request.get("/api/v1/dashboard")).json();
  const context = await browser.newContext();
  const faculty = await context.newPage();
  await signIn(faculty, "faculty.cse@demo.example.edu", PASSWORD);
  const mine = await (await faculty.request.get("/api/v1/dashboard")).json();
  expect(mine.projects_total).toBeGreaterThan(0);
  expect(mine.projects_total).toBeLessThan(all.projects_total);
  expect((await faculty.request.get("/api/v1/audit-logs")).status()).toBe(403);
  await context.close();
  expect(failures).toEqual([]);
});
