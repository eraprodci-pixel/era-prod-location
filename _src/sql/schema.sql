-- ERA-PROD : base du site et de l'espace propriétaire
-- Tables de contenu (lues par tout le monde), suivi (écrit par les visiteurs, lu par le propriétaire)

create table if not exists public.cats (
  id text primary key,
  name text not null,
  univers text[] not null default '{}',
  tags text not null default '',
  sort int not null default 0
);

create table if not exists public.items (
  id text primary key,
  cat text not null references public.cats(id) on update cascade,
  name text not null,
  descr text not null default '',
  units int not null default 1 check (units >= 0),
  price int check (price is null or price >= 0),
  sale_price int check (sale_price is null or sale_price >= 0),
  img text not null default '',
  tuto text not null default '',
  visible boolean not null default true,
  dispo boolean not null default true,
  feat boolean not null default false,
  sort int not null default 0,
  updated_at timestamptz not null default now()
);

create table if not exists public.combos (
  id bigserial primary key,
  img text not null,
  name text not null default '',
  visible boolean not null default true,
  sort int not null default 0,
  created_at timestamptz not null default now()
);

create table if not exists public.news (
  id bigserial primary key,
  title text not null,
  body text not null default '',
  img text not null default '',
  published boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.settings (
  key text primary key,
  value text not null default ''
);

create table if not exists public.events (
  id bigserial primary key,
  at timestamptz not null default now(),
  type text not null check (char_length(type) <= 30),
  label text not null default '' check (char_length(label) <= 300),
  item text not null default '' check (char_length(item) <= 20),
  visitor text not null default '' check (char_length(visitor) <= 40),
  session text not null default '' check (char_length(session) <= 40),
  device text not null default '' check (char_length(device) <= 20),
  source text not null default '' check (char_length(source) <= 40),
  n int
);
create index if not exists events_at on public.events (at desc);

create table if not exists public.orders (
  id bigserial primary key,
  at timestamptz not null default now(),
  mode text not null check (mode in ('whatsapp','reservation','livraison','achat')),
  ref text not null default '' check (char_length(ref) <= 40),
  name text not null default '' check (char_length(name) <= 120),
  phone text not null default '' check (char_length(phone) <= 40),
  address text not null default '' check (char_length(address) <= 400),
  date_out date,
  date_back date,
  items jsonb not null default '[]',
  total text not null default '' check (char_length(total) <= 80),
  status text not null default 'nouvelle' check (status in ('nouvelle','confirmee','en_cours','terminee','annulee')),
  note text not null default '' check (char_length(note) <= 1000),
  visitor text not null default '' check (char_length(visitor) <= 40)
);
create index if not exists orders_at on public.orders (at desc);

create table if not exists public.admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email text not null default '',
  created_at timestamptz not null default now()
);

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as
$$ select exists (select 1 from public.admins where user_id = auth.uid()) $$;

-- Le tout premier compte créé devient le propriétaire (confirmé d'office).
create or replace function public.first_user_is_owner() returns trigger
language plpgsql security definer set search_path = public, auth as
$$
begin
  if not exists (select 1 from public.admins) then
    insert into public.admins(user_id, email) values (new.id, coalesce(new.email,''));
    update auth.users set email_confirmed_at = coalesce(email_confirmed_at, now()) where id = new.id;
  end if;
  return new;
end $$;
drop trigger if exists on_first_user on auth.users;
create trigger on_first_user after insert on auth.users
  for each row execute function public.first_user_is_owner();

create or replace function public.touch_item() returns trigger language plpgsql as
$$ begin new.updated_at = now(); return new; end $$;
drop trigger if exists items_touch on public.items;
create trigger items_touch before update on public.items for each row execute function public.touch_item();

-- Règles d'accès
alter table public.cats enable row level security;
alter table public.items enable row level security;
alter table public.combos enable row level security;
alter table public.news enable row level security;
alter table public.settings enable row level security;
alter table public.events enable row level security;
alter table public.orders enable row level security;
alter table public.admins enable row level security;

create policy "lecture cats" on public.cats for select using (true);
create policy "lecture items" on public.items for select using (visible or public.is_admin());
create policy "lecture combos" on public.combos for select using (visible or public.is_admin());
create policy "lecture news" on public.news for select using (published or public.is_admin());
create policy "lecture settings" on public.settings for select using (true);

create policy "admin cats" on public.cats for all to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "admin items" on public.items for all to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "admin combos" on public.combos for all to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "admin news" on public.news for all to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "admin settings" on public.settings for all to authenticated using (public.is_admin()) with check (public.is_admin());

create policy "visiteurs envoient events" on public.events for insert to anon, authenticated with check (true);
create policy "admin lit events" on public.events for select to authenticated using (public.is_admin());
create policy "admin efface events" on public.events for delete to authenticated using (public.is_admin());

create policy "visiteurs envoient commandes" on public.orders for insert to anon, authenticated with check (status = 'nouvelle');
create policy "admin lit commandes" on public.orders for select to authenticated using (public.is_admin());
create policy "admin modifie commandes" on public.orders for update to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "admin efface commandes" on public.orders for delete to authenticated using (public.is_admin());

create policy "admin se voit" on public.admins for select to authenticated using (user_id = auth.uid());

grant usage on sequence public.events_id_seq to anon, authenticated;
grant usage on sequence public.orders_id_seq to anon, authenticated;

-- Photos
insert into storage.buckets (id, name, public) values ('photos', 'photos', true)
  on conflict (id) do update set public = true;
create policy "admin ajoute photos" on storage.objects for insert to authenticated
  with check (bucket_id = 'photos' and public.is_admin());
create policy "admin modifie photos" on storage.objects for update to authenticated
  using (bucket_id = 'photos' and public.is_admin());
create policy "admin efface photos" on storage.objects for delete to authenticated
  using (bucket_id = 'photos' and public.is_admin());

-- Notifications en direct
alter publication supabase_realtime add table public.orders, public.events;
