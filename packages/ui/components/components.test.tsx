// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { AppShell } from "./app-shell";
import { Button } from "./button";
import { StatusBadge } from "./status-badge";
import { TextField } from "./text-field";

afterEach(cleanup);

describe("TextField", () => {
  it("links its label and error to the input", () => {
    render(<TextField label="Email" error="Enter an email" />);
    const input = screen.getByLabelText("Email");

    expect(input.getAttribute("aria-invalid")).toBe("true");
    const note = input.getAttribute("aria-describedby")!;
    expect(document.getElementById(note)?.textContent).toBe("Enter an email");
  });
});

describe("Button", () => {
  it("cannot be pressed while loading", () => {
    render(<Button loading>Save</Button>);
    expect(screen.getByRole<HTMLButtonElement>("button").disabled).toBe(true);
  });

  it("does not submit a form unless asked to", () => {
    render(<Button>Cancel</Button>);
    expect(screen.getByRole("button").getAttribute("type")).toBe("button");
  });
});

describe("StatusBadge", () => {
  it("states the status in text", () => {
    render(<StatusBadge tone="warning" label="Pending approval" />);
    expect(screen.getByText("Pending approval")).toBeTruthy();
  });
});

describe("AppShell", () => {
  it("does not link modules that are not built", () => {
    render(
      <AppShell
        title="Portal"
        topBar={null}
        items={[{ label: "Overview", href: "/" }, { label: "Students" }]}
      >
        content
      </AppShell>,
    );
    expect(screen.queryAllByRole("link", { name: "Students" })).toHaveLength(0);
    expect(
      screen.queryAllByRole("link", { name: "Overview" }),
    ).not.toHaveLength(0);
  });
});
