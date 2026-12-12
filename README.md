# GreenSwap — Sustainable Product Exchange & Food Sharing

GreenSwap is a Streamlit application for sharing surplus food and listing reusable products as donations, exchanges or sales. It uses **Supabase Auth + PostgreSQL**. It does not use MySQL.

## Features

- Email/password registration and login through Supabase Auth
- User profiles created automatically when an Auth account is registered
- Product marketplace: donation, exchange and sale listings
- Surplus food offers with an availability/expiry date
- Product and food requests, with accept/decline/complete workflows
- Database-generated notifications
- Private impact history for completed requests
- Admin user status management and listing review
- PostgreSQL Row Level Security (RLS) policies

## Requirements

- Python 3.10 or newer
- A Supabase project
- Windows 10/11, macOS or Linux

## 1. Create and configure Supabase

1. Create a project at <https://supabase.com/>.
2. Open **Project Settings → API** and copy the project URL and publishable/anon key.
3. In **SQL Editor**, open a new query, paste the complete contents of `database.sql`, and run it.
4. In **Authentication → Providers → Email**, choose whether email confirmation is required. If confirmation is enabled, users must click the confirmation link before logging in.
5. Do not put the Supabase `service_role` key in this application. Use only the publishable/anon key.

The SQL creates the profile trigger, tables, indexes, RLS policies, RPC functions and notification/impact triggers. It is designed for a new Supabase project. If you already created tables manually, back up any data before reconciling or resetting the schema.

## 2. Set up locally on Windows

Open PowerShell in the project folder:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
