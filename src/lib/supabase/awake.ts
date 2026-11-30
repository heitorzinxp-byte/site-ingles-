/** Free Supabase projects pause after a week without use; this tells whether the project answers. */
export async function isSupabaseAwake(url: string, key: string, fetchImpl: typeof fetch = fetch): Promise<boolean> {
  try {
    const res = await fetchImpl(`${url}/auth/v1/health`, { headers: { apikey: key }, signal: AbortSignal.timeout(5000) });
    return res.ok;
  } catch {
    return false;
  }
}
