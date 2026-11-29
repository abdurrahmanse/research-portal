// Carries the email between steps without putting it in the URL or server logs.
const KEY = "research-portal:pending-email";

export const rememberEmail = (email: string) =>
  sessionStorage.setItem(KEY, email);

export const readPendingEmail = () => sessionStorage.getItem(KEY) ?? "";
