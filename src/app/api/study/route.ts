import { getRepo, ServerUnreachableError } from "@/data/getRepo";
import { parseStudyBody } from "@/data/studyBody";

export async function POST(request: Request) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return new Response("invalid json", { status: 400 });
  }
  const batches = parseStudyBody(body);
  if (!batches) return new Response("invalid batches", { status: 400 });

  try {
    const repo = await getRepo();
    if (!repo) return new Response("login required", { status: 401 });
    // Each batch is one atomic database call, and a batch seen before is ignored,
    // so the client can safely resend anything it is unsure about.
    for (const b of batches) await repo.addBatch(b.id, b.entries);
  } catch (e) {
    if (e instanceof ServerUnreachableError) return new Response("server asleep", { status: 503 });
    console.error("[api/study] não consegui salvar o tempo:", e);
    throw e;
  }
  return new Response(null, { status: 204 });
}
