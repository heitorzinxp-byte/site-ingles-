-- Tempo estudado por dia (fuso de São Paulo, calculado no app).
create table if not exists public.study_days (
  user_id uuid not null references auth.users (id) on delete cascade,
  day date not null,
  seconds integer not null default 0 check (seconds >= 0),
  updated_at timestamptz not null default now(),
  primary key (user_id, day)
);

-- Lotes de tempo já somados: um lote reenviado nunca conta duas vezes.
create table if not exists public.study_batches (
  user_id uuid not null references auth.users (id) on delete cascade,
  batch_id uuid not null,
  created_at timestamptz not null default now(),
  primary key (user_id, batch_id)
);

-- Quando cada atividade foi feita (para variar as sugestões do dia).
create table if not exists public.activity_log (
  user_id uuid not null references auth.users (id) on delete cascade,
  activity_id text not null,
  day date not null,
  primary key (user_id, activity_id, day)
);

alter table public.study_days enable row level security;
alter table public.study_batches enable row level security;
alter table public.activity_log enable row level security;

drop policy if exists "own study days" on public.study_days;
create policy "own study days" on public.study_days
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

drop policy if exists "own study batches" on public.study_batches;
create policy "own study batches" on public.study_batches
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

drop policy if exists "own activity log" on public.activity_log;
create policy "own activity log" on public.activity_log
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- Soma um lote inteiro de uma vez (tudo ou nada). Devolve false se o lote já tinha sido somado.
-- Computador e tablet ao mesmo tempo nunca se sobrescrevem: a soma é feita no banco.
create or replace function public.add_study_batch(p_batch uuid, p_entries jsonb)
returns boolean
language plpgsql
security invoker
as $$
begin
  insert into public.study_batches (user_id, batch_id) values (auth.uid(), p_batch)
  on conflict do nothing;
  if not found then
    return false;
  end if;

  insert into public.study_days (user_id, day, seconds)
  select auth.uid(), e.day, least(greatest(e.seconds, 0), 300)
  from jsonb_to_recordset(p_entries) as e(day date, seconds integer)
  on conflict (user_id, day)
  do update set seconds = public.study_days.seconds + excluded.seconds,
                updated_at = now();
  return true;
end;
$$;
