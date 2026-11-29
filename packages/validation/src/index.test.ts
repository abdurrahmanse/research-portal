import { describe, expect, it } from "vitest";
import {
  codeSchema,
  digitsOnly,
  passwordRules,
  emailSchema,
  newPasswordSchema,
  registerSchema,
} from "./index";

describe("form schemas", () => {
  it("normalizes email addresses", () => {
    expect(emailSchema.parse("  Teacher@Uni.EDU ")).toBe("teacher@uni.edu");
  });

  it.each(["short1a", "onlyletterslong", "1234567890123"])(
    "rejects the weak password %s",
    (password) => {
      expect(newPasswordSchema.safeParse(password).success).toBe(false);
    },
  );

  it("accepts exactly six digits as a code", () => {
    expect(codeSchema.safeParse("012345").success).toBe(true);
    expect(codeSchema.safeParse("12345").success).toBe(false);
    expect(codeSchema.safeParse("12345a").success).toBe(false);
  });

  it("reports mismatched passwords on the confirmation field", () => {
    const result = registerSchema.safeParse({
      code: "123456",
      name: "Dr. Test",
      password: "correct-horse-1",
      confirmPassword: "correct-horse-2",
    });
    expect(result.error?.issues[0]?.path).toEqual(["confirmPassword"]);
  });
});

describe("sign-in helpers", () => {
  it("cleans a pasted code", () => {
    expect(digitsOnly(" 123-456 ")).toBe("123456");
    expect(digitsOnly("1234567")).toBe("123456");
  });

  it("reports each password rule", () => {
    expect(passwordRules("abc").map((r) => r.met)).toEqual([
      false,
      true,
      false,
    ]);
    expect(passwordRules("abcdefgh12").every((r) => r.met)).toBe(true);
  });
});
