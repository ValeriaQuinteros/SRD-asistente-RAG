import unicodedata


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )
    texto = texto.replace("¿", "").replace("?", "")
    return " ".join(texto.split())


FAQ_RESPONSES = {
    normalizar("¿Cómo se realiza la flexión de rodilla?"): (
        "La flexión de rodilla consiste en doblar la "
        "articulación acercando el talón hacia los glúteos "
        "de manera lenta y controlada. Realiza el movimiento "
        "según las indicaciones de tu kinesiólogo, respetando "
        "el rango de movimiento autorizado y evitando forzar "
        "la articulación."
    ),

    normalizar("¿Puedo aumentar las repeticiones por mi cuenta?"): (
        "No. La cantidad de repeticiones, series y frecuencia "
        "debe ser establecida por tu kinesiólogo. Si consideras "
        "que el ejercicio es demasiado fácil o difícil, "
        "consulta con el profesional antes de modificar "
        "tu plan de rehabilitación."
    ),

    normalizar("¿Qué recomienda en general la OMS sobre actividad física?"): (
        "La Organización Mundial de la Salud recomienda que "
        "los adultos realicen entre 150 y 300 minutos semanales "
        "de actividad física moderada o entre 75 y 150 minutos "
        "de actividad física vigorosa. Durante la rehabilitación, "
        "la actividad debe adaptarse a las condiciones del "
        "paciente y a las indicaciones del kinesiólogo."
    ),

    normalizar("¿Qué hago si siento dolor durante un ejercicio?"): (
        "Detén el ejercicio y comunica el dolor a tu "
        "kinesiólogo antes de continuar. No fuerces el "
        "movimiento. Si el dolor es intenso, repentino "
        "o está acompañado de síntomas preocupantes, "
        "busca atención médica."
    ),
}


def obtener_respuesta(question):
    return FAQ_RESPONSES.get(normalizar(question))


FAQ_SOURCES = {
    normalizar("¿Cómo se realiza la flexión de rodilla?"): [
        {
            "title": "Protocolo informativo SRD",
            "source_type": "internal",
            "location": "protocolo_srd.md",
            "excerpt": "Toda decisión clínica corresponde al kinesiólogo responsable."
        },
        {
            "title": "Preguntas frecuentes de SRD",
            "source_type": "internal",
            "location": "preguntas_frecuentes.md",
            "excerpt": "El paciente debe revisar las instrucciones de su plan."
        }
    ],

    normalizar("¿Puedo aumentar las repeticiones por mi cuenta?"): [
        {
            "title": "Preguntas frecuentes de SRD",
            "source_type": "internal",
            "location": "preguntas_frecuentes.md",
            "excerpt": "La cantidad de series, repeticiones y frecuencia pertenece al plan indicado por el kinesiólogo."
        },
        {
            "title": "Protocolo informativo SRD",
            "source_type": "internal",
            "location": "protocolo_srd.md",
            "excerpt": "No realiza diagnósticos, no prescribe ejercicios y no modifica planes terapéuticos."
        }
    ],

    normalizar("¿Qué recomienda en general la OMS sobre actividad física?"): [
        {
            "title": "OMS: directrices sobre actividad física y comportamiento sedentario",
            "source_type": "external",
            "location": "oms_actividad_fisica.md",
            "url": "https://www.who.int/publications/i/item/9789240014886",
            "excerpt": "La OMS presenta recomendaciones de salud pública basadas en evidencia acerca de frecuencia, intensidad y duración de la actividad física."
        },
        {
            "title": "MINSAL: orientación técnica sobre actividad física y ejercicio",
            "source_type": "external",
            "location": "minsal_actividad_fisica.md",
            "url": "https://redcronicas.minsal.cl/orientacion-tecnica-actividad-fisica-y-ejercicio-segun-curso-de-vida-y-comorbilidad/",
            "excerpt": "La orientación técnica reconoce la actividad física como una herramienta relevante para la promoción de la salud."
        }
    ],

    normalizar("¿Qué hago si siento dolor durante un ejercicio?"): [
        {
            "title": "Protocolo informativo SRD",
            "source_type": "internal",
            "location": "protocolo_srd.md",
            "excerpt": "El paciente debe detener el ejercicio y contactar a su kinesiólogo si presenta dolor intenso o repentino."
        },
        {
            "title": "Preguntas frecuentes de SRD",
            "source_type": "internal",
            "location": "preguntas_frecuentes.md",
            "excerpt": "Si el ejercicio resulta demasiado fácil, difícil o doloroso, el paciente debe solicitar una revisión profesional."
        }
    ]
}


def obtener_fuentes(question):
    return FAQ_SOURCES.get(normalizar(question), [])
