// Instant form feedback only. The API enforces the real rules.
import { z } from "zod";

export const PASSWORD_MIN_LENGTH = 10;
export const CODE_LENGTH = 6;

export const emailSchema = z
  .string()
  .trim()
  .toLowerCase()
  .pipe(z.email("Enter a valid email address"));

export const newPasswordSchema = z
  .string()
  .min(PASSWORD_MIN_LENGTH, `Use at least ${PASSWORD_MIN_LENGTH} characters`)
  .max(128, "Use at most 128 characters")
  .regex(/\p{L}/u, "Include at least one letter")
  .regex(/\d/, "Include at least one number");

export const codeSchema = z
  .string()
  .trim()
  .regex(
    new RegExp(`^[0-9]{${CODE_LENGTH}}$`),
    `Enter the ${CODE_LENGTH}-digit code`,
  );

const passwordsMatch = (value: { password: string; confirmPassword: string }) =>
  value.password === value.confirmPassword;

const mismatch = {
  path: ["confirmPassword"],
  message: "Passwords do not match",
};

export const emailStepSchema = z.object({ email: emailSchema });

export const loginSchema = z.object({
  email: emailSchema,
  password: z.string().min(1, "Enter your password"),
});

export const twoFactorSchema = z.object({
  code: codeSchema,
  trust_device: z.boolean(),
});

export const registerSchema = z
  .object({
    code: codeSchema,
    name: z.string().trim().min(2, "Enter your full name").max(120),
    password: newPasswordSchema,
    confirmPassword: z.string(),
  })
  .refine(passwordsMatch, mismatch);

export const resetPasswordSchema = z
  .object({
    email: emailSchema,
    code: codeSchema,
    password: newPasswordSchema,
    confirmPassword: z.string(),
  })
  .refine(passwordsMatch, mismatch);

export const CODE_TTL_SECONDS = 5 * 60;

/** For the live checklist. The same rules as `newPasswordSchema`. */
export const passwordRules = (password: string) => [
  {
    label: `At least ${PASSWORD_MIN_LENGTH} characters`,
    met: password.length >= PASSWORD_MIN_LENGTH,
  },
  { label: "A letter", met: /\p{L}/u.test(password) },
  { label: "A number", met: /\d/.test(password) },
];

export const profileSchema = z.object({
  name: z.string().trim().min(2, "Enter your full name").max(120),
});

export const changePasswordSchema = z
  .object({
    current_password: z.string().min(1, "Enter your current password"),
    password: newPasswordSchema,
    confirmPassword: z.string(),
  })
  .refine(passwordsMatch, mismatch);

/** Pasted codes often carry spaces or hyphens. */
export const digitsOnly = (value: string) =>
  value.replace(/\D/g, "").slice(0, CODE_LENGTH);
