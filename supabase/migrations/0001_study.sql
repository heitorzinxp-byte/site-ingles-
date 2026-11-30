-- Tempo estudado por dia (fuso de São Paulo, calculado no app).
create table if not exists public.study_days (
  user_id uuid not null references auth.users (id) on delete cascade,
  day date not null,
  seconds integer not null default 0 check (seconds >= 0),
  updated_at timestamptz not null default now(),
  primary key (user_id, day)
);

-- Quando cada atividade foi feita (para variar as sugestões do dia).
create table if not exists public.activity_log (
  user_id uuid not null references auth.users (id) on delete cascade,
  activity_id text not null,
  day date not null,
  primary key (user_id, activity_id, day)
);

alter table public.study_days enable row level security;
alter table public.activity_log enable row level security;

drop policy if exists "own study days" on public.study_days;
create policy "own study days" on public.study_days
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

drop policy if exists "own activity log" on public.activity_log;
create policy "own activity log" on public.activity_log
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- Soma atômica: computador e tablet ao mesmo tempo nunca se sobrescrevem.
create or replace function public.add_study_seconds(p_day date, p_seconds integer)
returns void
language sql
security invoker
as $$
  insert into public.study_days (user_id, day, seconds)
  values (auth.uid(), p_day, least(greatest(p_seconds, 0), 300))
  on conflict (user_id, day)
  do update set seconds = public.study_days.seconds + least(greatest(excluded.seconds, 0), 300),
                updated_at = now();
$$;
