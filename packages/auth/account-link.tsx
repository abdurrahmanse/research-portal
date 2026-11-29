/** The signed-in user's name, linking to account settings in the auth app. */
export function AccountLink({
  name,
  detail,
}: {
  name: string;
  detail: string;
}) {
  return (
    <a
      href="/auth/account"
      title="Account settings"
      className="block rounded-lg px-2 py-1 text-right text-sm leading-tight hover:bg-background"
    >
      <span className="block font-semibold">{name}</span>
      <span className="text-muted">{detail}</span>
    </a>
  );
}
