# Como colocar o site no ar

Tudo aqui é **grátis** e não pede cartão. São 3 contas e uns 20 minutos. Faça com calma, um passo de cada vez, e me mande no chat o que for pedido.

> Se alguma tela estiver diferente do que está escrito aqui (esses sites mudam de vez em quando), tire um print e me mande.

---

## Passo 1 — GitHub: o lugar onde o código fica guardado

1. Entre em **github.com** e crie uma conta (ou entre na sua).
2. No canto de cima à direita, clique em **+** → **New repository**.
3. Em **Repository name**, escreva `site-ingles`.
4. Marque **Private**.
5. **Não** marque nenhuma das opções de "Add README", ".gitignore" ou "license".
6. Clique em **Create repository**.

**O que você deve ver:** uma página quase vazia com instruções de "Quick setup".

**Me mande no chat:** o endereço da página (algo como `github.com/seu-usuario/site-ingles`). Eu envio o código para lá.

---

## Passo 2 — Supabase: o lugar onde fica salvo o seu progresso

1. Entre em **supabase.com** → **Start your project** e crie a conta (dá para entrar com o GitHub).
2. Clique em **New project**.
3. Preencha:
   - **Name:** `site-ingles`
   - **Database Password:** clique em **Generate a password** e guarde num lugar seguro. Você quase nunca vai precisar dela, e ela **não** precisa ser mandada para mim.
   - **Region:** **South America (São Paulo)**
4. Clique em **Create new project** e espere 1 a 2 minutos.

**O que você deve ver:** o painel do projeto, com o nome `site-ingles` no topo.

### 2a. Criar as tabelas

1. No menu da esquerda, clique em **SQL Editor**.
2. Clique em **New query**.
3. Cole **todo** o conteúdo do arquivo `supabase/migrations/0001_study.sql` (eu te mando o texto no chat).
4. Clique em **Run**.

**O que você deve ver:** a mensagem **"Success. No rows returned"**.

### 2b. Pegar o endereço e a chave pública

1. No menu da esquerda, abra **Project Settings** (a engrenagem) → **API** (em algumas versões o nome é **API Keys** ou **Data API**).
2. Copie:
   - o **Project URL** (algo como `https://abcdxyz.supabase.co`);
   - a chave **anon public** (um texto longo que começa com `eyJ...`). Também pode aparecer como **publishable key**, que começa com `sb_publishable_`.

**Me mande no chat:** o Project URL e a chave anon/publishable. A chave é pública: o site já a usa no navegador, então pode mandar sem medo. **Nunca** mande a chave chamada **service_role** ou **secret**.

---

## Passo 3 — Vercel: o lugar onde o site fica no ar

> Faça este passo **depois** que eu avisar que o código já está no GitHub.

1. Entre em **vercel.com** → **Sign Up** → **Continue with GitHub**, e escolha o plano **Hobby**.
2. Clique em **Add New…** → **Project**.
3. Na lista, ache `site-ingles` e clique em **Import**. Se ele não aparecer, clique em **Adjust GitHub App Permissions** e libere o repositório.
4. Abra **Environment Variables** e adicione as 3 variáveis, uma por vez:

   | Name | Value |
   |---|---|
   | `NEXT_PUBLIC_SUPABASE_URL` | o Project URL do passo 2b |
   | `NEXT_PUBLIC_SUPABASE_ANON_KEY` | a chave anon/publishable do passo 2b |
   | `ALLOWED_EMAIL` | o **seu** e-mail, o único que vai poder entrar |

5. Clique em **Deploy** e espere 1 a 2 minutos.

**O que você deve ver:** confetes e a mensagem **"Congratulations!"**, com uma imagem do site.

**Me mande no chat:** o endereço do site (algo como `site-ingles-xyz.vercel.app`).

---

## Passo 4 — Avisar o Supabase sobre o endereço do site

Sem isso, o link de login do e-mail não te traz de volta para o site.

1. No Supabase, no menu da esquerda: **Authentication** → **URL Configuration**.
2. Em **Site URL**, cole o endereço da Vercel com `https://` na frente (por exemplo, `https://site-ingles-xyz.vercel.app`).
3. Em **Redirect URLs**, clique em **Add URL** e cole o mesmo endereço com `/auth/callback` no fim (por exemplo, `https://site-ingles-xyz.vercel.app/auth/callback`).
4. Clique em **Save**.

---

## Passo 5 — Entrar pela primeira vez

1. Abra o endereço do site.
2. Você vai cair na tela **"Bora estudar?"**, com o Bento piscando.
3. Digite o seu e-mail (o mesmo do `ALLOWED_EMAIL`) e clique em **Me manda o link**.
4. Abra o e-mail que chegar (olhe o spam também) e clique no link.

**O que você deve ver:** a tela **Hoje**, com o Bento dizendo "Bora, bicho! Hoje é o primeiro dia."

> Abra o link do e-mail **no mesmo navegador** em que você pediu. Se abrir em outro (por exemplo, dentro do app do Gmail no tablet), o site volta para a tela de login e explica o que aconteceu. É só pedir um link novo.

### 5a. Fechar a porta para novos cadastros

Depois de entrar pela primeira vez, ninguém mais precisa criar conta:

1. No Supabase: **Authentication** → **Sign In / Providers** (em algumas versões, **Providers** ou **Settings**).
2. Desligue **Allow new users to sign up** e salve.

O site já bloqueia qualquer e-mail diferente do seu, mas assim nem a conta chega a ser criada.

### Teste final: computador e tablet juntos

1. Fique 2 minutos mexendo na tela Hoje no computador: role a página, clique em "ver todas as atividades".
2. Abra o site no tablet e entre do mesmo jeito.
3. Recarregue a página no tablet.

**O que você deve ver:** **"hoje: 2 de 60 min"** (ou perto disso) também no tablet.

---

## Bom saber

- **O Supabase grátis pausa o projeto** se o site ficar uns 7 dias sem uso. Usando quase todo dia, isso não acontece. Se acontecer, a tela de login avisa: entre em **supabase.com**, abra o projeto **site-ingles** e clique em **Restore project**. Leva alguns minutos e nada se perde.
- **O e-mail de login grátis do Supabase** manda poucos e-mails por hora. Se o link não chegar, espere alguns minutos antes de pedir de novo.
- Sempre que eu enviar uma melhoria para o GitHub, a Vercel atualiza o site sozinha.
