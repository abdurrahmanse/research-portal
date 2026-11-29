import { Action, options } from "@/modules/shared";

export function RecordResultAction({ id }: { id: string }) {
  return (
    <Action
      label="Record result"
      title="Record the result"
      description="Close this presentation."
      path={`/presentations/${id}/result`}
      success="Result recorded."
      fields={[
        {
          name: "status",
          label: "Result",
          type: "select",
          options: options(["COMPLETED", "CANCELLED"]),
        },
        { name: "remarks", label: "Remarks", type: "textarea" },
      ]}
    />
  );
}
