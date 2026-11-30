"use client";

import { useActionState } from "react";
import { requestLoginLink, type LoginState } from "./actions";
import { CartoonButton } from "@/ui/CartoonButton";
import { CharacterArt } from "@/ui/CharacterArt";

const ERRORS: Record<string, string> = {
  link: "Esse link não deu certo aqui. Abre o link no mesmo navegador onde você pediu, ou pede um novo.",
  outro: "Esse e-mail não tem acesso a este site.",
};

export function LoginForm({ erro }: { erro?: string }) {
  const [state, action, pending] = useActionState<LoginState, FormData>(requestLoginLink, { sent: false });

  let status = erro && ERRORS[erro] ? ERRORS[erro] : "";
  if (state.asleep) {
    status = "O banco de dados do site está pausado. Entra no supabase.com, abre o projeto site-ingles e clica em Restore. Depois tenta de novo.";
  } else if (state.sent) {
    status = "Se esse e-mail tiver acesso, o link chega em instantes. Olha sua caixa de entrada!";
  }

  return (
    <main className="login">
      <CharacterArt id="bento" pose="wink" size={300} className="login__bento" />
      <form action={action} className="panel panel--paper login__card">
        <h1>Bora estudar?</h1>
        <label htmlFor="email">Seu e-mail</label>
        <input id="email" name="email" type="email" required autoComplete="email" placeholder="voce@exemplo.com" />
        <CartoonButton variant="primary" type="submit" disabled={pending}>
          Me manda o link
        </CartoonButton>
        <p role="status" className="login__status">
          {status}
        </p>
      </form>
    </main>
  );
}
