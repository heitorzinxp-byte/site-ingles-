import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";
import { gateDecision } from "@/domain/gate";
import { getUserStatus } from "@/lib/supabase/getUserStatus";

const PUBLIC = ["/entrar", "/auth/"];

export async function middleware(request: NextRequest) {
  if (process.env.USE_FAKE_DATA === "1") return NextResponse.next();
  const path = request.nextUrl.pathname;
  if (PUBLIC.some((p) => path.startsWith(p))) return NextResponse.next();

  let response = NextResponse.next({ request });
  const supabase = createServerClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!, {
    cookies: {
      getAll: () => request.cookies.getAll(),
      setAll: (list) => {
        list.forEach(({ name, value }) => request.cookies.set(name, value));
        response = NextResponse.next({ request });
        list.forEach(({ name, value, options }) => response.cookies.set(name, value, options));
      },
    },
  });

  const status = await getUserStatus(supabase, process.env.ALLOWED_EMAIL);

  const hasAuthCookie = request.cookies.getAll().some((c) => c.name.startsWith("sb-") && c.name.includes("auth-token"));
  const decision = gateDecision(status, { api: path.startsWith("/api/"), hasAuthCookie });

  switch (decision) {
    case "pass":
      return response;
    case "unauthorized":
      return new NextResponse("login required", { status: 401 });
    case "unavailable":
      return new NextResponse("server asleep", { status: 503 });
    case "sign-out": {
      await supabase.auth.signOut().catch(() => undefined);
      const out = toLogin(request, "outro");
      request.cookies.getAll().forEach((c) => c.name.startsWith("sb-") && out.cookies.delete(c.name));
      return out;
    }
    default:
      return toLogin(request);
  }
}

function toLogin(request: NextRequest, erro?: string) {
  const url = request.nextUrl.clone();
  url.pathname = "/entrar";
  url.search = erro ? `?erro=${erro}` : "";
  return NextResponse.redirect(url);
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico|characters/|.*\\.(?:svg|png|jpg|jpeg|gif|webp)$).*)"],
};
