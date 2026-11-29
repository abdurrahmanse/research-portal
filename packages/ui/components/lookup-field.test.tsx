// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LookupField } from "./lookup-field";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("LookupField", () => {
  it("asks the server for matches and says when more exist", async () => {
    const fetchMock = vi.fn(async (_url: string) =>
      Response.json({
        items: [{ id: "1", name: "Dr. Test", department: "CSE" }],
        next_cursor: "more",
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    render(
      <LookupField name="supervisor_id" label="Supervisor" kind="faculty" />,
    );

    expect(await screen.findByLabelText("Dr. Test (CSE)")).toBeTruthy();
    expect(screen.getByText(/More results exist/)).toBeTruthy();
    expect(fetchMock.mock.calls[0]?.[0]).toContain("/api/v1/faculty?limit=20");
  });
});
