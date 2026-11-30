"use client";

import { useActionState } from "react";
import { requestLoginLink, type LoginState } from "./actions";
import { CartoonButton } from "@/ui/CartoonButton";
import { CharacterArt } from "@/ui/CharacterArt";

export default function EntrarPage() {
  const [state, action, pending] = useActionState<LoginState, FormData>(requestLoginLink, { sent: false });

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
          {state.sent ? "Se esse e-mail tiver acesso, o link chega em instantes. Olha sua caixa de entrada!" : ""}
        </p>
      </form>
    </main>
  );
}
