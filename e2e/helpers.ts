import { expect, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { API_ENV, MAIL_FILE } from "./env";

interface Mail {
  to: string;
  subject: string;
  text: string;
}

const mails = (): Mail[] =>
  existsSync(MAIL_FILE)
    ? readFileSync(MAIL_FILE, "utf8")
        .split("\n")
        .filter(Boolean)
        .map((line) => JSON.parse(line) as Mail)
    : [];

/** Waits for the worker to deliver a matching message, newest first. */
export async function mailTo(to: string, subject: string): Promise<Mail> {
  let found: Mail | undefined;
  await expect
    .poll(
      () => {
        found = mails()
          .reverse()
          .find((m) => m.to === to && m.subject.startsWith(subject));
        return Boolean(found);
      },
      { timeout: 20_000, message: `mail "${subject}" to ${to}` },
    )
    .toBe(true);
  return found!;
}

export const codeFrom = (mail: Mail) => mail.text.match(/\b\d{6}\b/)![0];

export const cli = (...args: string[]) =>
  execFileSync(
    "uv",
    ["run", "--directory", "apps/api", "research-portal", ...args],
    { env: { ...process.env, ...API_ENV }, encoding: "utf8" },
  );

/** Waits until the page is interactive before typing into it. */
export const open = (page: Page, path: string) =>
  page.goto(path, { waitUntil: "networkidle" });

export async function register(page: Page, email: string, password: string) {
  await open(page, "/auth/register");
  await page.getByLabel("University email").fill(email);
  await page.getByRole("button", { name: "Send verification code" }).click();
  await page.getByLabel("Full name").waitFor();
  const code = codeFrom(await mailTo(email, "Confirm your email"));
  await page.getByLabel("6-digit code").fill(code);
  await page.getByLabel("Full name").fill(`Name of ${email}`);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByLabel("Confirm password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByText("after an administrator approves")).toBeVisible();
}

export async function submitPassword(
  page: Page,
  email: string,
  password: string,
) {
  await open(page, "/auth/login");
  await page.getByLabel("University email").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
}

/** How many sign-in codes this address has received. */
const signInCodes = (email: string) =>
  mails().filter(
    (m) => m.to === email && m.subject.startsWith("Your sign-in code"),
  ).length;

/**
 * The suite signs in far faster than people do, from one address. Only the test
 * Redis database is cleared; the product keeps its limits, which the API tests
 * verify.
 */
const resetAddressLimits = () =>
  execFileSync(
    "uv",
    [
      "run",
      "--directory",
      "apps/api",
      "python",
      "-c",
      "import os,redis; r=redis.Redis.from_url(os.environ['REDIS_URL']); [r.delete(k) for k in r.scan_iter(os.environ['REDIS_PREFIX']+':limit:*')]",
    ],
    { env: { ...process.env, ...API_ENV } },
  );

export async function signIn(page: Page, email: string, password: string) {
  // Count this address's codes only: other mail must not look like a new one.
  resetAddressLimits();
  const before = signInCodes(email);
  await submitPassword(page, email, password);
  await page.waitForURL(/two-factor/);
  await expect
    .poll(() => signInCodes(email), { timeout: 20_000 })
    .toBeGreaterThan(before);
  const code = codeFrom(await mailTo(email, "Your sign-in code"));
  await page.getByLabel("6-digit code").fill(code);
  // The form submits itself once the sixth digit is present.
  await expect(page.getByRole("heading", { name: /^Welcome/ })).toBeVisible();
}
