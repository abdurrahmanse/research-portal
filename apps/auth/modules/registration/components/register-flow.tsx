"use client";

import { useState } from "react";
import { DetailsStep } from "./details-step";
import { EmailStep } from "./email-step";

export function RegisterFlow() {
  const [email, setEmail] = useState("");

  return email ? (
    <DetailsStep email={email} onChangeEmail={() => setEmail("")} />
  ) : (
    <EmailStep onSent={setEmail} />
  );
}
