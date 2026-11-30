/** Only the site owner's email may log in. */
export function isAllowedEmail(email: string, allowed: string | undefined): boolean {
  const want = (allowed ?? "").trim().toLowerCase();
  return want.length > 0 && email.trim().toLowerCase() === want;
}
