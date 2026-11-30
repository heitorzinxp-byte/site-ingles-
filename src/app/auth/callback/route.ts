import { NextResponse } from "next/server";
import { createSupabaseServer } from "@/lib/supabase/server";

/** The magic link lands here: exchange the code for a session, then go home. */
export async function GET(request: Request) {
  const url = new URL(request.url);
  const code = url.searchParams.get("code");
  if (code) {
    const supabase = await createSupabaseServer();
    const { error } = await supabase.auth.exchangeCodeForSession(code);
    if (!error) return NextResponse.redirect(new URL("/", url.origin));
  }
  // Usually the link was opened in a different browser from the one that asked for it.
  return NextResponse.redirect(new URL("/entrar?erro=link", url.origin));
}
