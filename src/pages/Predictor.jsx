import React, { useState } from 'react';
import {
  AlertTriangle,
  BrainCircuit,
  CheckCircle2,
  RefreshCw,
  ShieldCheck,
  TrendingUp
} from 'lucide-react';

import { predictSessionSuccess } from '../lib/ragApi';

function createSessionId() {
  const timestamp = new Date()
    .toISOString()
    .replace(/[-:.TZ]/g, '')
    .slice(0, 14);

  return `sesion-${timestamp}`;
}

const initialForm = {
  sessionId: createSessionId(),
  cumplimientoPct: 85,
  repeticionesValidasPct: 80,
  dolor: 3,
  mejoraTempranaPuntos: 12
};

function formatPercentage(value) {
  return `${(Number(value) * 100).toFixed(2)} %`;
}

function formatDate(value) {
  if (!value) return 'Sin fecha';

  return new Intl.DateTimeFormat('es-CL', {
    dateStyle: 'medium',
    timeStyle: 'medium'
  }).format(new Date(value));
}

export default function Predictor() {
  const [form, setForm] = useState(initialForm);
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  function updateField(event) {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value
    }));
  }

  function resetForm() {
    setForm({
      ...initialForm,
      sessionId: createSessionId()
    });
    setPrediction(null);
    setError('');
  }

  async function submitPrediction(event) {
    event.preventDefault();
    setLoading(true);
    setError('');
    setPrediction(null);

    try {
      const response = await predictSessionSuccess(
        form
      );
      setPrediction(response);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  const isHighSuccess =
    prediction?.result ===
    'probabilidad_alta_de_exito';

  return (
    <div className="predictor-page">
      <div className="page-title">
        <div>
          <span className="section-kicker">
            MODELO PREDICTIVO SRD
          </span>
          <h1>Predicción de éxito de sesión</h1>
          <p>
            Estima la probabilidad de éxito a partir de
            indicadores de la sesión. El resultado apoya la
            revisión del kinesiólogo y no modifica el tratamiento.
          </p>
        </div>
      </div>

      {error && (
        <div className="alert error">
          {error}
        </div>
      )}

      <div className="predictor-layout">
        <section className="panel predictor-form-panel">
          <h3>
            <BrainCircuit size={19} /> Datos de entrada
          </h3>

          <div className="predictor-intro">
            <ShieldCheck size={20} />
            <div>
              <strong>Uso académico y controlado</strong>
              <span>
                Ingresa datos dentro de los rangos definidos por
                el contrato del modelo.
              </span>
            </div>
          </div>

          <form
            className="predictor-form"
            onSubmit={submitPrediction}
          >
            <label className="predictor-field">
              <span>
                Identificador de sesión
                <small>Obligatorio</small>
              </span>
              <input
                name="sessionId"
                value={form.sessionId}
                onChange={updateField}
                minLength="1"
                required
              />
            </label>

            <div className="predictor-form-grid">
              <label className="predictor-field">
                <span>
                  Cumplimiento
                  <small>0 a 100 %</small>
                </span>
                <input
                  type="number"
                  name="cumplimientoPct"
                  value={form.cumplimientoPct}
                  onChange={updateField}
                  min="0"
                  max="100"
                  step="0.1"
                  required
                />
              </label>

              <label className="predictor-field">
                <span>
                  Repeticiones válidas
                  <small>0 a 100 %</small>
                </span>
                <input
                  type="number"
                  name="repeticionesValidasPct"
                  value={form.repeticionesValidasPct}
                  onChange={updateField}
                  min="0"
                  max="100"
                  step="0.1"
                  required
                />
              </label>

              <label className="predictor-field">
                <span>
                  Dolor informado
                  <small>0 a 10</small>
                </span>
                <input
                  type="number"
                  name="dolor"
                  value={form.dolor}
                  onChange={updateField}
                  min="0"
                  max="10"
                  step="0.1"
                  required
                />
              </label>

              <label className="predictor-field">
                <span>
                  Mejora temprana
                  <small>-10 a 30 puntos</small>
                </span>
                <input
                  type="number"
                  name="mejoraTempranaPuntos"
                  value={form.mejoraTempranaPuntos}
                  onChange={updateField}
                  min="-10"
                  max="30"
                  step="0.1"
                  required
                />
              </label>
            </div>

            <div className="predictor-actions">
              <button
                className="primary-button"
                disabled={loading}
              >
                {loading ? (
                  <RefreshCw size={18} />
                ) : (
                  <TrendingUp size={18} />
                )}
                {loading
                  ? 'Calculando…'
                  : 'Generar predicción'}
              </button>

              <button
                type="button"
                className="ghost-button"
                onClick={resetForm}
                disabled={loading}
              >
                <RefreshCw size={17} /> Restablecer
              </button>
            </div>
          </form>
        </section>

        <section className="panel predictor-result-panel">
          <h3>
            <TrendingUp size={19} /> Resultado del modelo
          </h3>

          {!prediction ? (
            <div className="predictor-placeholder">
              <div className="predictor-placeholder-icon">
                <BrainCircuit size={34} />
              </div>
              <h3>Aún no hay una predicción</h3>
              <p>
                Completa los datos y selecciona Generar
                predicción para visualizar el resultado.
              </p>
            </div>
          ) : (
            <div className="prediction-card">
              <div
                className={`prediction-status ${
                  isHighSuccess ? 'success' : 'review'
                }`}
              >
                <div className="prediction-status-icon">
                  {isHighSuccess ? (
                    <CheckCircle2 size={25} />
                  ) : (
                    <AlertTriangle size={25} />
                  )}
                </div>
                <div>
                  <strong>
                    {isHighSuccess
                      ? 'Probabilidad alta de éxito'
                      : 'Requiere revisión profesional'}
                  </strong>
                  <span>
                    {isHighSuccess
                      ? 'El patrón de entrada supera el umbral del modelo.'
                      : 'El resultado debe ser revisado por el kinesiólogo.'}
                  </span>
                </div>
              </div>

              <div className="prediction-score-grid">
                <div className="prediction-score">
                  <span>Probabilidad de éxito</span>
                  <strong>
                    {formatPercentage(
                      prediction.probability_success
                    )}
                  </strong>
                </div>
                <div className="prediction-score">
                  <span>Confianza</span>
                  <strong>
                    {formatPercentage(
                      prediction.confidence
                    )}
                  </strong>
                </div>
              </div>

              <div
                className="prediction-progress"
                aria-label="Probabilidad de éxito"
              >
                <span
                  style={{
                    width: `${Math.min(
                      100,
                      Math.max(
                        0,
                        Number(
                          prediction.probability_success
                        ) * 100
                      )
                    )}%`
                  }}
                />
              </div>

              <div className="prediction-trace">
                <div>
                  <span>ID de predicción</span>
                  <strong>{prediction.prediction_id}</strong>
                </div>
                <div>
                  <span>ID de sesión</span>
                  <strong>{prediction.session_id}</strong>
                </div>
                <div>
                  <span>Versión del modelo</span>
                  <strong>{prediction.model_version}</strong>
                </div>
                <div>
                  <span>Fecha de generación</span>
                  <strong>
                    {formatDate(prediction.generated_at)}
                  </strong>
                </div>
              </div>

              <div className="prediction-disclaimer">
                <AlertTriangle size={18} />
                <span>{prediction.disclaimer}</span>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
