import { LoginForm } from "./LoginForm";

export default async function EntrarPage({ searchParams }: { searchParams: Promise<{ erro?: string }> }) {
  const { erro } = await searchParams;
  return <LoginForm erro={erro} />;
}
