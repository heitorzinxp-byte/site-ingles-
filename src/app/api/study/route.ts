import { getRepo } from "@/data/getRepo";
import { MAX_SECONDS_PER_ENTRY, parseStudyBody } from "@/data/studyBody";

export async function POST(request: Request) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return new Response("invalid json", { status: 400 });
  }
  const entries = parseStudyBody(body);
  if (!entries) return new Response("invalid entries", { status: 400 });

  const repo = await getRepo();
  if (!repo) return new Response("login required", { status: 401 });

  // Entries were merged by day; the database adds at most 300s per call, so send in chunks.
  for (const e of entries) {
    for (let left = e.seconds; left > 0; left -= MAX_SECONDS_PER_ENTRY) {
      await repo.addSeconds(e.day, Math.min(left, MAX_SECONDS_PER_ENTRY));
    }
  }
  return new Response(null, { status: 204 });
}
