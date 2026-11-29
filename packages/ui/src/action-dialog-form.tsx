"use client";

import { useId, useState, type FormEvent } from "react";
import { toast } from "sonner";
import { Alert } from "./alert";
import { Button } from "./button";
import { Dialog } from "./dialog";
import { LookupField, type LookupKind } from "./lookup-field";

export interface Field {
  name: string;
  label: string;
  type?:
    | "text"
    | "textarea"
    | "select"
    | "number"
    | "date"
    | "datetime"
    | "file"
    | "checklist"
    | "lookup"
    | "lookups";
  /** For "lookup" (one) and "lookups" (several): what to search. */
  lookup?: LookupKind;
  options?: { value: string; label: string }[];
  optional?: boolean;
  defaultValue?: string;
  hint?: string;
}

export interface ActionConfig {
  label: string;
  title: string;
  description: string;
  /** API path below /api/v1. */
  path: string;
  method?: "POST" | "PUT";
  fields?: Field[];
  /** Values sent with the form that the user does not edit. */
  fixed?: Record<string, unknown>;
  multipart?: boolean;
  success: string;
  variant?: "primary" | "secondary" | "danger";
}

const control =
  "min-h-11 w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm";

function read(form: FormData, fields: Field[]) {
  const values: Record<string, unknown> = {};
  for (const field of fields) {
    if (field.type === "checklist" || field.type === "lookups") {
      values[field.name] = form.getAll(field.name);
      continue;
    }
    const raw = String(form.get(field.name) ?? "").trim();
    if (!raw) continue; // optional values are left out
    if (field.type === "number") values[field.name] = Number(raw);
    // The field is labelled UTC.
    else if (field.type === "datetime") values[field.name] = `${raw}:00Z`;
    else values[field.name] = raw;
  }
  return values;
}

/** A button that opens a form and sends it to the API, which does all checks. */
export function ActionDialogForm({
  config,
  onDone,
}: {
  config: ActionConfig;
  onDone: () => void;
}) {
  const [open, setOpen] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const id = useId();
  const fields = config.fields ?? [];

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPending(true);
    setError("");
    const form = new FormData(event.currentTarget);
    const unchosen = fields.find(
      (f) =>
        (f.type === "lookup" || f.type === "lookups") &&
        !f.optional &&
        !form.get(f.name),
    );
    if (unchosen) {
      setError(`Choose ${unchosen.label.toLowerCase()}.`);
      setPending(false);
      return;
    }
    let body: BodyInit | undefined;
    if (config.multipart) {
      for (const [key, value] of Object.entries(config.fixed ?? {})) {
        form.set(key, String(value));
      }
      body = form;
    } else if (fields.length || config.fixed) {
      body = JSON.stringify({ ...config.fixed, ...read(form, fields) });
    }
    try {
      const response = await fetch(`/api/v1${config.path}`, {
        method: config.method ?? "POST",
        headers:
          config.multipart || !body
            ? undefined
            : { "content-type": "application/json" },
        body,
      });
      if (!response.ok) {
        const payload = await response.json().catch(() => null);
        const details = payload?.error?.details as
          { field: string; message: string }[] | undefined;
        setError(
          details?.length
            ? details.map((d) => `${d.field}: ${d.message}`).join("; ")
            : (payload?.error?.message ?? "Something went wrong."),
        );
        return;
      }
      setOpen(false);
      toast.success(config.success);
      onDone();
    } catch {
      setError("The server could not be reached.");
    } finally {
      setPending(false);
    }
  }

  return (
    <>
      <Button
        variant={config.variant ?? "secondary"}
        onClick={() => setOpen(true)}
      >
        {config.label}
      </Button>
      <Dialog
        open={open}
        onOpenChange={setOpen}
        title={config.title}
        description={config.description}
      >
        <form onSubmit={submit} method="post" className="grid gap-3">
          {error ? <Alert>{error}</Alert> : null}
          {fields.map((field) => {
            const inputId = `${id}-${field.name}`;
            const common = {
              id: inputId,
              name: field.name,
              required: !field.optional,
              defaultValue: field.defaultValue,
              className: control,
            };
            if (field.type === "lookup" || field.type === "lookups") {
              return (
                <LookupField
                  key={field.name}
                  name={field.name}
                  label={field.label}
                  kind={field.lookup ?? "faculty"}
                  multiple={field.type === "lookups"}
                  hint={field.hint}
                />
              );
            }
            if (field.type === "checklist") {
              return (
                <fieldset
                  key={field.name}
                  className="grid max-h-48 gap-1 overflow-y-auto rounded-xl border border-border p-3"
                >
                  <legend className="text-sm font-medium">{field.label}</legend>
                  {field.options?.map((option) => (
                    <label
                      key={option.value}
                      className="flex items-center gap-2 text-sm"
                    >
                      <input
                        type="checkbox"
                        name={field.name}
                        value={option.value}
                      />
                      {option.label}
                    </label>
                  ))}
                </fieldset>
              );
            }
            return (
              <div key={field.name} className="grid gap-1">
                <label htmlFor={inputId} className="text-sm font-medium">
                  {field.label}
                  {field.optional ? (
                    <span className="text-muted"> (optional)</span>
                  ) : null}
                </label>
                {field.type === "textarea" ? (
                  <textarea {...common} rows={4} />
                ) : field.type === "select" ? (
                  <select {...common}>
                    <option value="">Choose…</option>
                    {field.options?.map((option) => (
                      <option key={option.value} value={option.value}>
                        {option.label}
                      </option>
                    ))}
                  </select>
                ) : field.type === "file" ? (
                  <input
                    id={inputId}
                    name={field.name}
                    type="file"
                    required
                    accept=".pdf,.docx,.pptx"
                    className={control}
                  />
                ) : (
                  <input
                    {...common}
                    type={
                      field.type === "datetime"
                        ? "datetime-local"
                        : (field.type ?? "text")
                    }
                  />
                )}
                {field.hint ? (
                  <p className="text-xs text-muted">{field.hint}</p>
                ) : null}
              </div>
            );
          })}
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setOpen(false)}>
              Cancel
            </Button>
            <Button
              type="submit"
              variant={config.variant === "danger" ? "danger" : "primary"}
              loading={pending}
            >
              {config.success && "Confirm"}
            </Button>
          </div>
        </form>
      </Dialog>
    </>
  );
}
