"use server";

import { headers } from "next/headers";
import { isAllowedEmail } from "@/domain/access";
import { createSupabaseServer } from "@/lib/supabase/server";

export type LoginState = { sent: boolean };

export async function requestLoginLink(_prev: LoginState, form: FormData): Promise<LoginState> {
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
