// @vitest-environment node
import { GET } from "./route";

it("a link without a code goes back to the login page with an explanation", async () => {
  const res = await GET(new Request("http://localhost/auth/callback"));
  expect(res.status).toBe(307);
  expect(res.headers.get("location")).toBe("http://localhost/entrar?erro=link");
});
