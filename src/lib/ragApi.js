import { supabase } from './supabase';

const API_URL =
  import.meta.env.VITE_RAG_API_URL ||
  'http://localhost:8000';

const DEMO_MODE =
  import.meta.env.VITE_DEMO_MODE === 'true';

const DEMO_USER =
  import.meta.env.VITE_DEMO_USER ||
  'demo-patient-001';

const DEMO_ROLE =
  import.meta.env.VITE_DEMO_ROLE ||
  'paciente';

async function authenticationHeaders() {
  if (DEMO_MODE) {
    return {
      'X-Demo-User': DEMO_USER,
      'X-Demo-Role': DEMO_ROLE
    };
  }

  const {
    data: { session }
  } = await supabase.auth.getSession();

  if (!session?.access_token) {
    throw new Error(
      'Tu sesión venció. Inicia sesión nuevamente.'
    );
  }

  return {
    Authorization: `Bearer ${session.access_token}`
  };
}

async function authenticatedRequest(
  path,
  options = {}
) {
  const authHeaders =
    await authenticationHeaders();

  const response = await fetch(
    `${API_URL}${path}`,
    {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...authHeaders,
        ...(options.headers || {})
      }
    }
  );

  const payload = await response
    .json()
    .catch(() => ({}));

  if (!response.ok) {
    const detail = Array.isArray(payload.detail)
      ? payload.detail
          .map((item) => item.msg)
          .join('. ')
      : payload.detail;

    throw new Error(
      detail ||
        'No fue posible comunicarse con SRD Assist.'
    );
  }

  return payload;
}

export function askAssistant({
  question,
  patientId,
  conversationId,
  history
}) {
  return authenticatedRequest('/api/chat', {
    method: 'POST',
    body: JSON.stringify({
      question,
      patient_id: patientId || null,
      conversation_id: conversationId,
      history
    })
  });
}

export function rebuildAssistantIndex() {
  return authenticatedRequest(
    '/api/index',
    {
      method: 'POST'
    }
  );
}

export function predictSessionSuccess({
  sessionId,
  cumplimientoPct,
  repeticionesValidasPct,
  dolor,
  mejoraTempranaPuntos
}) {
  return authenticatedRequest(
    '/api/predict',
    {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        cumplimiento_pct: Number(cumplimientoPct),
        repeticiones_validas_pct: Number(
          repeticionesValidasPct
        ),
        dolor_0_10: Number(dolor),
        mejora_temprana_puntos: Number(
          mejoraTempranaPuntos
        )
      })
    }
  );
}
