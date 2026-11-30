"use server";

import { headers } from "next/headers";
import { isAllowedEmail } from "@/domain/access";
import { createSupabaseServer } from "@/lib/supabase/server";
import { isSupabaseAwake } from "@/lib/supabase/awake";

export type LoginState = { sent: boolean; asleep?: boolean };

export async function requestLoginLink(_prev: LoginState, form: FormData): Promise<LoginState> {
  // Checked for every email, so the answer never reveals which email has access.
  if (!(await isSupabaseAwake(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!))) {
    return { sent: false, asleep: true };
  }
  const email = String(form.get("email") ?? "");
  if (isAllowedEmail(email, process.env.ALLOWED_EMAIL)) {
    try {
      const h = await headers();
      const origin = h.get("origin") ?? `https://${h.get("host")}`;
      const supabase = await createSupabaseServer();
      await supabase.auth.signInWithOtp({
        email: email.trim().toLowerCase(),
        options: { emailRedirectTo: `${origin}/auth/callback`, shouldCreateUser: true },
      });
    } catch {
      /* never reveal whether the email is the right one */
    }
  }
  return { sent: true };
}
