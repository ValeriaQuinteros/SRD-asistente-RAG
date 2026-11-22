import React, {
  useEffect,
  useState
} from 'react';
import {
  Routes,
  Route,
  Navigate,
  useLocation
} from 'react-router-dom';

import { supabase } from './lib/supabase';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Patients from './pages/Patients';
import Exercises from './pages/Exercises';
import Assignments from './pages/Assignments';
import Sessions from './pages/Sessions';
import PatientHome from './pages/PatientHome';
import Users from './pages/Users';
import Rewards from './pages/Rewards';
import PatientHelp from './pages/PatientHelp';
import Assistant from './pages/Assistant';
import Predictor from './pages/Predictor';


const DEMO_MODE =
  import.meta.env.VITE_DEMO_MODE === 'true';

const DEMO_USER_ID =
  import.meta.env.VITE_DEMO_USER ||
  'demo-patient-001';

const allowedDemoRoles = [
  'admin',
  'kinesiologo',
  'paciente'
];

const configuredDemoRole =
  import.meta.env.VITE_DEMO_ROLE ||
  'paciente';

const DEMO_ROLE = allowedDemoRoles.includes(
  configuredDemoRole
)
  ? configuredDemoRole
  : 'paciente';

const demoProfile = {
  id: DEMO_USER_ID,
  full_name: 'Usuario de demostración',
  role: DEMO_ROLE,
  active: true
};

const demoSession = {
  access_token: 'demo-local-token',
  user: {
    id: DEMO_USER_ID,
    email: 'demo@srd.local'
  },
  demo: true
};


function ProtectedRoute({
  session,
  profile,
  roles,
  children
}) {
  const location = useLocation();

  if (!session) {
    return (
      <Navigate
        to="/login"
        replace
        state={{
          from: location.pathname
        }}
      />
    );
  }

  if (!profile) {
    return (
      <div className="loading-page">
        <span className="loading-mark">
          SRD
        </span>
        <span>Cargando perfil…</span>
      </div>
    );
  }

  if (
    roles &&
    !roles.includes(profile.role)
  ) {
    return (
      <Navigate
        to={
          DEMO_MODE
            ? '/assistant'
            : '/dashboard'
        }
        replace
      />
    );
  }

  return children;
}


export default function App() {
  const [session, setSession] =
    useState(null);
  const [profile, setProfile] =
    useState(null);
  const [loading, setLoading] =
    useState(true);

  const homePath = DEMO_MODE
    ? '/assistant'
    : '/dashboard';

  async function loadProfile(userId) {
    const { data, error } = await supabase
      .from('profiles')
      .select('*')
      .eq('id', userId)
      .single();

    if (error) {
      console.error(
        'No se pudo cargar el perfil:',
        error
      );
      setProfile(null);
      return;
    }

    if (!data.active) {
      await supabase.auth.signOut();
      setProfile(null);
      return;
    }

    setProfile(data);
  }

  useEffect(() => {
    if (DEMO_MODE) {
      setSession(demoSession);
      setProfile(demoProfile);
      setLoading(false);
      return undefined;
    }

    let mounted = true;

    supabase.auth
      .getSession()
      .then(async ({ data }) => {
        if (!mounted) return;

        setSession(data.session);

        if (data.session?.user) {
          await loadProfile(
            data.session.user.id
          );
        }

        setLoading(false);
      });

    const { data: listener } =
      supabase.auth.onAuthStateChange(
        async (_event, nextSession) => {
          setSession(nextSession);

          if (nextSession?.user) {
            await loadProfile(
              nextSession.user.id
            );
          } else {
            setProfile(null);
          }

          setLoading(false);
        }
      );

    return () => {
      mounted = false;
      listener.subscription.unsubscribe();
    };
  }, []);

  if (loading) {
    return (
      <div className="loading-page">
        <span className="loading-mark">
          SRD
        </span>
        <span>Cargando plataforma…</span>
      </div>
    );
  }

  return (
    <Routes>
      <Route
        path="/login"
        element={
          session ? (
            <Navigate
              to={homePath}
              replace
            />
          ) : (
            <Login />
          )
        }
      />

      <Route
        element={
          <ProtectedRoute
            session={session}
            profile={profile}
          >
            <Layout profile={profile} />
          </ProtectedRoute>
        }
      >
        <Route
          path="/dashboard"
          element={
            <Dashboard profile={profile} />
          }
        />

        <Route
          path="/patients"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={[
                'admin',
                'kinesiologo'
              ]}
            >
              <Patients profile={profile} />
            </ProtectedRoute>
          }
        />

        <Route
          path="/exercises"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={[
                'admin',
                'kinesiologo'
              ]}
            >
              <Exercises profile={profile} />
            </ProtectedRoute>
          }
        />

        <Route
          path="/assignments"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={[
                'admin',
                'kinesiologo'
              ]}
            >
              <Assignments
                profile={profile}
              />
            </ProtectedRoute>
          }
        />

        <Route
          path="/sessions"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={[
                'admin',
                'kinesiologo',
                'paciente'
              ]}
            >
              <Sessions profile={profile} />
            </ProtectedRoute>
          }
        />

        <Route
          path="/assistant"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={[
                'admin',
                'kinesiologo',
                'paciente'
              ]}
            >
              <Assistant
                profile={profile}
              />
            </ProtectedRoute>
          }
        />

        <Route
          path="/predictor"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={[
                'admin',
                'kinesiologo'
              ]}
            >
              <Predictor />
            </ProtectedRoute>
          }
        />

        <Route
          path="/users"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={['admin']}
            >
              <Users profile={profile} />
            </ProtectedRoute>
          }
        />

        <Route
          path="/my-care"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={['paciente']}
            >
              <PatientHome
                profile={profile}
              />
            </ProtectedRoute>
          }
        />

        <Route
          path="/rewards"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={['paciente']}
            >
              <Rewards profile={profile} />
            </ProtectedRoute>
          }
        />

        <Route
          path="/help"
          element={
            <ProtectedRoute
              session={session}
              profile={profile}
              roles={['paciente']}
            >
              <PatientHelp
                profile={profile}
              />
            </ProtectedRoute>
          }
        />
      </Route>

      <Route
        path="*"
        element={
          <Navigate
            to={
              session
                ? homePath
                : '/login'
            }
            replace
          />
        }
      />
    </Routes>
  );
}
