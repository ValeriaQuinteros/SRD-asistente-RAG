import { createClient } from '@supabase/supabase-js';

const demoMode =
  import.meta.env.VITE_DEMO_MODE === 'true';

const configuredUrl =
  import.meta.env.VITE_SUPABASE_URL;

const configuredAnonKey =
  import.meta.env.VITE_SUPABASE_ANON_KEY;

const url =
  configuredUrl ||
  (demoMode ? 'http://localhost:54321' : '');

const anonKey =
  configuredAnonKey ||
  (demoMode ? 'demo-anon-key' : '');

if (!demoMode && (!configuredUrl || !configuredAnonKey)) {
  console.warn(
    'Faltan VITE_SUPABASE_URL o ' +
      'VITE_SUPABASE_ANON_KEY. Revisa tu archivo .env.'
  );
}

export const supabase = createClient(
  url,
  anonKey,
  {
    auth: {
      persistSession: !demoMode,
      autoRefreshToken: !demoMode,
      detectSessionInUrl: !demoMode
    }
  }
);