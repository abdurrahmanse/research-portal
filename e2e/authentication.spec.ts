// M01 acceptance journeys, through the real gateway, API, worker and database.
import { expect, test, type BrowserContext, type Page } from "@playwright/test";
import {
  cli,
  codeFrom,
  mailTo,
  open,
  register,
  signIn,
  submitPassword,
} from "./helpers";

const ADMIN = "admin@uni.edu";
const TEACHER = "teacher@uni.edu";
const PASSWORD = "correct-horse-42";

test.describe.configure({ mode: "serial" });

let adminContext: BrowserContext;
let teacherContext: BrowserContext;
let admin: Page;
let teacher: Page;

test.beforeAll(async ({ browser }) => {
  adminContext = await browser.newContext();
  teacherContext = await browser.newContext();
  admin = await adminContext.newPage();
  teacher = await teacherContext.newPage();
});

test.afterAll(async () => {
  await adminContext.close();
  await teacherContext.close();
});

test("anonymous visitors are sent to sign-in from every app", async () => {
  for (const path of ["/", "/admin", "/admin/invitations"]) {
    await teacher.goto(path);
    await expect(teacher).toHaveURL(/\/auth\/login$/);
  }
});

test("misplaced addresses lead to the gateway instead of 404", async () => {
  for (const url of [
    "http://localhost:3101/auth/admin",
    "http://localhost:3100/",
    "http://localhost:3100/admin",
    "http://localhost:3102/",
  ]) {
    const response = await teacher.goto(url);
    expect(response?.status(), url).toBe(200);
    await expect(teacher).toHaveURL("http://localhost:3101/auth/login");
  }
});

test("the first Super Admin is created from the command line", async () => {
  cli("invite", ADMIN, "SUPER_ADMIN");
  await register(admin, ADMIN, PASSWORD);
  cli("approve", ADMIN);
  await signIn(admin, ADMIN, PASSWORD);
  await expect(
    admin.getByRole("link", { name: "Administration" }).first(),
  ).toBeVisible();
});

test("an invited teacher waits for approval", async () => {
  await open(admin, "/admin/invitations");
  await admin.getByLabel("Faculty or staff email").fill(TEACHER);
  await admin.getByRole("button", { name: "Invite" }).click();
  await expect(admin.getByRole("listitem", { name: TEACHER })).toContainText(
    "Open",
  );

  await register(teacher, TEACHER, PASSWORD);
  await submitPassword(teacher, TEACHER, PASSWORD);
  await expect(
    teacher.getByText("waiting for administrator approval"),
  ).toBeVisible();
});

test("approval activates the account with limited access", async () => {
  await open(admin, "/admin");
  const row = admin.getByRole("listitem", { name: TEACHER });
  await row.getByRole("button", { name: "Approve" }).click();
  await admin
    .getByRole("dialog")
    .getByRole("button", { name: "Approve" })
    .click();
  await expect(row).toBeHidden();
  await mailTo(TEACHER, "Your account is approved");

  await signIn(teacher, TEACHER, PASSWORD);
  await expect(
    teacher.getByRole("link", { name: "Administration" }),
  ).toHaveCount(0);
  await teacher.goto("/admin");
  await expect(teacher).toHaveURL(/localhost:3101\/$/);
  const response = await teacher.request.get("/api/v1/admin/accounts");
  expect(response.status()).toBe(403);
});

test("suspension ends the teacher's session in every app", async () => {
  await open(admin, "/admin");
  await admin.getByRole("button", { name: "Active", exact: true }).click();
  const row = admin.getByRole("listitem", { name: TEACHER });
  await row.getByRole("button", { name: "Suspend" }).click();
  await admin
    .getByRole("dialog")
    .getByRole("button", { name: "Suspend" })
    .click();
  await expect(row).toBeHidden();

  await teacher.goto("/");
  await expect(teacher).toHaveURL(/\/auth\/login$/);
  await submitPassword(teacher, TEACHER, PASSWORD);
  await expect(teacher.getByText("This account is suspended")).toBeVisible();

  await admin.getByRole("button", { name: "Suspended", exact: true }).click();
  await row.getByRole("button", { name: "Reactivate" }).click();
  await admin
    .getByRole("dialog")
    .getByRole("button", { name: "Reactivate" })
    .click();
  await expect(row).toBeHidden();
});

test("password recovery replaces the password", async () => {
  const next = "a-brand-new-pass-7";
  await open(teacher, "/auth/forgot-password");
  await teacher.getByLabel("University email").fill(TEACHER);
  await teacher.getByRole("button", { name: "Send code" }).click();
  await teacher.waitForURL(/reset-password/);
  const code = codeFrom(await mailTo(TEACHER, "Reset your password"));
  await teacher.getByLabel("6-digit code").fill(code);
  await teacher.getByLabel("New password", { exact: true }).fill(next);
  await teacher.getByLabel("Confirm new password").fill(next);
  await teacher.getByRole("button", { name: "Change password" }).click();
  await expect(teacher.getByText("password has been changed")).toBeVisible();

  await submitPassword(teacher, TEACHER, PASSWORD);
  await expect(
    teacher.getByText("email or password is incorrect"),
  ).toBeVisible();
});

test("account settings manage the profile, password and sessions", async ({
  browser,
}) => {
  const violations: string[] = [];
  const watch = (page: Page) =>
    page.on("console", (message) => {
      if (message.text().includes("Content Security Policy"))
        violations.push(message.text());
    });
  // A separate account, so changing its password affects no other journey.
  const owner = "settings@uni.edu";
  cli("invite", owner, "SUPER_ADMIN");
  const own = await browser.newContext();
  const mine = await own.newPage();
  await register(mine, owner, PASSWORD);
  cli("approve", owner);
  await signIn(mine, owner, PASSWORD);
  watch(mine);
  const elsewhere = await browser.newContext({
    userAgent: "Second browser for tests",
  });
  const other = await elsewhere.newPage();
  await signIn(other, owner, PASSWORD);

  await open(mine, "/");
  await mine
    .getByRole("link", { name: /Account settings|Super Admin/ })
    .first()
    .click();
  await expect(mine).toHaveURL(/\/auth\/account$/);
  // This page is a full load. Text typed before React is ready is not seen by
  // the form, so type again until the form registers the change.
  const save = mine.getByRole("button", { name: "Save profile" });
  await expect(async () => {
    await mine.getByLabel("Full name").fill("");
    await mine.getByLabel("Full name").fill("Renamed Administrator");
    await expect(save).toBeEnabled({ timeout: 1000 });
  }).toPass();
  await save.click();
  await expect(mine.getByText("Profile saved.")).toBeVisible();
  await expect(mine.getByText("Second browser for tests")).toBeVisible();

  const next = "another-good-pass-9";
  await mine.getByLabel("Current password", { exact: true }).fill(PASSWORD);
  await mine.getByLabel("New password", { exact: true }).fill(next);
  await mine.getByLabel("Confirm new password", { exact: true }).fill(next);
  await mine
    .getByRole("button", { name: "Change password", exact: true })
    .click();
  await expect(mine.getByText("Other devices were signed out")).toBeVisible();
  await expect(mine.getByText("Second browser for tests")).toBeHidden();
  await other.goto("/");
  await expect(other).toHaveURL(/\/auth\/login$/);
  await elsewhere.close();
  await own.close();
  await mailTo(owner, "Your password was changed");
  expect(violations).toEqual([]);
});

test("signing out works across apps", async () => {
  await open(admin, "/admin");
  await admin.getByRole("button", { name: "Sign out" }).click();
  await expect(admin).toHaveURL(/\/auth\/login$/);
  await admin.goto("/admin");
  await expect(admin).toHaveURL(/\/auth\/login$/);
});
