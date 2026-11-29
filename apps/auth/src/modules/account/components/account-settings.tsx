"use client";

import { ErrorState, LoadingState } from "@repo/ui/states";
import { errorMessage } from "@/lib/error-message";
import { useSignIns } from "../use-sign-ins";
import { ChangePasswordForm } from "./change-password-form";
import { ProfileForm } from "./profile-form";
import { SettingsSection } from "./settings-section";
import { SignInList } from "./sign-in-list";
import { SignOutEverywhere } from "./sign-out-everywhere";

export function AccountSettings({
  name,
  email,
}: {
  name: string;
  email: string;
}) {
  const { sessions, devices, endSession, forgetDevice, refresh } = useSignIns();
  const list = (
    query: typeof sessions,
    empty: string,
    action: string,
    remove: (id: string) => void,
  ) => {
    if (query.isPending) return <LoadingState />;
    if (query.isError) {
      return (
        <ErrorState
          message={errorMessage(query.error)}
          onRetry={() => query.refetch()}
        />
      );
    }
    return (
      <SignInList
        items={query.data}
        empty={empty}
        action={action}
        onRemove={(item) => remove(item.id)}
      />
    );
  };

  return (
    <div className="grid gap-4">
      <SettingsSection
        title="Profile"
        description="How your name appears on records you create."
      >
        <ProfileForm name={name} email={email} />
      </SettingsSection>
      <SettingsSection
        title="Password"
        description="Changing it signs out your other devices."
      >
        <ChangePasswordForm onChanged={refresh} />
      </SettingsSection>
      <SettingsSection
        title="Active sessions"
        description="Where your account is signed in now."
      >
        {list(sessions, "No active sessions", "Sign out", endSession.mutate)}
      </SettingsSection>
      <SettingsSection
        title="Trusted devices"
        description="Devices that skip the sign-in code."
      >
        {list(devices, "No trusted devices", "Forget", forgetDevice.mutate)}
      </SettingsSection>
      <SettingsSection
        title="Lost a device?"
        description="End every session at once, then change your password."
      >
        <SignOutEverywhere />
      </SettingsSection>
    </div>
  );
}
