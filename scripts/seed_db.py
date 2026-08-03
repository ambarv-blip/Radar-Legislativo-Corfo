# -*- coding: utf-8 -*-
"""
scripts/seed_db.py
=====================
Carga inicial de los 3 proyectos de prueba del MVP, con datos reales ya
validados en etapas anteriores del trabajo con Ambar (no se inventa
ningún campo). Ejecutar una sola vez: python scripts/seed_db.py
"""
import sys
import os
import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from app.database import init_db, SessionLocal, Proyecto, Evento  # noqa: E402

HOY = datetime.datetime(2026, 7, 22)

PROYECTOS = [
    dict(
        boletin="16889-05",
        nombre="AFIDE (Administradora de Fondos para el Desarrollo Productivo — banca de desarrollo)",
        camara_origen="Cámara de Diputados",
        estado_actual="Segundo trámite constitucional",
        descripcion=(
            "Proyecto que crea una nueva institucionalidad de banca de desarrollo (AFIDE), con "
            "instrumentos de financiamiento de segundo piso y garantías estatales orientados al "
            "desarrollo productivo."
        ),
        comentario_estrategico=(
            "Este proyecto nos involucra totalmente y es de interés estratégico para Corfo: debe "
            "iniciar su discusión próximamente y en las semanas siguientes vendrán las audiencias."
        ),
        prioridad_monitoreo="Crítica",
        prm_id=17500,
        link_seguimiento="https://www.camara.cl/legislacion/ProyectosDeLey/tramitacion.aspx?prmID=17500&prmBOLETIN=16889-05",
    ),
    dict(
        boletin="16686-19",
        nombre="Transferencia Tecnológica y Propiedad Intelectual",
        camara_origen="Cámara de Diputados",
        estado_actual="Aprobado por el Congreso — en control de constitucionalidad (Tribunal Constitucional)",
        descripcion=(
            "Proyecto que dicta normas sobre transferencia de tecnología y conocimiento, con foco en "
            "empresas de base científico-tecnológica (EBCT) y propiedad intelectual."
        ),
        comentario_estrategico=(
            "Senadores plantearon que falta la dimensión privada-empresarial en el debate; monitorear "
            "cómo evoluciona ese punto — no queremos que impacte lo que hacemos desde Corfo en I+D "
            "privada y propiedad intelectual."
        ),
        prioridad_monitoreo="Alta",
        prm_id=17258,
        link_seguimiento="https://www.camara.cl/legislacion/ProyectosDeLey/tramitacion.aspx?prmID=17258&prmBOLETIN=16686-19",
    ),
    dict(
        boletin="11608-09",
        nombre="Sobre el uso de agua de mar para desalinización",
        camara_origen="Senado",
        estado_actual="Tramitación terminada — Ley N° 21.813 (D. Oficial 12/05/2026)",
        descripcion=(
            "Proyecto que crea un marco institucional para el desarrollo de plantas desalinizadoras y "
            "el uso de agua de mar, incluyendo la Estrategia Nacional de Desalinización."
        ),
        comentario_estrategico=None,
        prioridad_monitoreo="Media",
        prm_id=12126,
        link_seguimiento="https://www.camara.cl/legislacion/ProyectosDeLey/tramitacion.aspx?prmID=12126&prmBOLETIN=11608-09",
    ),
]

EVENTOS = {
    "16889-05": [
        dict(fecha_evento="31 May. 2024", tipo_evento="Ingreso de proyecto",
             descripcion="Ingreso del proyecto en Primer trámite constitucional / C. Diputados. Incluye IF N° 145/31.05.2024.",
             estado_anterior=None, estado_nuevo="Primer trámite constitucional",
             fuente="Hoja histórica migrada (Etapa 2)", nivel_alerta="Informativa"),
        dict(fecha_evento="10 Dic. 2025", tipo_evento="Votación en comisión",
             descripcion=("La Comisión de Hacienda del Senado tomó la votación del proyecto: "
                          "Rechazado en general. Pasa a la Sala."),
             estado_anterior="Segundo trámite constitucional", estado_nuevo="Segundo trámite constitucional",
             fuente="senado.cl/actividad-legislativa/comisiones (verificado en etapa de validación)",
             nivel_alerta="Crítica"),
    ],
    "16686-19": [
        dict(fecha_evento="09 Jun. 2026", tipo_evento="Aprobación",
             descripcion="El Congreso Nacional aprobó el proyecto.",
             estado_anterior="Tercer trámite constitucional", estado_nuevo="Aprobado por el Congreso",
             fuente="Carey Abogados (carey.cl), verificado por búsqueda web", nivel_alerta="Crítica"),
    ],
    "11608-09": [
        dict(fecha_evento="25 Ene. 2018", tipo_evento="Ingreso de proyecto",
             descripcion="Ingreso del proyecto en Primer trámite constitucional / Senado.",
             estado_anterior=None, estado_nuevo="Primer trámite constitucional",
             fuente="Hoja histórica migrada (Etapa 2)", nivel_alerta="Informativa"),
        dict(fecha_evento="12 May. 2026", tipo_evento="Promulgación y Publicación",
             descripcion="El proyecto fue promulgado y publicado como Ley N° 21.813 (Diario Oficial 12/05/2026).",
             estado_anterior="Tercer trámite constitucional", estado_nuevo="Tramitación terminada — Ley N° 21.813",
             fuente="camara.cl (ficha de tramitación, verificada por Ambar con captura de pantalla)",
             nivel_alerta="Crítica"),
    ],
}


def seed():
    init_db()
    db = SessionLocal()
    try:
        if db.query(Proyecto).count() > 0:
            print("La base de datos ya tiene proyectos cargados — no se vuelve a sembrar.")
            return

        for p in PROYECTOS:
            proyecto = Proyecto(**p, fecha_ultima_revision=HOY, ultimo_analisis_ia=None)
            db.add(proyecto)
            db.flush()  # para obtener proyecto.id

            for ev in EVENTOS.get(p["boletin"], []):
                evento = Evento(proyecto_id=proyecto.id, fecha_deteccion=HOY,
                                 estado_revision_humana="Pendiente", **ev)
                db.add(evento)

        db.commit()
        print(f"Se cargaron {len(PROYECTOS)} proyectos y "
              f"{sum(len(v) for v in EVENTOS.values())} eventos históricos.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
