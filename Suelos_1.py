# -*- coding: utf-8 -*-
"""
GeoLab - Sistema de Mecánica de Suelos (FIGMM / UNI)
Aplicación de Escritorio Profesional (CustomTkinter + Matplotlib + ReportLab)
Sincronizada con la versión Web de GeoLab (Todos los 7 Ensayos de Laboratorio)
"""

import os
import sys
import math
import datetime
import io
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import customtkinter as ctk

# Matplotlib para gráficos interactivos y exportables
import matplotlib
matplotlib.use('Agg') # backend base seguro
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as patches

# ReportLab para informes oficiales en PDF
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether, Image as RLImage
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Configuración de CustomTkinter
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ===================================================================
# PALETA OFICIAL FORMAL DE LABORATORIO (IDÉNTICA A LA VERSIÓN WEB)
# ===================================================================
PRIMARY = "#1F3A5F"          # Azul marino formal de laboratorio
PRIMARY_HOVER = "#162C49"
PRIMARY_LIGHT = "#EEF1F6"
PRIMARY_BORDER = "#C5CEDB"

ACCENT_RED = "#7F1D1D"        # Advertencias y alertas normativas
ACCENT_RED_HOVER = "#651616"
ACCENT_RED_LIGHT = "#F8EEEE"
ACCENT_RED_BORDER = "#E2C6C6"

ACCENT_GREEN = "#2F5D46"      # Estado calculado / conforme
ACCENT_GREEN_HOVER = "#244A37"
ACCENT_GREEN_LIGHT = "#EDF3EF"
ACCENT_GREEN_BORDER = "#C3D6CB"

NEUTRAL_DARK = "#111827"
NEUTRAL_HEADING = "#1B2230"
NEUTRAL_BODY = "#374151"
NEUTRAL_MUTED = "#6B7280"

FONDO = "#F3F4F6"
CARD_BG = "#FFFFFF"
CARD_BG_ALT = "#F7F8FA"
BORDER_COLOR = "#CFD4DC"
BORDER_SUBTLE = "#E3E6EB"

# Datos de proyecto predeterminados de la versión Web
DEFAULT_PROYECTO = {
    "proyecto": "Carretera Central Km 45",
    "muestra": "M-01",
    "procedencia": "Calicata C-01 (1.50 m)",
    "material": "Arcilla limosa marrón de media plasticidad",
    "ensayado": "Ing. Laboratorista",
    "fecha": datetime.datetime.now().strftime("%d/%m/%Y"),
    "solicitante": "Dirección Regional de Transportes",
    "ubicacion": "Lima - Perú",
    "cip": "CIP N° 285490",
    "firmante": "Ing. Responsable de Laboratorio",
}

# ===================================================================
# TABLA OFICIAL DE DENSIDAD DEL AGUA Y FACTOR K (ASTM D854)
# ===================================================================
TABLA_DENSIDAD_AGUA = [
    (15.0, 0.99911, 1.00090), (15.5, 0.99903, 1.00082), (16.0, 0.99894, 1.00073),
    (16.5, 0.99886, 1.00065), (17.0, 0.99877, 1.00056), (17.5, 0.99868, 1.00047),
    (18.0, 0.99859, 1.00038), (18.5, 0.99850, 1.00029), (19.0, 0.99840, 1.00019),
    (19.5, 0.99830, 1.00009), (20.0, 0.99820, 0.99999), (20.5, 0.99810, 0.99989),
    (21.0, 0.99799, 0.99978), (21.5, 0.99788, 0.99967), (22.0, 0.99777, 0.99956),
    (22.5, 0.99765, 0.99944), (23.0, 0.99754, 0.99933), (23.5, 0.99742, 0.99921),
    (24.0, 0.99730, 0.99909), (24.5, 0.99717, 0.99896), (25.0, 0.99705, 0.99884),
    (25.5, 0.99692, 0.99871), (26.0, 0.99679, 0.99858), (26.5, 0.99665, 0.99844),
    (27.0, 0.99652, 0.99831), (27.5, 0.99638, 0.99817), (28.0, 0.99624, 0.99803),
    (28.5, 0.99610, 0.99789), (29.0, 0.99595, 0.99773), (29.5, 0.99580, 0.99758),
    (30.0, 0.99565, 0.99743)
]

def obtener_propiedades_agua(temp):
    try:
        t = max(15.0, min(30.0, float(temp)))
    except (ValueError, TypeError):
        t = 20.0
    for i in range(len(TABLA_DENSIDAD_AGUA) - 1):
        t1, r1, k1 = TABLA_DENSIDAD_AGUA[i]
        t2, r2, k2 = TABLA_DENSIDAD_AGUA[i+1]
        if t1 <= t <= t2:
            f = (t - t1) / (t2 - t1) if t2 != t1 else 0.0
            return r1 + f * (r2 - r1), k1 + f * (k2 - k1)
    return 0.99820, 1.00000

# ===================================================================
# JUEGO ESTÁNDAR DE TAMICES ASTM (ASTM D6913 / D422)
# ===================================================================
ASTM_SIEVES = [
    {"id": "3in", "nombre": '3"', "abertura": 75.000, "desc": "75.0 mm"},
    {"id": "2in", "nombre": '2"', "abertura": 50.000, "desc": "50.0 mm"},
    {"id": "1_5in", "nombre": '1 1/2"', "abertura": 37.500, "desc": "37.5 mm"},
    {"id": "1in", "nombre": '1"', "abertura": 25.000, "desc": "25.0 mm"},
    {"id": "3_4in", "nombre": '3/4"', "abertura": 19.000, "desc": "19.0 mm"},
    {"id": "1_2in", "nombre": '1/2"', "abertura": 12.500, "desc": "12.5 mm"},
    {"id": "3_8in", "nombre": '3/8"', "abertura": 9.500, "desc": "9.5 mm"},
    {"id": "1_4in", "nombre": '1/4"', "abertura": 6.300, "desc": "6.30 mm"},
    {"id": "n4", "nombre": "N° 4", "abertura": 4.750, "desc": "4.75 mm"},
    {"id": "n10", "nombre": "N° 10", "abertura": 2.000, "desc": "2.00 mm"},
    {"id": "n20", "nombre": "N° 20", "abertura": 0.850, "desc": "850 µm"},
    {"id": "n30", "nombre": "N° 30", "abertura": 0.600, "desc": "600 µm"},
    {"id": "n40", "nombre": "N° 40", "abertura": 0.425, "desc": "425 µm"},
    {"id": "n60", "nombre": "N° 60", "abertura": 0.250, "desc": "250 µm"},
    {"id": "n100", "nombre": "N° 100", "abertura": 0.150, "desc": "150 µm"},
    {"id": "n140", "nombre": "N° 140", "abertura": 0.106, "desc": "106 µm"},
    {"id": "n200", "nombre": "N° 200", "abertura": 0.075, "desc": "75 µm"},
    {"id": "pan", "nombre": "Platillo / Fondo", "abertura": 0.000, "desc": "Fondo"},
]

# ===================================================================
# FUNCIONES MATEMÁTICAS Y ALGORITMOS GEOTÉCNICOS
# ===================================================================

def regresion_lineal(xs, ys):
    """Regresión por mínimos cuadrados y coeficiente R²."""
    n = len(xs)
    if n < 2:
        return 0.0, 0.0, 0.0
    sum_x = sum(xs)
    sum_y = sum(ys)
    sum_xx = sum(x * x for x in xs)
    sum_yy = sum(y * y for y in ys)
    sum_xy = sum(x * y for x, y in zip(xs, ys))
    denom = (n * sum_xx - sum_x * sum_x)
    if abs(denom) < 1e-12:
        return 0.0, sum_y / n, 0.0
    m = (n * sum_xy - sum_x * sum_y) / denom
    b = (sum_y - m * sum_x) / n
    denom_r = (n * sum_xx - sum_x * sum_x) * (n * sum_yy - sum_y * sum_y)
    r2 = 0.0
    if denom_r > 1e-12:
        r2 = ((n * sum_xy - sum_x * sum_y) ** 2) / denom_r
    return m, b, r2

def regresion_parabolica(xs, ys):
    """Ajuste polinómico de 2do grado: y = a*x^2 + b*x + c"""
    n = len(xs)
    if n < 3:
        return None
    s_x = sum(xs)
    s_x2 = sum(x ** 2 for x in xs)
    s_x3 = sum(x ** 3 for x in xs)
    s_x4 = sum(x ** 4 for x in xs)
    s_y = sum(ys)
    s_xy = sum(x * y for x, y in zip(xs, ys))
    s_x2y = sum((x ** 2) * y for x, y in zip(xs, ys))

    # Matriz 3x3
    A = [
        [s_x4, s_x3, s_x2],
        [s_x3, s_x2, s_x],
        [s_x2, s_x, float(n)]
    ]
    B = [s_x2y, s_xy, s_y]

    def det3(m):
        return (
            m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
        )

    detA = det3(A)
    if abs(detA) < 1e-12:
        return None

    def repl(m, col, vals):
        m2 = [row[:] for row in m]
        for i in range(3):
            m2[i][col] = vals[i]
        return m2

    a = det3(repl(A, 0, B)) / detA
    b = det3(repl(A, 1, B)) / detA
    c = det3(repl(A, 2, B)) / detA

    y_mean = s_y / n
    ss_tot = sum((y - y_mean) ** 2 for y in ys)
    ss_res = sum((y - (a * x ** 2 + b * x + c)) ** 2 for x, y in zip(xs, ys))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 1e-12 else 0.0

    return a, b, c, r2

def interpolar_log(x0, x1, y0, y1, y_target):
    """Interpolación logarítmica para diámetros efectivos D (tamiz)."""
    if x0 <= 0 or x1 <= 0 or y0 == y1:
        return None
    log_x0 = math.log10(x0)
    log_x1 = math.log10(x1)
    f = (y_target - y0) / (y1 - y0)
    log_xt = log_x0 + f * (log_x1 - log_x0)
    return 10.0 ** log_xt

def clasificar_aashto(p10, p40, p200, ll, ip):
    """Clasificación AASHTO M 145 con Índice de Grupo (IG)."""
    grupo = ""
    parcial = False
    if p200 <= 35.0:
        if p10 <= 50.0 and p40 <= 30.0 and p200 <= 15.0 and ip <= 6.0:
            grupo = "A-1-a"
        elif p40 <= 50.0 and p200 <= 25.0 and ip <= 6.0:
            grupo = "A-1-b"
        elif p40 >= 51.0 and p200 <= 10.0 and ip <= 0.0:
            grupo = "A-3"
        elif ll <= 40.0 and ip <= 10.0:
            grupo = "A-2-4"
        elif ll > 40.0 and ip <= 10.0:
            grupo = "A-2-5"
        elif ll <= 40.0 and ip > 10.0:
            grupo = "A-2-6"
            parcial = True
        else:
            grupo = "A-2-7"
            parcial = True
    else:
        if ll <= 40.0 and ip <= 10.0:
            grupo = "A-4"
        elif ll > 40.0 and ip <= 10.0:
            grupo = "A-5"
        elif ll <= 40.0 and ip > 10.0:
            grupo = "A-6"
        else:
            grupo = "A-7-5" if (ip <= ll - 30.0) else "A-7-6"

    ig = 0
    if grupo.startswith("A-4") or grupo.startswith("A-5") or grupo.startswith("A-6") or grupo.startswith("A-7") or parcial:
        termino2 = 0.01 * (p200 - 15.0) * (ip - 10.0)
        if parcial:
            calc_ig = termino2
        else:
            calc_ig = (p200 - 35.0) * (0.2 + 0.005 * (ll - 40.0)) + termino2
        ig = max(0, int(round(calc_ig)))
    return {"grupo": grupo, "ig": ig, "texto": f"{grupo}({ig})"}

def clasificar_sucs(p4, p10, p40, p200, ll, ip, cu, cc):
    """Clasificación SUCS ASTM D2487 con carta de plasticidad y doble símbolo."""
    lineaA = 0.73 * (ll - 20.0)
    pasos = []
    
    # Tipo de finos según Casagrande
    if 4.0 <= ip <= 7.0 and ip >= lineaA:
        tipo_finos = "CL-ML"
    elif ip > lineaA and ip >= 4.0:
        tipo_finos = "CL/CH"
    else:
        tipo_finos = "ML/MH"

    texto_plast = f"Con LL = {ll:.1f} % e IP = {ip:.1f} %, la Línea A da IP = 0.73·(LL − 20) = {lineaA:.1f} %."

    if p200 >= 50.0:
        # Suelo de grano fino
        pasos.append(f"Pasa la malla N°200 = {p200:.1f} % (≥ 50 %): Suelo de grano fino.")
        pasos.append(texto_plast)
        if tipo_finos == "CL-ML":
            sucs = {"simbolo": "CL-ML", "desc": "Arcilla limosa de baja plasticidad"}
        elif tipo_finos == "CL/CH":
            sucs = {"simbolo": "CH", "desc": "Arcilla de alta plasticidad"} if ll >= 50.0 else {"simbolo": "CL", "desc": "Arcilla de baja plasticidad"}
        else:
            sucs = {"simbolo": "MH", "desc": "Limo de alta plasticidad"} if ll >= 50.0 else {"simbolo": "ML", "desc": "Limo de baja plasticidad"}
        pasos.append(f"El punto (LL, IP) cae en la zona {sucs['simbolo']} de la carta de plasticidad (LL {'>=' if ll >= 50 else '<'} 50 %).")
    else:
        # Suelo de grano grueso
        grava = 100.0 - p4
        arena = p4 - p200
        pasos.append(f"Pasa la malla N°200 = {p200:.1f} % (< 50 %): Suelo de grano grueso.")
        es_grava = grava > arena
        prefijo = "G" if es_grava else "S"
        nombre = "Grava" if es_grava else "Arena"
        pasos.append(f"Grava = {grava:.1f} % y Arena = {arena:.1f} %: Predomina la {nombre.lower()} ({prefijo}).")

        lim_cu = 4.0 if es_grava else 6.0
        bien = (cu is not None and cc is not None and cu >= lim_cu and 1.0 <= cc <= 3.0)
        grad_txt = "bien graduada (W)" if bien else "pobremente graduada (P)"

        if p200 < 5.0:
            simbolo = f"{prefijo}W" if bien else f"{prefijo}P"
            desc = f"{nombre} {grad_txt.split(' ')[0]} graduada"
            sucs = {"simbolo": simbolo, "desc": desc}
            pasos.append(f"Finos = {p200:.1f} % (< 5 %): Clasificación por graduación → {simbolo}.")
        elif p200 <= 12.0:
            letra_f = "M" if tipo_finos == "ML/MH" else "C"
            simbolo = f"{prefijo}{'W' if bien else 'P'}-{prefijo}{letra_f}"
            desc = f"{nombre} {grad_txt.split(' ')[0]} graduada con {'limo' if letra_f == 'M' else 'arcilla'}"
            sucs = {"simbolo": simbolo, "desc": desc}
            pasos.append(f"Finos entre 5 % y 12 %: Doble símbolo ({simbolo}). {texto_plast}")
        else:
            if tipo_finos == "ML/MH":
                simbolo = f"{prefijo}M"
                desc = f"{nombre} limosa"
            elif tipo_finos == "CL/CH":
                simbolo = f"{prefijo}C"
                desc = f"{nombre} arcillosa"
            else:
                simbolo = f"{prefijo}C-{prefijo}M"
                desc = f"{nombre} arcillo-limosa"
            sucs = {"simbolo": simbolo, "desc": desc}
            pasos.append(f"Finos = {p200:.1f} % (> 12 %): Clasificación por finos ({tipo_finos}) → {simbolo}.")

    aashto = clasificar_aashto(p10, p40, p200, ll, ip)
    return {"sucs": sucs, "aashto": aashto, "pasos": pasos, "lineaA": lineaA}

def obtener_estilos_pdf():
    """Estilos tipográficos formales idénticos a los informes web de laboratorio."""
    hoja = getSampleStyleSheet()
    estilos = {}
    estilos["titulo_institucion"] = ParagraphStyle(
        "TituloInstitucion",
        parent=hoja["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=14,
        textColor=colors.HexColor(PRIMARY),
        alignment=1, # Centro
        spaceAfter=2
    )
    estilos["subtitulo_sistema"] = ParagraphStyle(
        "SubtituloSistema",
        parent=hoja["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=11,
        textColor=colors.HexColor(NEUTRAL_MUTED),
        alignment=1,
        spaceAfter=4
    )
    estilos["titulo_informe"] = ParagraphStyle(
        "TituloInforme",
        parent=hoja["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=13,
        textColor=colors.HexColor(NEUTRAL_HEADING),
        alignment=1,
        spaceAfter=2
    )
    estilos["norma_ref"] = ParagraphStyle(
        "NormaRef",
        parent=hoja["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor(ACCENT_RED),
        alignment=1,
        spaceAfter=6
    )
    estilos["seccion"] = ParagraphStyle(
        "Seccion",
        parent=hoja["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        textColor=colors.HexColor(PRIMARY),
        spaceBefore=8,
        spaceAfter=4
    )
    estilos["celda_normal"] = ParagraphStyle(
        "CeldaNormal",
        parent=hoja["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=9,
        textColor=colors.HexColor(NEUTRAL_BODY),
        alignment=0
    )
    estilos["celda_bold"] = ParagraphStyle(
        "CeldaBold",
        parent=hoja["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=9,
        textColor=colors.HexColor(NEUTRAL_HEADING),
        alignment=0
    )
    estilos["celda_centro"] = ParagraphStyle(
        "CeldaCentro",
        parent=hoja["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=9,
        textColor=colors.HexColor(NEUTRAL_BODY),
        alignment=1
    )
    estilos["celda_derecha"] = ParagraphStyle(
        "CeldaDerecha",
        parent=hoja["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=9,
        textColor=colors.HexColor(NEUTRAL_BODY),
        alignment=2
    )
    estilos["firma"] = ParagraphStyle(
        "Firma",
        parent=hoja["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=9,
        textColor=colors.HexColor(NEUTRAL_BODY),
        alignment=1
    )
    return estilos

def crear_cabecera_pdf(estilos, titulo_ensayo, norma):
    """Encabezado oficial institucional con barra superior."""
    elementos = []
    elementos.append(Paragraph("LABORATORIO DE MECÁNICA DE SUELOS • ING. GEOLÓGICA FIGMM", estilos["titulo_institucion"]))
    elementos.append(Paragraph("SISTEMA PROFESIONAL DE CONTROL GEOTÉCNICO (GEOLAB)", estilos["subtitulo_sistema"]))
    elementos.append(Paragraph(f"INFORME TÉCNICO: {titulo_ensayo.upper()}", estilos["titulo_informe"]))
    elementos.append(Paragraph(f"Norma de Referencia: {norma}", estilos["norma_ref"]))
    elementos.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor(PRIMARY), spaceAfter=6))
    return elementos

def crear_tabla_metadatos(datos_proyecto):
    """Crea la tabla de identificación del proyecto idéntica a la versión Web."""
    p = datos_proyecto
    data = [
        [
            Paragraph("<b>Proyecto / Obra:</b>", ParagraphStyle("M1", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(PRIMARY))),
            Paragraph(str(p.get("proyecto", "---")), ParagraphStyle("M2", fontName="Helvetica-Bold", fontSize=7.5, leading=9, textColor=colors.HexColor(NEUTRAL_HEADING))),
            Paragraph("<b>N.° de Muestra:</b>", ParagraphStyle("M1", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(PRIMARY))),
            Paragraph(str(p.get("muestra", "---")), ParagraphStyle("M2", fontName="Helvetica-Bold", fontSize=7.5, leading=9, textColor=colors.HexColor(NEUTRAL_HEADING)))
        ],
        [
            Paragraph("<b>Procedencia / Ubicación:</b>", ParagraphStyle("M1", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(PRIMARY))),
            Paragraph(str(p.get("procedencia", "---")), ParagraphStyle("M2", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(NEUTRAL_BODY))),
            Paragraph("<b>Fecha de Ensayo:</b>", ParagraphStyle("M1", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(PRIMARY))),
            Paragraph(str(p.get("fecha", "---")), ParagraphStyle("M2", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(NEUTRAL_BODY)))
        ],
        [
            Paragraph("<b>Descripción del Material:</b>", ParagraphStyle("M1", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(PRIMARY))),
            Paragraph(str(p.get("material", "---")), ParagraphStyle("M2", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(NEUTRAL_BODY))),
            Paragraph("<b>Ensayado por:</b>", ParagraphStyle("M1", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(PRIMARY))),
            Paragraph(str(p.get("ensayado", "---")), ParagraphStyle("M2", fontName="Helvetica", fontSize=7.5, leading=9, textColor=colors.HexColor(NEUTRAL_BODY)))
        ]
    ]
    t = Table(data, colWidths=[120, 210, 95, 115])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(CARD_BG_ALT)),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor(BORDER_COLOR)),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_SUBTLE)),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t

def crear_bloque_firmas(estilos):
    """Bloque de firmas formal de laboratorio."""
    linea = "_" * 32
    data = [
        ["", ""],
        [Paragraph(f"{linea}<br/><b>TÉCNICO DE LABORATORIO</b><br/>Responsable de Ensayo", estilos["firma"]),
         Paragraph(f"{linea}<br/><b>INGENIERO GEOTÉCNICO / JEFE</b><br/>Revisado y Autorizado", estilos["firma"])]
    ]
    t = Table(data, colWidths=[270, 270])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 20),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t

def figura_a_imagen_reportlab(fig, width=420, height=220):
    """Convierte una figura Matplotlib a un elemento RLImage en memoria."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    buf.seek(0)
    plt.close(fig)
    return RLImage(buf, width=width, height=height)

def crear_boton(parent, texto, comando, color=PRIMARY, hover=PRIMARY_HOVER, width=140, height=36, icon=""):
    """Crea un botón estilizado con la paleta formal."""
    return ctk.CTkButton(
        parent,
        text=f"{icon} {texto}".strip(),
        command=comando,
        fg_color=color,
        hover_color=hover,
        text_color="#FFFFFF",
        corner_radius=6,
        font=ctk.CTkFont(size=12, weight="bold"),
        width=width,
        height=height
    )

class Cabecera(ctk.CTkFrame):
    """Cabecera superior institucional formal FIGMM."""
    def __init__(self, parent, titulo, subtitulo=""):
        super().__init__(parent, fg_color="transparent")
        
        contenedor = ctk.CTkFrame(self, fg_color=PRIMARY, corner_radius=8, height=64)
        contenedor.pack(fill="x")
        contenedor.pack_propagate(False)

        icono_frame = ctk.CTkFrame(contenedor, fg_color=PRIMARY_HOVER, corner_radius=6, width=44, height=44)
        icono_frame.pack(side="left", padx=10, pady=10)
        icono_frame.pack_propagate(False)
        ctk.CTkLabel(
            icono_frame,
            text="⚖",
            font=ctk.CTkFont(size=22),
            text_color="#FFFFFF"
        ).pack(expand=True)

        info = ctk.CTkFrame(contenedor, fg_color="transparent")
        info.pack(side="left", padx=5, fill="y", expand=True)

        ctk.CTkLabel(
            info,
            text=titulo,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FFFFFF",
            anchor="w"
        ).pack(anchor="w", pady=(10, 1))

        if subtitulo:
            ctk.CTkLabel(
                info,
                text=subtitulo,
                font=ctk.CTkFont(size=11),
                text_color=PRIMARY_LIGHT,
                anchor="w"
            ).pack(anchor="w")

class BarraProyecto(ctk.CTkFrame):
    """Cinta superior de sincronización del proyecto (idéntica a la barra de la web)."""
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=CARD_BG, height=38, border_width=1, border_color=BORDER_COLOR, corner_radius=0)
        self.controller = controller
        self.pack_propagate(False)

        self.lbl_info = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=NEUTRAL_BODY,
            anchor="w"
        )
        self.lbl_info.pack(side="left", padx=16, pady=4, fill="x", expand=True)

        ctk.CTkButton(
            self,
            text="⚙ Datos del Proyecto",
            command=self.abrir_dialogo_proyecto,
            fg_color=PRIMARY_LIGHT,
            hover_color=PRIMARY_BORDER,
            text_color=PRIMARY,
            corner_radius=4,
            height=26,
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="right", padx=12, pady=5)

        self.actualizar()

    def actualizar(self):
        p = self.controller.datos_proyecto
        texto = f"📌 Proyecto: {p.get('proyecto', '---')}   |   Muestra: {p.get('muestra', '---')}   |   Procedencia: {p.get('procedencia', '---')}   |   Material: {p.get('material', '---')}   |   Fecha: {p.get('fecha', '---')}"
        self.lbl_info.configure(text=texto)

    def abrir_dialogo_proyecto(self):
        DialogoDatosProyecto(self, self.controller)

class DialogoDatosProyecto(ctk.CTkToplevel):
    """Ventana modal para editar la identificación del proyecto."""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.title("Identificación del Proyecto y Muestra")
        self.geometry("540x480")
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        p = self.controller.datos_proyecto
        self.configure(fg_color=FONDO)

        Cabecera(self, "DATOS DEL PROYECTO", "Se sincronizan en todos los ensayos e informes").pack(fill="x", padx=16, pady=(16, 10))

        cuerpo = ctk.CTkFrame(self, fg_color=CARD_BG, border_width=1, border_color=BORDER_COLOR, corner_radius=8)
        cuerpo.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        self.entries = {}
        campos = [
            ("proyecto", "Nombre del Proyecto / Obra:"),
            ("muestra", "N.° de Muestra / Identificador:"),
            ("procedencia", "Procedencia / Calicata / Prof.:"),
            ("material", "Descripción del Material / Suelo:"),
            ("ensayado", "Ensayado por / Laboratorista:"),
            ("fecha", "Fecha de Ensayo (DD/MM/AAAA):"),
        ]

        for i, (k, etiqueta) in enumerate(campos):
            f = ctk.CTkFrame(cuerpo, fg_color="transparent")
            f.pack(fill="x", padx=14, pady=5)
            ctk.CTkLabel(f, text=etiqueta, font=ctk.CTkFont(size=11, weight="bold"), text_color=NEUTRAL_HEADING, width=190, anchor="w").pack(side="left")
            e = ctk.CTkEntry(f, height=30, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e.insert(0, str(p.get(k, "")))
            e.pack(side="right", fill="x", expand=True)
            self.entries[k] = e

        btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        btn_bar.pack(fill="x", padx=16, pady=(0, 16))

        crear_boton(btn_bar, "Guardar y Sincronizar", self.guardar, color=PRIMARY, hover=PRIMARY_HOVER, width=180).pack(side="right", padx=4)
        crear_boton(btn_bar, "Cancelar", self.destroy, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, width=110).pack(side="right", padx=4)

    def guardar(self):
        for k, e in self.entries.items():
            self.controller.datos_proyecto[k] = e.get().strip()
        self.controller.barra_proyecto.actualizar()
        messagebox.showinfo("Datos Guardados", "Los datos del proyecto se han actualizado y sincronizado en todos los ensayos e informes.")
        self.destroy()

class TablaFormulario(ctk.CTkFrame):
    """Contenedor de formulario con encabezado elegante."""
    def __init__(self, parent, titulo="", icono="📋"):
        super().__init__(parent, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.entradas = {}
        
        if titulo:
            hdr = ctk.CTkFrame(self, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
            hdr.pack(fill="x", padx=4, pady=4)
            hdr.pack_propagate(False)
            ctk.CTkLabel(
                hdr,
                text=f"{icono}  {titulo}",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=PRIMARY
            ).pack(side="left", padx=10, pady=4)

        self.cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        self.cuerpo.pack(fill="both", expand=True, padx=8, pady=(2, 6))

    def agregar_fila(self, clave, etiqueta, unidad="", valor_defecto=""):
        f = ctk.CTkFrame(self.cuerpo, fg_color="transparent")
        f.pack(fill="x", pady=2)
        ctk.CTkLabel(f, text=etiqueta, font=ctk.CTkFont(size=11), text_color=NEUTRAL_BODY, width=210, anchor="w").pack(side="left")
        e = ctk.CTkEntry(f, height=28, width=110, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        if valor_defecto:
            e.insert(0, str(valor_defecto))
        e.pack(side="left", fill="x", expand=True, padx=(0, 6))
        if unidad:
            ctk.CTkLabel(f, text=unidad, font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_MUTED, width=45, anchor="w").pack(side="right")
        self.entradas[clave] = e
        return e

    def get(self, clave):
        if clave in self.entradas:
            return self.entradas[clave].get().strip()
        return ""

    def set(self, clave, val):
        if clave in self.entradas:
            self.entradas[clave].delete(0, "end")
            self.entradas[clave].insert(0, str(val))

    def limpiar(self):
        for e in self.entradas.values():
            e.delete(0, "end")

class BaseEnsayo(ctk.CTkFrame):
    """Estructura modular para las vistas de los 7 ensayos."""
    titulo = "ENSAYO DE LABORATORIO"
    subtitulo = "Descripción técnica"
    codigo_norma = "NORMA ASTM / NTP"
    clave_ensayo = ""

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=FONDO)
        self.controller = controller
        self.calculado = False
        self.datos_calculados = {}

        # Cabecera principal
        Cabecera(self, self.titulo, self.subtitulo).pack(fill="x", padx=20, pady=(14, 4))

        # Barra de navegación
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=20, pady=(0, 6))

        crear_boton(
            nav,
            "← Volver al Panel Principal",
            lambda: controller.mostrar("MenuPrincipal"),
            color=NEUTRAL_MUTED,
            hover=NEUTRAL_BODY,
            width=180,
            height=30
        ).pack(side="left")

        ctk.CTkLabel(
            nav,
            text=f"Norma: {self.codigo_norma}",
            font=ctk.CTkFont(size=10, slant="italic"),
            text_color=ACCENT_RED
        ).pack(side="right", padx=6)

        # Contenedor dividido en 2 columnas
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.cuerpo_principal = ctk.CTkFrame(self, fg_color="transparent")
        self.cuerpo_principal.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        self.cuerpo_principal.grid_columnconfigure(0, weight=5) # Izquierda: Entradas
        self.cuerpo_principal.grid_columnconfigure(1, weight=5) # Derecha: Resultados y gráficos
        self.cuerpo_principal.grid_rowconfigure(0, weight=1)

        self.panel_izquierdo = ctk.CTkFrame(self.cuerpo_principal, fg_color="transparent")
        self.panel_izquierdo.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        self.panel_derecho = ctk.CTkFrame(self.cuerpo_principal, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.panel_derecho.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        # Panel derecho: encabezado de resultados
        hdr_der = ctk.CTkFrame(self.panel_derecho, fg_color=PRIMARY_LIGHT, corner_radius=6, height=36)
        hdr_der.pack(fill="x", padx=6, pady=6)
        hdr_der.pack_propagate(False)
        ctk.CTkLabel(
            hdr_der,
            text="📊  Resultados del Ensayo y Gráficos",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=PRIMARY
        ).pack(side="left", padx=10, pady=4)

        self.contenedor_resultados = ctk.CTkScrollableFrame(self.panel_derecho, fg_color="transparent")
        self.contenedor_resultados.pack(fill="both", expand=True, padx=8, pady=(0, 6))

        # Barra inferior de exportación individual en panel derecho
        barra_export = ctk.CTkFrame(self.panel_derecho, fg_color="transparent", height=44)
        barra_export.pack(fill="x", padx=8, pady=6, side="bottom")
        crear_boton(
            barra_export,
            "📄 Exportar este Ensayo a PDF",
            self.exportar_pdf_seguro,
            color=ACCENT_GREEN,
            hover=ACCENT_GREEN_HOVER,
            width=220,
            height=34
        ).pack(fill="x")

        self.mostrar_placeholder_resultados()

    def mostrar_placeholder_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.contenedor_resultados,
            text="Los resultados calculados y gráficos técnicos se mostrarán aquí.\n\nComplete los datos en el panel izquierdo y presione '⚡ Calcular'.",
            font=ctk.CTkFont(size=12),
            text_color=NEUTRAL_MUTED,
            justify="center"
        ).pack(expand=True, pady=60)

    def exportar_pdf_seguro(self):
        if not self.calculado:
            messagebox.showwarning(
                "Ensayo sin Calcular",
                f"Para exportar el informe de '{self.titulo}', primero ingrese los datos y presione '⚡ Calcular'."
            )
            return
        self.exportar_pdf()

    def exportar_pdf(self):
        pass

    def calcular(self):
        pass

    def limpiar(self):
        self.calculado = False
        self.datos_calculados = {}
        self.mostrar_placeholder_resultados()

    def cargar_demo(self):
        pass

# -------------------------------------------------------------------
# ENSAYO 01: CONTENIDO DE HUMEDAD (ASTM D2216 / NTP 339.127)
# -------------------------------------------------------------------
class ContenidoHumedad(BaseEnsayo):
    titulo = "01. CONTENIDO DE HUMEDAD"
    subtitulo = "Determinación del contenido de humedad en horno según ASTM D2216 / NTP 339.127"
    codigo_norma = "ASTM D2216 • NTP 339.127 • MTC E 108"
    clave_ensayo = "humedad"

    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        scroll_in = ctk.CTkScrollableFrame(self.panel_izquierdo, fg_color="transparent")
        scroll_in.pack(fill="both", expand=True)

        # Condiciones de secado
        self.form_cond = TablaFormulario(scroll_in, "Condiciones de Secado en Horno", "🌡")
        self.form_cond.pack(fill="x", pady=(0, 8))
        self.form_cond.agregar_fila("temp", "Temperatura de secado", "°C", "110.0")
        self.form_cond.agregar_fila("tiempo", "Tiempo en el horno", "h", "24.0")

        # Tabla de pesadas
        self.card_pesadas = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.card_pesadas.pack(fill="x", pady=4)

        hdr_p = ctk.CTkFrame(self.card_pesadas, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr_p.pack(fill="x", padx=4, pady=4)
        hdr_p.pack_propagate(False)
        ctk.CTkLabel(hdr_p, text="⚖  Determinaciones de Masa (Cápsulas)", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        self.filas_pesadas = []
        self.f_tabla = ctk.CTkFrame(self.card_pesadas, fg_color="transparent")
        self.f_tabla.pack(fill="x", padx=6, pady=4)

        headers = ["N°", "N° de\nrecipiente", "Masa del\nrecipiente (M1) [g]", "Masa del recipiente +\nmasa del suelo húmedo (M2) [g]", "Masa del recipiente +\nmasa del suelo seco (M3) [g]"]
        cols_w = [30, 85, 120, 170, 170]
        h_frame = ctk.CTkFrame(self.f_tabla, fg_color=CARD_BG_ALT, height=40)
        h_frame.pack(fill="x", pady=2)
        for t, w in zip(headers, cols_w):
            ctk.CTkLabel(h_frame, text=t, font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING, width=w).pack(side="left", padx=2)

        for i in range(1, 4):
            self.agregar_fila_pesada(i)

        # Botonera de acciones
        b_bar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        b_bar.pack(fill="x", pady=8)
        crear_boton(b_bar, "Calcular", self.calcular, color=PRIMARY, hover=PRIMARY_HOVER, icon="⚡").pack(side="left", padx=3, fill="x", expand=True)
        crear_boton(b_bar, "Ejemplo (Demo)", self.cargar_demo, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, icon="🧪").pack(side="left", padx=3, fill="x", expand=True)
        b_bar.winfo_children()[-1].configure(text_color=PRIMARY)
        crear_boton(b_bar, "Limpiar", self.limpiar, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, icon="🗑").pack(side="left", padx=3, fill="x", expand=True)

    def agregar_fila_pesada(self, num):
        rf = ctk.CTkFrame(self.f_tabla, fg_color="transparent")
        rf.pack(fill="x", pady=2)
        ctk.CTkLabel(rf, text=str(num), font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY, width=30).pack(side="left", padx=2)
        e_id = ctk.CTkEntry(rf, height=26, width=90, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        e_id.insert(0, f"C-{num}")
        e_id.pack(side="left", padx=2)
        e_mr = ctk.CTkEntry(rf, height=26, width=110, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        e_mr.pack(side="left", padx=2)
        e_mh = ctk.CTkEntry(rf, height=26, width=120, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        e_mh.pack(side="left", padx=2)
        e_ms = ctk.CTkEntry(rf, height=26, width=120, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        e_ms.pack(side="left", padx=2)
        self.filas_pesadas.append({"num": num, "id": e_id, "mr": e_mr, "mh": e_mh, "ms": e_ms})

    def calcular(self):
        try:
            det = []
            for r in self.filas_pesadas:
                id_val = r["id"].get().strip()
                mr_val = r["mr"].get().strip()
                mh_val = r["mh"].get().strip()
                ms_val = r["ms"].get().strip()
                if not mr_val and not mh_val and not ms_val:
                    continue
                if not mr_val or not mh_val or not ms_val:
                    raise ValueError(f"En la fila {r['num']}, complete todas las masas requeridas.")
                mr, mh, ms = float(mr_val), float(mh_val), float(ms_val)
                if mh <= mr or ms <= mr:
                    raise ValueError(f"En la fila {r['num']}, las masas (M2) y (M3) deben ser mayores que la masa del recipiente (M1).")
                if mh < ms:
                    raise ValueError(f"En la fila {r['num']}, la masa del recipiente + suelo húmedo (M2) no puede ser menor a la del recipiente + suelo seco (M3).")
                mw = mh - ms
                mss = ms - mr
                w = (mw / mss) * 100.0
                det.append({"num": r["num"], "id": id_val, "mr": mr, "mh": mh, "ms": ms, "mw": mw, "mss": mss, "w": w})

            if not det:
                raise ValueError("Ingrese los datos de al menos una determinación.")

            temp = float(self.form_cond.get("temp") or 110.0)
            tiempo = float(self.form_cond.get("tiempo") or 24.0)
            prom = sum(d["w"] for d in det) / len(det)

            self.datos_calculados = {
                "determinaciones": det,
                "temp": temp,
                "tiempo": tiempo,
                "promedio": prom
            }
            self.calculado = True

            # Sincronizar en el controlador
            self.controller.geo_state["ensayos"]["humedad"] = self.datos_calculados
            self.mostrar_resultados()
            messagebox.showinfo("Cálculo Exitoso", f"Contenido de Humedad Promedio calculado:\n\nw = {prom:.1f} %")

        except Exception as e:
            messagebox.showerror("Error en Humedad", str(e))

    def mostrar_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()

        d = self.datos_calculados
        # Tarjeta de resultado principal
        res_card = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        res_card.pack(fill="x", pady=(4, 10))
        ctk.CTkLabel(res_card, text="CONTENIDO DE HUMEDAD PROMEDIO (w):", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(pady=(8, 2))
        ctk.CTkLabel(res_card, text=f"{d['promedio']:.1f} %", font=ctk.CTkFont(size=26, weight="bold"), text_color=PRIMARY).pack(pady=(0, 8))

        # Tabla de resumen
        t_frame = ctk.CTkFrame(self.contenedor_resultados, fg_color="transparent")
        t_frame.pack(fill="x", pady=4)
        headers = ["N°", "N° recipiente", "M. Agua (g)", "M. Seca (g)", "Humedad (w)"]
        cols_w = [30, 80, 100, 100, 110]
        hf = ctk.CTkFrame(t_frame, fg_color=CARD_BG_ALT, height=26)
        hf.pack(fill="x", pady=2)
        for h, w in zip(headers, cols_w):
            ctk.CTkLabel(hf, text=h, font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING, width=w).pack(side="left", padx=2)

        for det in d["determinaciones"]:
            rf = ctk.CTkFrame(t_frame, fg_color="#FFFFFF", border_width=1, border_color=BORDER_SUBTLE)
            rf.pack(fill="x", pady=1)
            ctk.CTkLabel(rf, text=str(det["num"]), font=ctk.CTkFont(size=10), width=30).pack(side="left", padx=2)
            ctk.CTkLabel(rf, text=det["id"], font=ctk.CTkFont(size=10, weight="bold"), width=80).pack(side="left", padx=2)
            ctk.CTkLabel(rf, text=f"{det['mw']:.1f}", font=ctk.CTkFont(size=10), width=100).pack(side="left", padx=2)
            ctk.CTkLabel(rf, text=f"{det['mss']:.1f}", font=ctk.CTkFont(size=10), width=100).pack(side="left", padx=2)
            ctk.CTkLabel(rf, text=f"{det['w']:.1f} %", font=ctk.CTkFont(size=10, weight="bold"), text_color=ACCENT_GREEN, width=110).pack(side="left", padx=2)

    def cargar_demo(self):
        self.filas_pesadas[0]["id"].delete(0, "end"); self.filas_pesadas[0]["id"].insert(0, "T2-91")
        self.filas_pesadas[0]["mr"].delete(0, "end"); self.filas_pesadas[0]["mr"].insert(0, "79.10")
        self.filas_pesadas[0]["mh"].delete(0, "end"); self.filas_pesadas[0]["mh"].insert(0, "637.00")
        self.filas_pesadas[0]["ms"].delete(0, "end"); self.filas_pesadas[0]["ms"].insert(0, "582.60")

        self.filas_pesadas[1]["id"].delete(0, "end"); self.filas_pesadas[1]["id"].insert(0, "T2-92")
        self.filas_pesadas[1]["mr"].delete(0, "end"); self.filas_pesadas[1]["mr"].insert(0, "113.30")
        self.filas_pesadas[1]["mh"].delete(0, "end"); self.filas_pesadas[1]["mh"].insert(0, "742.00")
        self.filas_pesadas[1]["ms"].delete(0, "end"); self.filas_pesadas[1]["ms"].insert(0, "682.00")

        self.filas_pesadas[2]["id"].delete(0, "end"); self.filas_pesadas[2]["id"].insert(0, "C-3")
        self.filas_pesadas[2]["mr"].delete(0, "end")
        self.filas_pesadas[2]["mh"].delete(0, "end")
        self.filas_pesadas[2]["ms"].delete(0, "end")
        self.calcular()

    def limpiar(self):
        super().limpiar()
        for r in self.filas_pesadas:
            r["mr"].delete(0, "end")
            r["mh"].delete(0, "end")
            r["ms"].delete(0, "end")

    def exportar_pdf(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe Técnico de Contenido de Humedad",
            defaultextension=".pdf",
            initialfile=f"Informe_Humedad_{self.controller.datos_proyecto.get('muestra', 'M-01')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return
        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = crear_cabecera_pdf(est, self.titulo, self.codigo_norma)
            elems.append(crear_tabla_metadatos(self.controller.datos_proyecto))
            elems.append(Spacer(1, 10))

            elems.append(Paragraph("CONDICIONES DE ENSAYO", est["seccion"]))
            elems.append(Paragraph(f"Horno de secado a {self.datos_calculados['temp']:.1f} °C durante {self.datos_calculados['tiempo']:.1f} horas.", est["celda_normal"]))
            elems.append(Spacer(1, 8))

            elems.append(Paragraph("REGISTRO DE PESADAS Y RESULTADOS", est["seccion"]))
            t_data = [["N°", "N° de\nrecipiente", "Masa del\nrecipiente M1 (g)", "Masa recip. + suelo\nhúmedo M2 (g)", "Masa recip. + suelo\nseco M3 (g)", "Masa de\nagua Mw (g)", "Masa de suelo\nseco Ms (g)", "Humedad\nw (%)"]]
            for d in self.datos_calculados["determinaciones"]:
                t_data.append([
                    str(d["num"]), d["id"], f"{d['mr']:.2f}", f"{d['mh']:.2f}", f"{d['ms']:.2f}",
                    f"{d['mw']:.1f}", f"{d['mss']:.1f}", f"{d['w']:.1f} %"
                ])
            t_data.append(["", "", "", "", "", "", "PROMEDIO (w):", f"{self.datos_calculados['promedio']:.1f} %"])

            tabla = Table(t_data, colWidths=[25, 55, 75, 100, 100, 60, 65, 60])
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor(PRIMARY_LIGHT)),
                ("FONTNAME", (-2, -1), (-1, -1), "Helvetica-Bold"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elems.append(tabla)
            elems.append(Spacer(1, 14))
            elems.append(crear_bloque_firmas(est))

            doc.build(elems)
            if messagebox.askyesno("PDF Generado", f"Informe guardado con éxito:\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))

# -------------------------------------------------------------------
# ENSAYO 02: PESO VOLUMÉTRICO Y DENSIDAD (NTP 339.139 / ASTM D7263)
# -------------------------------------------------------------------
class PesoVolumetrico(BaseEnsayo):
    titulo = "02. PESO VOLUMÉTRICO Y DENSIDAD"
    subtitulo = "Densidad natural húmeda, seca y peso unitario según NTP 339.139 / ASTM D7263"
    codigo_norma = "NTP 339.139 • ASTM D7263 • MTC E 112"
    clave_ensayo = "volumetrico"

    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        scroll_in = ctk.CTkScrollableFrame(self.panel_izquierdo, fg_color="transparent")
        scroll_in.pack(fill="both", expand=True)

        # Selector de método
        f_metodo = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        f_metodo.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(f_metodo, text="Método de Determinación:", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=12, pady=8)
        self.metodo_var = tk.StringVar(value="parafina")
        self.seg_metodo = ctk.CTkSegmentedButton(
            f_metodo,
            values=["Parafina (NTP 339.139)", "Cilindro / Molde (ASTM D7263)"],
            command=self.cambiar_metodo
        )
        self.seg_metodo.set("Parafina (NTP 339.139)")
        self.seg_metodo.pack(side="right", padx=12, pady=6)

        # Humedad del suelo y sincronización
        f_hum = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        f_hum.pack(fill="x", pady=4)
        ctk.CTkLabel(f_hum, text="Contenido de Humedad (w) [%]:", font=ctk.CTkFont(size=11, weight="bold"), text_color=NEUTRAL_HEADING).pack(side="left", padx=12, pady=8)
        self.e_hum = ctk.CTkEntry(f_hum, width=80, height=28, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        self.e_hum.pack(side="left", padx=6)
        crear_boton(f_hum, "Sincronizar desde Ensayo 01", self.sincronizar_humedad, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, width=170, height=26, icon="🔗").pack(side="right", padx=12)
        f_hum.winfo_children()[-1].configure(text_color=PRIMARY)

        # Formulario Parafina
        self.card_parafina = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.card_parafina.pack(fill="x", pady=4)
        hdr_par = ctk.CTkFrame(self.card_parafina, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr_par.pack(fill="x", padx=4, pady=4)
        hdr_par.pack_propagate(False)
        ctk.CTkLabel(hdr_par, text="🕯  Método Muestra Parafinada (NTP 339.139)", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        f_dens_p = ctk.CTkFrame(self.card_parafina, fg_color="transparent")
        f_dens_p.pack(fill="x", padx=10, pady=4)
        ctk.CTkLabel(f_dens_p, text="Densidad de la Parafina (ρp):", font=ctk.CTkFont(size=11), text_color=NEUTRAL_BODY).pack(side="left")
        self.e_rho_parafina = ctk.CTkEntry(f_dens_p, width=70, height=26, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        self.e_rho_parafina.insert(0, "0.87")
        self.e_rho_parafina.pack(side="left", padx=6)
        ctk.CTkLabel(f_dens_p, text="g/cm³", font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_MUTED).pack(side="left")

        self.filas_parafina = []
        f_tp = ctk.CTkFrame(self.card_parafina, fg_color="transparent")
        f_tp.pack(fill="x", padx=6, pady=4)
        headers_p = ["Prueba", "M. Suelo (Mm) [g]", "M. Parafinada (Mm+p) [g]", "M. Sumergida [g]"]
        cols_wp = [50, 130, 150, 130]
        hf_p = ctk.CTkFrame(f_tp, fg_color=CARD_BG_ALT, height=26)
        hf_p.pack(fill="x", pady=2)
        for h, w in zip(headers_p, cols_wp):
            ctk.CTkLabel(hf_p, text=h, font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING, width=w).pack(side="left", padx=2)

        for i in range(1, 3):
            rf = ctk.CTkFrame(f_tp, fg_color="transparent")
            rf.pack(fill="x", pady=2)
            ctk.CTkLabel(rf, text=f"Prueba {i}", font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY, width=50).pack(side="left", padx=2)
            e_mm = ctk.CTkEntry(rf, height=26, width=130, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_mm.pack(side="left", padx=2)
            e_mmp = ctk.CTkEntry(rf, height=26, width=150, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_mmp.pack(side="left", padx=2)
            e_msum = ctk.CTkEntry(rf, height=26, width=130, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_msum.pack(side="left", padx=2)
            self.filas_parafina.append({"num": i, "mm": e_mm, "mmp": e_mmp, "msum": e_msum})

        # Formulario Cilindro (oculto por defecto)
        self.card_cilindro = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        hdr_cil = ctk.CTkFrame(self.card_cilindro, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr_cil.pack(fill="x", padx=4, pady=4)
        hdr_cil.pack_propagate(False)
        ctk.CTkLabel(hdr_cil, text="🥫  Método del Cilindro / Molde (ASTM D7263)", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        self.form_cilindro = TablaFormulario(self.card_cilindro)
        self.form_cilindro.pack(fill="x", padx=6, pady=4)
        self.form_cilindro.agregar_fila("mm", "Masa del molde vacío (Mm)", "g", "4178.0")
        self.form_cilindro.agregar_fila("mts", "Masa molde + suelo húmedo (Mts)", "g", "6186.8")
        self.form_cilindro.agregar_fila("vol", "Volumen interior del molde (V)", "cm³", "944.0")

        # Botonera
        b_bar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        b_bar.pack(fill="x", pady=8)
        crear_boton(b_bar, "Calcular", self.calcular, color=PRIMARY, hover=PRIMARY_HOVER, icon="⚡").pack(side="left", padx=3, fill="x", expand=True)
        crear_boton(b_bar, "Ejemplo (Demo)", self.cargar_demo, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, icon="🧪").pack(side="left", padx=3, fill="x", expand=True)
        b_bar.winfo_children()[-1].configure(text_color=PRIMARY)
        crear_boton(b_bar, "Limpiar", self.limpiar, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, icon="🗑").pack(side="left", padx=3, fill="x", expand=True)

    def cambiar_metodo(self, opcion):
        if "Parafina" in opcion:
            self.card_parafina.pack(fill="x", pady=4)
            self.card_cilindro.pack_forget()
            self.metodo_var.set("parafina")
        else:
            self.card_parafina.pack_forget()
            self.card_cilindro.pack(fill="x", pady=4)
            self.metodo_var.set("cilindro")

    def sincronizar_humedad(self):
        h = self.controller.geo_state["ensayos"].get("humedad", {})
        if h and "promedio" in h:
            self.e_hum.delete(0, "end")
            self.e_hum.insert(0, f"{h['promedio']:.2f}")
            messagebox.showinfo("Sincronización Exitosa", f"Humedad sincronizada desde Ensayo 01:\nw = {h['promedio']:.2f} %")
        else:
            messagebox.showwarning("Sin Datos de Humedad", "Aún no se ha calculado el Ensayo 01 (Contenido de Humedad). Ingrésela manualmente.")

    def calcular(self):
        try:
            metodo = self.metodo_var.get()
            w_str = self.e_hum.get().strip()
            w = float(w_str) if w_str else None

            if metodo == "parafina":
                rho_p = float(self.e_rho_parafina.get().strip() or 0.87)
                pruebas = []
                for r in self.filas_parafina:
                    mm_s, mmp_s, msum_s = r["mm"].get().strip(), r["mmp"].get().strip(), r["msum"].get().strip()
                    if not mm_s and not mmp_s and not msum_s:
                        continue
                    if not mm_s or not mmp_s or not msum_s:
                        raise ValueError(f"En Prueba {r['num']}, complete todas las pesadas.")
                    mm, mmp, msum = float(mm_s), float(mmp_s), float(msum_s)
                    if mmp <= mm:
                        raise ValueError(f"En Prueba {r['num']}, la masa parafinada debe ser mayor a la masa de suelo.")
                    vmp = mmp - msum
                    mp = mmp - mm
                    vp = mp / rho_p
                    vm = vmp - vp
                    if vm <= 0:
                        raise ValueError(f"En Prueba {r['num']}, el volumen de suelo es inválido.")
                    rho_h = mm / vm
                    gamma_h = rho_h * 9.80665
                    rho_d = rho_h / (1.0 + w / 100.0) if w is not None else None
                    gamma_d = gamma_h / (1.0 + w / 100.0) if w is not None else None
                    pruebas.append({
                        "num": r["num"], "mm": mm, "mmp": mmp, "msum": msum,
                        "vmp": vmp, "mp": mp, "vp": vp, "vm": vm,
                        "rho_h": rho_h, "gamma_h": gamma_h, "rho_d": rho_d, "gamma_d": gamma_d
                    })

                if not pruebas:
                    raise ValueError("Ingrese datos en al menos una prueba parafinada.")

                prom_rho_h = sum(p["rho_h"] for p in pruebas) / len(pruebas)
                prom_gamma_h = sum(p["gamma_h"] for p in pruebas) / len(pruebas)
                prom_rho_d = sum(p["rho_d"] for p in pruebas) / len(pruebas) if w is not None else None
                prom_gamma_d = sum(p["gamma_d"] for p in pruebas) / len(pruebas) if w is not None else None

                self.datos_calculados = {
                    "metodo": "parafina",
                    "pruebas": pruebas,
                    "humedad": w,
                    "rho_humeda": prom_rho_h,
                    "gamma_kn_m3": prom_gamma_h,
                    "rho_seca": prom_rho_d,
                    "gamma_seca": prom_gamma_d,
                }
            else:
                mm = float(self.form_cilindro.get("mm"))
                mts = float(self.form_cilindro.get("mts"))
                vol = float(self.form_cilindro.get("vol"))
                if mts <= mm or vol <= 0:
                    raise ValueError("Los datos del molde son incoherentes.")
                msuelo = mts - mm
                rho_h = msuelo / vol
                gamma_h = rho_h * 9.80665
                rho_d = rho_h / (1.0 + w / 100.0) if w is not None else None
                gamma_d = gamma_h / (1.0 + w / 100.0) if w is not None else None

                self.datos_calculados = {
                    "metodo": "cilindro",
                    "mm": mm, "mts": mts, "v": vol, "msuelo": msuelo,
                    "humedad": w,
                    "rho_humeda": rho_h,
                    "gamma_kn_m3": gamma_h,
                    "rho_seca": rho_d,
                    "gamma_seca": gamma_d,
                }

            self.calculado = True
            self.controller.geo_state["ensayos"]["volumetrico"] = self.datos_calculados
            self.mostrar_resultados()
            messagebox.showinfo("Cálculo Exitoso", f"Densidad húmeda: {self.datos_calculados['rho_humeda']:.3f} g/cm³\nPeso volumétrico: {self.datos_calculados['gamma_kn_m3']:.2f} kN/m³")

        except Exception as e:
            messagebox.showerror("Error en Peso Volumétrico", str(e))

    def mostrar_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()

        d = self.datos_calculados
        res_card = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        res_card.pack(fill="x", pady=(4, 10))

        c_grid = ctk.CTkFrame(res_card, fg_color="transparent")
        c_grid.pack(fill="x", padx=10, pady=8)
        c_grid.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(c_grid, text="DENSIDAD HÚMEDA NATURAL (ρ):", font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY).grid(row=0, column=0, pady=1)
        ctk.CTkLabel(c_grid, text=f"{d['rho_humeda']:.3f} g/cm³", font=ctk.CTkFont(size=20, weight="bold"), text_color=PRIMARY).grid(row=1, column=0, pady=1)

        ctk.CTkLabel(c_grid, text="PESO VOLUMÉTRICO HÚMEDO (γ):", font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY).grid(row=0, column=1, pady=1)
        ctk.CTkLabel(c_grid, text=f"{d['gamma_kn_m3']:.2f} kN/m³", font=ctk.CTkFont(size=20, weight="bold"), text_color=PRIMARY).grid(row=1, column=1, pady=1)

        if d.get("rho_seca"):
            ctk.CTkLabel(c_grid, text="DENSIDAD SECA (ρd):", font=ctk.CTkFont(size=10, weight="bold"), text_color=ACCENT_GREEN).grid(row=2, column=0, pady=(8, 1))
            ctk.CTkLabel(c_grid, text=f"{d['rho_seca']:.3f} g/cm³", font=ctk.CTkFont(size=18, weight="bold"), text_color=ACCENT_GREEN).grid(row=3, column=0, pady=1)

            ctk.CTkLabel(c_grid, text="PESO VOLUMÉTRICO SECO (γd):", font=ctk.CTkFont(size=10, weight="bold"), text_color=ACCENT_GREEN).grid(row=2, column=1, pady=(8, 1))
            ctk.CTkLabel(c_grid, text=f"{d['gamma_seca']:.2f} kN/m³", font=ctk.CTkFont(size=18, weight="bold"), text_color=ACCENT_GREEN).grid(row=3, column=1, pady=1)

        # Cuadro de resumen detallado
        t_frame = ctk.CTkFrame(self.contenedor_resultados, fg_color=CARD_BG, corner_radius=6, border_width=1, border_color=BORDER_COLOR)
        t_frame.pack(fill="x", pady=6)
        params = [
            ("Método empleado", "Muestra Parafinada" if d["metodo"] == "parafina" else "Cilindro / Molde"),
            ("Contenido de humedad (w)", f"{d['humedad']:.2f} %" if d.get("humedad") else "No especificado"),
            ("Densidad húmeda (kg/m³)", f"{d['rho_humeda'] * 1000.0:.1f} kg/m³"),
            ("Densidad seca (kg/m³)", f"{d['rho_seca'] * 1000.0:.1f} kg/m³" if d.get("rho_seca") else "---"),
        ]
        for p, v in params:
            rf = ctk.CTkFrame(t_frame, fg_color="transparent")
            rf.pack(fill="x", padx=10, pady=3)
            ctk.CTkLabel(rf, text=p, font=ctk.CTkFont(size=11), text_color=NEUTRAL_BODY).pack(side="left")
            ctk.CTkLabel(rf, text=v, font=ctk.CTkFont(size=11, weight="bold"), text_color=NEUTRAL_HEADING).pack(side="right")

    def cargar_demo(self):
        self.e_hum.delete(0, "end"); self.e_hum.insert(0, "10.68")
        if self.metodo_var.get() == "parafina":
            self.filas_parafina[0]["mm"].delete(0, "end"); self.filas_parafina[0]["mm"].insert(0, "158.40")
            self.filas_parafina[0]["mmp"].delete(0, "end"); self.filas_parafina[0]["mmp"].insert(0, "165.20")
            self.filas_parafina[0]["msum"].delete(0, "end"); self.filas_parafina[0]["msum"].insert(0, "76.50")

            self.filas_parafina[1]["mm"].delete(0, "end"); self.filas_parafina[1]["mm"].insert(0, "182.10")
            self.filas_parafina[1]["mmp"].delete(0, "end"); self.filas_parafina[1]["mmp"].insert(0, "189.90")
            self.filas_parafina[1]["msum"].delete(0, "end"); self.filas_parafina[1]["msum"].insert(0, "88.20")
        else:
            self.form_cilindro.set("mm", "4178.0")
            self.form_cilindro.set("mts", "6186.8")
            self.form_cilindro.set("vol", "944.0")
        self.calcular()

    def exportar_pdf(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe Técnico de Peso Volumétrico",
            defaultextension=".pdf",
            initialfile=f"Informe_Peso_Volumetrico_{self.controller.datos_proyecto.get('muestra', 'M-01')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return
        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = crear_cabecera_pdf(est, self.titulo, self.codigo_norma)
            elems.append(crear_tabla_metadatos(self.controller.datos_proyecto))
            elems.append(Spacer(1, 10))

            elems.append(Paragraph("SÍNTESIS DE RESULTADOS", est["seccion"]))
            d = self.datos_calculados
            t_data = [
                ["Parámetro", "Símbolo", "Valor Obtenido", "Unidad"],
                ["Densidad húmeda natural", "ρ", f"{d['rho_humeda']:.4f}", "g/cm³"],
                ["Peso volumétrico húmedo", "γ", f"{d['gamma_kn_m3']:.3f}", "kN/m³"],
                ["Densidad seca", "ρd", f"{d['rho_seca']:.4f}" if d.get('rho_seca') else "---", "g/cm³"],
                ["Peso volumétrico seco", "γd", f"{d['gamma_seca']:.3f}" if d.get('gamma_seca') else "---", "kN/m³"],
                ["Contenido de humedad", "w", f"{d['humedad']:.2f} %" if d.get('humedad') else "---", "%"],
            ]
            t = Table(t_data, colWidths=[200, 70, 120, 100])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elems.append(t)
            elems.append(Spacer(1, 16))
            elems.append(crear_bloque_firmas(est))

            doc.build(elems)
            if messagebox.askyesno("PDF Generado", f"Informe guardado con éxito:\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))

# -------------------------------------------------------------------
# ENSAYO 03: GRAVEDAD ESPECÍFICA (ASTM D854 / NTP 339.131)
# -------------------------------------------------------------------
class GravedadEspecifica(BaseEnsayo):
    titulo = "03. GRAVEDAD ESPECÍFICA (Gs)"
    subtitulo = "Gravedad específica de los sólidos mediante picnómetro de agua según ASTM D854"
    codigo_norma = "ASTM D854 • NTP 339.131 • MTC E 107"
    clave_ensayo = "gravedad"

    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        scroll_in = ctk.CTkScrollableFrame(self.panel_izquierdo, fg_color="transparent")
        scroll_in.pack(fill="both", expand=True)

        self.card_pic = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.card_pic.pack(fill="x", pady=4)
        hdr = ctk.CTkFrame(self.card_pic, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr.pack(fill="x", padx=4, pady=4)
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🍶  Ensayos con Picnómetro y Corrección Térmica (K)", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        self.filas_pic = []
        f_tp = ctk.CTkFrame(self.card_pic, fg_color="transparent")
        f_tp.pack(fill="x", padx=6, pady=4)
        headers = ["Prueba", "T° [°C]", "Picn.+Agua (Mpw) [g]", "Suelo Seco (Ms) [g]", "Picn.+Suelo+Agua [g]"]
        cols_w = [55, 65, 125, 115, 125]
        hf = ctk.CTkFrame(f_tp, fg_color=CARD_BG_ALT, height=26)
        hf.pack(fill="x", pady=2)
        for h, w in zip(headers, cols_w):
            ctk.CTkLabel(hf, text=h, font=ctk.CTkFont(size=9, weight="bold"), text_color=NEUTRAL_HEADING, width=w).pack(side="left", padx=2)

        for i in range(1, 3):
            rf = ctk.CTkFrame(f_tp, fg_color="transparent")
            rf.pack(fill="x", pady=2)
            ctk.CTkLabel(rf, text=f"P-{i}", font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY, width=55).pack(side="left", padx=2)
            e_t = ctk.CTkEntry(rf, height=26, width=65, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_t.insert(0, "16.5")
            e_t.pack(side="left", padx=2)
            e_mpw = ctk.CTkEntry(rf, height=26, width=125, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_mpw.pack(side="left", padx=2)
            e_ms = ctk.CTkEntry(rf, height=26, width=115, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_ms.pack(side="left", padx=2)
            e_mpsw = ctk.CTkEntry(rf, height=26, width=125, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_mpsw.pack(side="left", padx=2)
            self.filas_pic.append({"num": i, "temp": e_t, "mpw": e_mpw, "ms": e_ms, "mpsw": e_mpsw})

        # Botonera
        b_bar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        b_bar.pack(fill="x", pady=8)
        crear_boton(b_bar, "Calcular", self.calcular, color=PRIMARY, hover=PRIMARY_HOVER, icon="⚡").pack(side="left", padx=3, fill="x", expand=True)
        crear_boton(b_bar, "Ejemplo (Demo)", self.cargar_demo, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, icon="🧪").pack(side="left", padx=3, fill="x", expand=True)
        b_bar.winfo_children()[-1].configure(text_color=PRIMARY)
        crear_boton(b_bar, "Limpiar", self.limpiar, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, icon="🗑").pack(side="left", padx=3, fill="x", expand=True)

    def calcular(self):
        try:
            pruebas = []
            for r in self.filas_pic:
                t_s = r["temp"].get().strip()
                mpw_s = r["mpw"].get().strip()
                ms_s = r["ms"].get().strip()
                mpsw_s = r["mpsw"].get().strip()
                if not mpw_s and not ms_s and not mpsw_s:
                    continue
                if not t_s or not mpw_s or not ms_s or not mpsw_s:
                    raise ValueError(f"En Prueba {r['num']}, complete todos los campos.")
                temp, mpw, ms, mpsw = float(t_s), float(mpw_s), float(ms_s), float(mpsw_s)
                rho_w, k = obtener_propiedades_agua(temp)
                desalojada = ms + mpw - mpsw
                if desalojada <= 0:
                    raise ValueError(f"En Prueba {r['num']}, masa de agua desalojada inválida ({desalojada:.2f}g).")
                gt = ms / desalojada
                g20 = k * gt
                pruebas.append({
                    "num": r["num"], "temp": temp, "rho_w": rho_w, "k": k,
                    "mpw": mpw, "ms": ms, "mpsw": mpsw, "desalojada": desalojada,
                    "gt": gt, "g20": g20
                })

            if not pruebas:
                raise ValueError("Ingrese datos en al menos una prueba picnométrica.")

            prom_gs = sum(p["g20"] for p in pruebas) / len(pruebas)
            prom_gt = sum(p["gt"] for p in pruebas) / len(pruebas)
            prom_temp = sum(p["temp"] for p in pruebas) / len(pruebas)

            self.datos_calculados = {
                "pruebas": pruebas,
                "gs": prom_gs,
                "gt": prom_gt,
                "temp": prom_temp,
            }
            self.calculado = True
            self.controller.geo_state["ensayos"]["gravedad"] = self.datos_calculados
            self.mostrar_resultados()
            messagebox.showinfo("Cálculo Exitoso", f"Gravedad Específica corregida a 20°C:\n\nGs = {prom_gs:.3f}")

        except Exception as e:
            messagebox.showerror("Error en Gravedad Específica", str(e))

    def mostrar_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()

        d = self.datos_calculados
        res_card = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        res_card.pack(fill="x", pady=(4, 10))
        ctk.CTkLabel(res_card, text="GRAVEDAD ESPECÍFICA CORREGIDA (Gs a 20°C):", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(pady=(8, 2))
        ctk.CTkLabel(res_card, text=f"{d['gs']:.3f}", font=ctk.CTkFont(size=26, weight="bold"), text_color=PRIMARY).pack(pady=(0, 4))
        ctk.CTkLabel(res_card, text=f"Promedio a T°={d['temp']:.1f}°C: Gt = {d['gt']:.3f}", font=ctk.CTkFont(size=10, slant="italic"), text_color=NEUTRAL_MUTED).pack(pady=(0, 6))

        # Detalle por prueba
        t_frame = ctk.CTkFrame(self.contenedor_resultados, fg_color=CARD_BG, corner_radius=6, border_width=1, border_color=BORDER_COLOR)
        t_frame.pack(fill="x", pady=4)
        for p in d["pruebas"]:
            f = ctk.CTkFrame(t_frame, fg_color="transparent")
            f.pack(fill="x", padx=10, pady=4)
            ctk.CTkLabel(f, text=f"Prueba {p['num']} (T={p['temp']:.1f}°C, K={p['k']:.5f}):", font=ctk.CTkFont(size=11, weight="bold"), text_color=NEUTRAL_HEADING).pack(side="left")
            ctk.CTkLabel(f, text=f"Gt={p['gt']:.3f}  →  Gs(20°C)={p['g20']:.3f}", font=ctk.CTkFont(size=11, weight="bold"), text_color=ACCENT_GREEN).pack(side="right")

    def cargar_demo(self):
        self.filas_pic[0]["temp"].delete(0, "end"); self.filas_pic[0]["temp"].insert(0, "16.5")
        self.filas_pic[0]["mpw"].delete(0, "end"); self.filas_pic[0]["mpw"].insert(0, "650.00")
        self.filas_pic[0]["ms"].delete(0, "end"); self.filas_pic[0]["ms"].insert(0, "50.00")
        self.filas_pic[0]["mpsw"].delete(0, "end"); self.filas_pic[0]["mpsw"].insert(0, "681.30")

        self.filas_pic[1]["temp"].delete(0, "end"); self.filas_pic[1]["temp"].insert(0, "16.5")
        self.filas_pic[1]["mpw"].delete(0, "end"); self.filas_pic[1]["mpw"].insert(0, "650.00")
        self.filas_pic[1]["ms"].delete(0, "end"); self.filas_pic[1]["ms"].insert(0, "50.00")
        self.filas_pic[1]["mpsw"].delete(0, "end"); self.filas_pic[1]["mpsw"].insert(0, "681.25")
        self.calcular()

    def exportar_pdf(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe Técnico de Gravedad Específica",
            defaultextension=".pdf",
            initialfile=f"Informe_Gravedad_Especifica_{self.controller.datos_proyecto.get('muestra', 'M-01')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return
        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = crear_cabecera_pdf(est, self.titulo, self.codigo_norma)
            elems.append(crear_tabla_metadatos(self.controller.datos_proyecto))
            elems.append(Spacer(1, 10))

            elems.append(Paragraph("REGISTRO DE DETERMINACIONES PICNOMÉTRICAS", est["seccion"]))
            t_data = [["N°", "T° (°C)", "M. Picn.+Agua (g)", "M. Suelo Seco (g)", "M. Picn.+Suelo+Agua (g)", "Agua Desalojada (g)", "Factor K", "Gs (20°C)"]]
            for p in self.datos_calculados["pruebas"]:
                t_data.append([
                    str(p["num"]), f"{p['temp']:.1f}", f"{p['mpw']:.2f}", f"{p['ms']:.2f}",
                    f"{p['mpsw']:.2f}", f"{p['desalojada']:.2f}", f"{p['k']:.5f}", f"{p['g20']:.3f}"
                ])
            t_data.append(["", "", "", "", "", "", "PROMEDIO (Gs):", f"{self.datos_calculados['gs']:.3f}"])

            t = Table(t_data, colWidths=[25, 45, 85, 75, 95, 75, 55, 65])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor(PRIMARY_LIGHT)),
                ("FONTNAME", (-2, -1), (-1, -1), "Helvetica-Bold"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elems.append(t)
            elems.append(Spacer(1, 16))
            elems.append(crear_bloque_firmas(est))

            doc.build(elems)
            if messagebox.askyesno("PDF Generado", f"Informe guardado con éxito:\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))

# -------------------------------------------------------------------
# ENSAYO 04: ANÁLISIS GRANULOMÉTRICO (ASTM D6913 / NTP 339.128)
# -------------------------------------------------------------------
class Granulometria(BaseEnsayo):
    titulo = "04. ANÁLISIS GRANULOMÉTRICO POR TAMIZADO"
    subtitulo = "Distribución de tamaños de partículas y curva granulométrica según ASTM D6913"
    codigo_norma = "ASTM D6913 • NTP 339.128 • MTC E 107"
    clave_ensayo = "granulometria"

    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        scroll_in = ctk.CTkScrollableFrame(self.panel_izquierdo, fg_color="transparent")
        scroll_in.pack(fill="both", expand=True)

        # Control de secado y lavado
        self.form_masas = TablaFormulario(scroll_in, "Control de Masas y Lavado de Finos (Malla N°200)", "⚖")
        self.form_masas.pack(fill="x", pady=(0, 6))
        self.form_masas.agregar_fila("m_total", "Masa seca total antes de lavado (W1)", "g", "2900.0")
        self.form_masas.agregar_fila("m_lavada", "Masa seca retenida en malla 200 (W0)", "g", "2708.0")

        # Tabla de tamices
        self.card_tamices = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.card_tamices.pack(fill="x", pady=4)
        hdr = ctk.CTkFrame(self.card_tamices, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr.pack(fill="x", padx=4, pady=4)
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🔬  Juego de Tamices Estándar ASTM (Masa Retenida)", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        self.filas_tamices = {}
        f_tams = ctk.CTkFrame(self.card_tamices, fg_color="transparent")
        f_tams.pack(fill="x", padx=6, pady=4)
        h_frame = ctk.CTkFrame(f_tams, fg_color=CARD_BG_ALT, height=26)
        h_frame.pack(fill="x", pady=2)
        ctk.CTkLabel(h_frame, text="Tamiz ASTM", font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING, width=110, anchor="w").pack(side="left", padx=4)
        ctk.CTkLabel(h_frame, text="Abertura", font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING, width=100, anchor="w").pack(side="left", padx=4)
        ctk.CTkLabel(h_frame, text="Masa Retenida [g]", font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING, width=140, anchor="w").pack(side="left", padx=4)

        for s in ASTM_SIEVES:
            rf = ctk.CTkFrame(f_tams, fg_color="transparent")
            rf.pack(fill="x", pady=1)
            ctk.CTkLabel(rf, text=s["nombre"], font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY, width=110, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(rf, text=s["desc"], font=ctk.CTkFont(size=10), text_color=NEUTRAL_MUTED, width=100, anchor="w").pack(side="left", padx=4)
            e = ctk.CTkEntry(rf, height=24, width=130, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e.pack(side="left", padx=4)
            self.filas_tamices[s["id"]] = e

        # Botonera
        b_bar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        b_bar.pack(fill="x", pady=8)
        crear_boton(b_bar, "Calcular", self.calcular, color=PRIMARY, hover=PRIMARY_HOVER, icon="⚡").pack(side="left", padx=3, fill="x", expand=True)
        crear_boton(b_bar, "Ejemplo (Demo)", self.cargar_demo, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, icon="🧪").pack(side="left", padx=3, fill="x", expand=True)
        b_bar.winfo_children()[-1].configure(text_color=PRIMARY)
        crear_boton(b_bar, "Limpiar", self.limpiar, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, icon="🗑").pack(side="left", padx=3, fill="x", expand=True)

    def calcular(self):
        try:
            m_tot = float(self.form_masas.get("m_total") or 0.0)
            m_lav = float(self.form_masas.get("m_lavada") or 0.0)
            if m_tot <= 0:
                raise ValueError("La masa seca total debe ser mayor a cero.")
            perdida_lavado = max(0.0, m_tot - m_lav)

            items = []
            acum_pct = 0.0
            pasa_n4 = 100.0
            pasa_n10 = 100.0
            pasa_n40 = 100.0
            pasa_n200 = 100.0

            for s in ASTM_SIEVES:
                sid = s["id"]
                val_str = self.filas_tamices[sid].get().strip()
                ret = float(val_str) if val_str else 0.0
                if sid == "pan":
                    ret += perdida_lavado # el material lavado se suma a la fracción fina pasante

                pct_ret = (ret / m_tot) * 100.0
                acum_pct += pct_ret
                pct_pasa = max(0.0, 100.0 - acum_pct)

                if sid == "n4":
                    pasa_n4 = pct_pasa
                elif sid == "n10":
                    pasa_n10 = pct_pasa
                elif sid == "n40":
                    pasa_n40 = pct_pasa
                elif sid == "n200":
                    pasa_n200 = pct_pasa

                items.append({
                    "id": sid, "nombre": s["nombre"], "abertura": s["abertura"], "desc": s["desc"],
                    "retenido": ret, "porc_parcial": pct_ret, "porc_acumulado": acum_pct, "porc_pasa": pct_pasa
                })

            # Fracciones
            grava = 100.0 - pasa_n4
            arena = pasa_n4 - pasa_n200
            finos = pasa_n200

            # Interpolación D10, D30, D60, D85
            tams_validos = [it for it in items if it["abertura"] > 0]
            # Ordenados de mayor a menor abertura
            tams_validos.sort(key=lambda x: x["abertura"], reverse=True)

            def hallar_D(target):
                for k in range(len(tams_validos) - 1):
                    y0 = tams_validos[k]["porc_pasa"]
                    y1 = tams_validos[k+1]["porc_pasa"]
                    x0 = tams_validos[k]["abertura"]
                    x1 = tams_validos[k+1]["abertura"]
                    if (y0 >= target >= y1) or (y1 >= target >= y0):
                        return interpolar_log(x0, x1, y0, y1, target)
                return None

            d10 = hallar_D(10.0)
            d30 = hallar_D(30.0)
            d60 = hallar_D(60.0)
            d85 = hallar_D(85.0)

            cu = (d60 / d10) if (d60 and d10 and d10 > 0) else None
            cc = ((d30 ** 2) / (d60 * d10)) if (d30 and d60 and d10 and d10 > 0 and d60 > 0) else None

            self.datos_calculados = {
                "m_total": m_tot, "m_lavada": m_lav, "perdida_lavado": perdida_lavado,
                "tamices": items,
                "grava": grava, "arena": arena, "finos": finos,
                "p4": pasa_n4, "p10": pasa_n10, "p40": pasa_n40, "p200": pasa_n200,
                "d10": d10, "d30": d30, "d60": d60, "d85": d85, "cu": cu, "cc": cc
            }
            self.calculado = True
            self.controller.geo_state["ensayos"]["granulometria"] = self.datos_calculados
            self.mostrar_resultados()
            messagebox.showinfo("Cálculo Granulométrico", f"Granulometría completada:\n• Grava: {grava:.1f} %\n• Arena: {arena:.1f} %\n• Finos: {finos:.1f} %")

        except Exception as e:
            messagebox.showerror("Error en Granulometría", str(e))

    def mostrar_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()

        d = self.datos_calculados
        # Resumen de fracciones
        c_frac = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        c_frac.pack(fill="x", pady=(4, 6))
        f_grid = ctk.CTkFrame(c_frac, fg_color="transparent")
        f_grid.pack(fill="x", padx=8, pady=6)
        f_grid.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(f_grid, text="GRAVA (>N°4):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=0)
        ctk.CTkLabel(f_grid, text=f"{d['grava']:.1f} %", font=ctk.CTkFont(size=16, weight="bold"), text_color=PRIMARY).grid(row=1, column=0)

        ctk.CTkLabel(f_grid, text="ARENA (N°4 - N°200):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=1)
        ctk.CTkLabel(f_grid, text=f"{d['arena']:.1f} %", font=ctk.CTkFont(size=16, weight="bold"), text_color=PRIMARY).grid(row=1, column=1)

        ctk.CTkLabel(f_grid, text="FINOS (<N°200):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=2)
        ctk.CTkLabel(f_grid, text=f"{d['finos']:.1f} %", font=ctk.CTkFont(size=16, weight="bold"), text_color=PRIMARY).grid(row=1, column=2)

        # Diámetros y coeficientes
        c_coef = ctk.CTkFrame(self.contenedor_resultados, fg_color=CARD_BG, corner_radius=6, border_width=1, border_color=BORDER_COLOR)
        c_coef.pack(fill="x", pady=4)
        txt_d = f"D10: {d['d10']:.3f} mm   |   D30: {d['d30']:.3f} mm   |   D60: {d['d60']:.3f} mm" if (d['d10'] and d['d30'] and d['d60']) else "Diámetros efectivos D10/D30/D60: Fuera de rango"
        txt_c = f"Cu = {d['cu']:.2f}   |   Cc = {d['cc']:.2f}" if (d['cu'] and d['cc']) else "Cu / Cc: No aplica"
        ctk.CTkLabel(c_coef, text=txt_d, font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING).pack(pady=(4, 2))
        ctk.CTkLabel(c_coef, text=txt_c, font=ctk.CTkFont(size=11, weight="bold"), text_color=ACCENT_GREEN).pack(pady=(0, 4))

        # Gráfico de Curva Granulométrica Matplotlib
        fig = self.generar_figura()
        canvas = FigureCanvasTkAgg(fig, master=self.contenedor_resultados)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, pady=6)

    def generar_figura(self):
        d = self.datos_calculados
        pts = [(it["abertura"], it["porc_pasa"]) for it in d["tamices"] if it["abertura"] > 0]
        pts.sort(key=lambda x: x[0], reverse=True)

        fig, ax = plt.subplots(figsize=(5.5, 3.4), dpi=100)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]

        ax.plot(xs, ys, color=PRIMARY, marker="o", markersize=4, linewidth=1.8, label="Curva Granulométrica")
        ax.set_xscale("log")
        ax.set_xlim(100.0, 0.01) # escala geotécnica invertida
        ax.set_ylim(0, 100)
        ax.set_xlabel("Abertura del Tamiz (mm) [Escala Log]", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_ylabel("% Que Pasa Acumulado", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_title("CURVA GRANULOMÉTRICA (ASTM D6913)", fontsize=9, fontweight="bold", color=PRIMARY)
        ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)

        # Límites geotécnicos N°4 (4.75mm) y N°200 (0.075mm)
        ax.axvline(x=4.75, color=ACCENT_RED, linestyle=":", linewidth=1)
        ax.text(4.75, 95, " N°4 (4.75mm)", fontsize=7, color=ACCENT_RED)
        ax.axvline(x=0.075, color=ACCENT_RED, linestyle=":", linewidth=1)
        ax.text(0.075, 10, " N°200 (0.075mm)", fontsize=7, color=ACCENT_RED)

        fig.tight_layout()
        return fig

    def cargar_demo(self):
        self.form_masas.set("m_total", "2900.0")
        self.form_masas.set("m_lavada", "2708.0")
        demos = {
            '3in': '0', '2in': '0', '1_5in': '185.0', '1in': '210.0', '3_4in': '195.0',
            '1_2in': '240.0', '3_8in': '160.0', '1_4in': '180.0', 'n4': '215.0', 'n10': '250.0',
            'n20': '190.0', 'n30': '175.0', 'n40': '165.0', 'n60': '180.0', 'n100': '160.0',
            'n140': '120.0', 'n200': '75.0', 'pan': '5.0'
        }
        for k, v in demos.items():
            if k in self.filas_tamices:
                self.filas_tamices[k].delete(0, "end")
                self.filas_tamices[k].insert(0, v)
        self.calcular()

    def limpiar(self):
        super().limpiar()
        for e in self.filas_tamices.values():
            e.delete(0, "end")

    def exportar_pdf(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe de Análisis Granulométrico",
            defaultextension=".pdf",
            initialfile=f"Informe_Granulometria_{self.controller.datos_proyecto.get('muestra', 'M-01')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return
        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = crear_cabecera_pdf(est, self.titulo, self.codigo_norma)
            elems.append(crear_tabla_metadatos(self.controller.datos_proyecto))
            elems.append(Spacer(1, 8))

            elems.append(Paragraph("SÍNTESIS GEOTÉCNICA Y PARÁMETROS", est["seccion"]))
            d = self.datos_calculados
            t_data = [
                ["Fracción", "% en Masa", "Parámetro Geotécnico", "Valor"],
                ["Grava (> 4.75 mm)", f"{d['grava']:.1f} %", "D10", f"{d['d10']:.3f} mm" if d['d10'] else "---"],
                ["Arena (4.75 - 0.075 mm)", f"{d['arena']:.1f} %", "D30", f"{d['d30']:.3f} mm" if d['d30'] else "---"],
                ["Finos (< 0.075 mm)", f"{d['finos']:.1f} %", "D60", f"{d['d60']:.3f} mm" if d['d60'] else "---"],
                ["Masa Seca Total (W1)", f"{d['m_total']:.1f} g", "Coeficiente de Uniformidad (Cu)", f"{d['cu']:.2f}" if d['cu'] else "---"],
                ["Pérdida por Lavado", f"{d['perdida_lavado']:.1f} g", "Coeficiente de Curvatura (Cc)", f"{d['cc']:.2f}" if d['cc'] else "---"]
            ]
            t = Table(t_data, colWidths=[140, 100, 160, 95])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("ALIGN", (3, 0), (3, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            elems.append(t)
            elems.append(Spacer(1, 8))

            fig = self.generar_figura()
            img = figura_a_imagen_reportlab(fig, width=440, height=220)
            elems.append(img)
            elems.append(Spacer(1, 10))
            elems.append(crear_bloque_firmas(est))

            doc.build(elems)
            if messagebox.askyesno("PDF Generado", f"Informe guardado con éxito:\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))

# -------------------------------------------------------------------
# ENSAYO 05: LÍMITES DE ATTERBERG (ASTM D4318 / NTP 339.129)
# -------------------------------------------------------------------
class LimitesAtterberg(BaseEnsayo):
    titulo = "05. LÍMITES DE ATTERBERG (LL, LP, IP)"
    subtitulo = "Límite líquido por copa de Casagrande y límite plástico según ASTM D4318"
    codigo_norma = "ASTM D4318 • NTP 339.129 • MTC E 110 / 111"
    clave_ensayo = "atterberg"

    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        scroll_in = ctk.CTkScrollableFrame(self.panel_izquierdo, fg_color="transparent")
        scroll_in.pack(fill="both", expand=True)

        # Suelo No Plástico (NP)
        self.var_np = tk.BooleanVar(value=False)
        f_np = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        f_np.pack(fill="x", pady=(0, 6))
        self.chk_np = ctk.CTkCheckBox(
            f_np,
            text="Material No Plástico (NP) — Sin plasticidad / Suelos arenosos limpios",
            variable=self.var_np,
            command=self.toggle_np,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=ACCENT_RED
        )
        self.chk_np.pack(padx=12, pady=8, anchor="w")

        # Tarjeta Condiciones / Tipo de Muestra
        f_tm = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        f_tm.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(f_tm, text="Tipo de Muestra:", font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_HEADING).pack(side="left", padx=10, pady=6)
        self.txt_tipo_muestra = ctk.CTkEntry(f_tm, height=26, fg_color="#FFFFFF", border_color=BORDER_COLOR)
        self.txt_tipo_muestra.insert(0, "Pasante malla N°40 (ASTM D4318)")
        self.txt_tipo_muestra.pack(side="left", fill="x", expand=True, padx=8, pady=6)

        # Tarjeta Límite Líquido
        self.card_ll = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.card_ll.pack(fill="x", pady=4)
        hdr_ll = ctk.CTkFrame(self.card_ll, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr_ll.pack(fill="x", padx=4, pady=4)
        hdr_ll.pack_propagate(False)
        ctk.CTkLabel(hdr_ll, text="🥣  Límite Líquido (LL) — Copa de Casagrande", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        self.filas_ll = []
        f_tll = ctk.CTkFrame(self.card_ll, fg_color="transparent")
        f_tll.pack(fill="x", padx=6, pady=4)
        headers_ll = ["N°", "Recipiente", "Intervalo", "N° Golpes", "Cáp.+Húmedo [g]", "Cáp.+Seco [g]", "Recipiente (Mc) [g]"]
        cols_wll = [25, 65, 65, 65, 105, 105, 95]
        hf_ll = ctk.CTkFrame(f_tll, fg_color=CARD_BG_ALT, height=26)
        hf_ll.pack(fill="x", pady=2)
        for h, w in zip(headers_ll, cols_wll):
            ctk.CTkLabel(hf_ll, text=h, font=ctk.CTkFont(size=9, weight="bold"), text_color=NEUTRAL_HEADING, width=w).pack(side="left", padx=2)

        intervalos_def = ["25–35", "20–30", "15–25", "10–20"]
        for i in range(1, 5):
            rf = ctk.CTkFrame(f_tll, fg_color="transparent")
            rf.pack(fill="x", pady=1)
            ctk.CTkLabel(rf, text=str(i), font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY, width=25).pack(side="left", padx=2)
            e_id = ctk.CTkEntry(rf, height=24, width=65, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_id.insert(0, f"R-{i}")
            e_id.pack(side="left", padx=2)
            e_inter = ctk.CTkEntry(rf, height=24, width=65, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_inter.insert(0, intervalos_def[i - 1])
            e_inter.pack(side="left", padx=2)
            e_g = ctk.CTkEntry(rf, height=24, width=65, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_g.pack(side="left", padx=2)
            e_mh = ctk.CTkEntry(rf, height=24, width=105, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_mh.pack(side="left", padx=2)
            e_ms = ctk.CTkEntry(rf, height=24, width=105, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_ms.pack(side="left", padx=2)
            e_cap = ctk.CTkEntry(rf, height=24, width=95, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_cap.insert(0, "14.00")
            e_cap.pack(side="left", padx=2)
            self.filas_ll.append({"num": i, "id": e_id, "intervalo": e_inter, "golpes": e_g, "mh": e_mh, "ms": e_ms, "cap": e_cap})

        # Tarjeta Límite Plástico
        self.card_lp = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.card_lp.pack(fill="x", pady=4)
        hdr_lp = ctk.CTkFrame(self.card_lp, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr_lp.pack(fill="x", padx=4, pady=4)
        hdr_lp.pack_propagate(False)
        ctk.CTkLabel(hdr_lp, text="🥢  Límite Plástico (LP) — Cilindros de 3 mm", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        self.filas_lp = []
        f_tlp = ctk.CTkFrame(self.card_lp, fg_color="transparent")
        f_tlp.pack(fill="x", padx=6, pady=4)
        headers_lp = ["N°", "Recipiente", "Cáp.+Húmedo [g]", "Cáp.+Seco [g]", "Recipiente (Mc) [g]"]
        cols_wlp = [25, 80, 130, 130, 110]
        hf_lp = ctk.CTkFrame(f_tlp, fg_color=CARD_BG_ALT, height=26)
        hf_lp.pack(fill="x", pady=2)
        for h, w in zip(headers_lp, cols_wlp):
            ctk.CTkLabel(hf_lp, text=h, font=ctk.CTkFont(size=9, weight="bold"), text_color=NEUTRAL_HEADING, width=w).pack(side="left", padx=2)

        for i in range(1, 3):
            rf = ctk.CTkFrame(f_tlp, fg_color="transparent")
            rf.pack(fill="x", pady=1)
            ctk.CTkLabel(rf, text=str(i), font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY, width=25).pack(side="left", padx=2)
            e_id = ctk.CTkEntry(rf, height=24, width=80, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_id.insert(0, f"P-{i}")
            e_id.pack(side="left", padx=2)
            e_mh = ctk.CTkEntry(rf, height=24, width=130, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_mh.pack(side="left", padx=2)
            e_ms = ctk.CTkEntry(rf, height=24, width=130, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_ms.pack(side="left", padx=2)
            e_cap = ctk.CTkEntry(rf, height=24, width=110, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_cap.insert(0, "14.00")
            e_cap.pack(side="left", padx=2)
            self.filas_lp.append({"num": i, "id": e_id, "mh": e_mh, "ms": e_ms, "cap": e_cap})

        # Botonera
        b_bar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        b_bar.pack(fill="x", pady=8)
        crear_boton(b_bar, "Calcular", self.calcular, color=PRIMARY, hover=PRIMARY_HOVER, icon="⚡").pack(side="left", padx=3, fill="x", expand=True)
        crear_boton(b_bar, "Ejemplo (Demo)", self.cargar_demo, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, icon="🧪").pack(side="left", padx=3, fill="x", expand=True)
        b_bar.winfo_children()[-1].configure(text_color=PRIMARY)
        crear_boton(b_bar, "Limpiar", self.limpiar, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, icon="🗑").pack(side="left", padx=3, fill="x", expand=True)

    def toggle_np(self):
        es_np = self.var_np.get()
        if es_np:
            self.card_ll.pack_forget()
            self.card_lp.pack_forget()
        else:
            self.card_ll.pack(fill="x", pady=4)
            self.card_lp.pack(fill="x", pady=4)

    def calcular(self):
        try:
            if self.var_np.get():
                self.datos_calculados = {
                    "np": True, "ll": None, "lp": None, "ip": None,
                    "m": None, "b": None, "r2": None, "ll_pts": [], "lp_pts": []
                }
                self.calculado = True
                self.controller.geo_state["ensayos"]["atterberg"] = self.datos_calculados
                self.mostrar_resultados()
                messagebox.showinfo("Atterberg", "Suelo registrado como No Plástico (NP).")
                return

            # Procesar Límite Líquido
            ll_pts = []
            for r in self.filas_ll:
                g_s, mh_s, ms_s, cap_s = r["golpes"].get().strip(), r["mh"].get().strip(), r["ms"].get().strip(), r["cap"].get().strip()
                if not g_s and not mh_s and not ms_s:
                    continue
                if not g_s or not mh_s or not ms_s or not cap_s:
                    raise ValueError(f"En fila {r['num']} de LL, complete todos los campos.")
                g, mh, ms, cap = float(g_s), float(mh_s), float(ms_s), float(cap_s)
                if g <= 0 or ms <= cap or mh < ms:
                    raise ValueError(f"Datos inválidos en fila {r['num']} del Límite Líquido.")
                m_seco = ms - cap
                w = ((mh - ms) / m_seco) * 100.0
                id_val = r["id"].get().strip() or f"R-{r['num']}"
                inter_val = r["intervalo"].get().strip()
                ll_pts.append({"num": r["num"], "id": id_val, "intervalo": inter_val, "golpes": g, "w": w, "log_g": math.log10(g)})

            if len(ll_pts) < 2:
                raise ValueError("Se requieren al menos 2 determinaciones de Límite Líquido.")

            # Regresión semilogarítmica: w = m * log10(golpes) + b
            m, b, r2 = regresion_lineal([p["log_g"] for p in ll_pts], [p["w"] for p in ll_pts])
            ll = m * math.log10(25.0) + b

            # Procesar Límite Plástico
            lp_pts = []
            for r in self.filas_lp:
                mh_s, ms_s, cap_s = r["mh"].get().strip(), r["ms"].get().strip(), r["cap"].get().strip()
                if not mh_s and not ms_s:
                    continue
                if not mh_s or not ms_s or not cap_s:
                    raise ValueError(f"En fila {r['num']} de LP, complete todos los campos.")
                mh, ms, cap = float(mh_s), float(ms_s), float(cap_s)
                if ms <= cap or mh < ms:
                    raise ValueError(f"Datos inválidos en fila {r['num']} del Límite Plástico.")
                w = ((mh - ms) / (ms - cap)) * 100.0
                id_val = r["id"].get().strip() or f"P-{r['num']}"
                lp_pts.append({"num": r["num"], "id": id_val, "w": w})

            lp = sum(p["w"] for p in lp_pts) / len(lp_pts) if lp_pts else None
            ip = (ll - lp) if lp is not None else None

            self.datos_calculados = {
                "np": False, "ll": ll, "lp": lp, "ip": ip,
                "m": m, "b": b, "r2": r2, "ll_pts": ll_pts, "lp_pts": lp_pts,
                "tipo_muestra": self.txt_tipo_muestra.get().strip()
            }
            self.calculado = True
            self.controller.geo_state["ensayos"]["atterberg"] = self.datos_calculados
            self.mostrar_resultados()
            messagebox.showinfo("Cálculo de Atterberg", f"Resultados:\n• Límite Líquido (LL): {ll:.1f} %\n• Límite Plástico (LP): {lp:.1f} %\n• Índice de Plasticidad (IP): {ip:.1f} %")

        except Exception as e:
            messagebox.showerror("Error en Atterberg", str(e))

    def mostrar_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()

        d = self.datos_calculados
        if d.get("np"):
            res_card = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
            res_card.pack(fill="x", pady=(4, 10))
            ctk.CTkLabel(res_card, text="MATERIAL NO PLÁSTICO (NP)", font=ctk.CTkFont(size=18, weight="bold"), text_color=ACCENT_RED).pack(pady=16)
            return

        res_card = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        res_card.pack(fill="x", pady=(4, 6))
        f_grid = ctk.CTkFrame(res_card, fg_color="transparent")
        f_grid.pack(fill="x", padx=8, pady=6)
        f_grid.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(f_grid, text="LÍMITE LÍQUIDO (LL):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=0)
        ctk.CTkLabel(f_grid, text=f"{d['ll']:.1f} %", font=ctk.CTkFont(size=18, weight="bold"), text_color=PRIMARY).grid(row=1, column=0)

        ctk.CTkLabel(f_grid, text="LÍMITE PLÁSTICO (LP):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=1)
        ctk.CTkLabel(f_grid, text=f"{d['lp']:.1f} %", font=ctk.CTkFont(size=18, weight="bold"), text_color=PRIMARY).grid(row=1, column=1)

        ctk.CTkLabel(f_grid, text="ÍNDICE PLÁSTICO (IP):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=2)
        ctk.CTkLabel(f_grid, text=f"{d['ip']:.1f} %", font=ctk.CTkFont(size=18, weight="bold"), text_color=ACCENT_GREEN).grid(row=1, column=2)

        # Gráfico Curva de Fluidez Matplotlib
        fig = self.generar_figura()
        canvas = FigureCanvasTkAgg(fig, master=self.contenedor_resultados)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, pady=6)

    def generar_figura(self):
        d = self.datos_calculados
        fig, ax = plt.subplots(figsize=(5.5, 3.2), dpi=100)
        if not d.get("np") and d.get("ll_pts"):
            pts = d["ll_pts"]
            xs = [p["golpes"] for p in pts]
            ys = [p["w"] for p in pts]
            ax.scatter(xs, ys, color=PRIMARY, s=35, zorder=3, label="Puntos Ensayados")

            m, b = d["m"], d["b"]
            line_xs = [10, 20, 25, 30, 45]
            line_ys = [m * math.log10(x) + b for x in line_xs]
            ax.plot(line_xs, line_ys, color=ACCENT_RED, linestyle="-", linewidth=1.5, label=f"Ajuste (R²={d['r2']:.4f})")

            ll = d["ll"]
            ax.scatter([25], [ll], color="#F59E0B", edgecolors="#111827", s=70, zorder=4, label=f"LL (25 golpes) = {ll:.1f}%")
            ax.axvline(x=25, color="#6B7280", linestyle=":", linewidth=1)
            ax.axhline(y=ll, color="#6B7280", linestyle=":", linewidth=1)

        ax.set_xscale("log")
        ax.set_xlim(10, 50)
        ax.set_xlabel("Número de Golpes (Escala Log)", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_ylabel("Contenido de Humedad (%)", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_title("CURVA DE FLUIDEZ (LÍMITE LÍQUIDO)", fontsize=9, fontweight="bold", color=PRIMARY)
        ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)
        ax.legend(fontsize=7, loc="upper right")
        fig.tight_layout()
        return fig

    def cargar_demo(self):
        self.var_np.set(False)
        self.toggle_np()
        self.txt_tipo_muestra.delete(0, "end")
        self.txt_tipo_muestra.insert(0, "Pasante malla N°40 (ASTM D4318)")
        demos_ll = [
            ["R-01", "25–35", 33, 38.95, 32.10],
            ["R-02", "20–30", 27, 40.55, 33.05],
            ["R-03", "15–25", 21, 37.60, 30.75],
            ["R-04", "10–20", 15, 39.10, 31.60]
        ]
        for i, (cid, inter, g, mh, ms) in enumerate(demos_ll):
            self.filas_ll[i]["id"].delete(0, "end"); self.filas_ll[i]["id"].insert(0, cid)
            self.filas_ll[i]["intervalo"].delete(0, "end"); self.filas_ll[i]["intervalo"].insert(0, inter)
            self.filas_ll[i]["golpes"].delete(0, "end"); self.filas_ll[i]["golpes"].insert(0, str(g))
            self.filas_ll[i]["mh"].delete(0, "end"); self.filas_ll[i]["mh"].insert(0, f"{mh:.2f}")
            self.filas_ll[i]["ms"].delete(0, "end"); self.filas_ll[i]["ms"].insert(0, f"{ms:.2f}")
            self.filas_ll[i]["cap"].delete(0, "end"); self.filas_ll[i]["cap"].insert(0, "14.00")

        demos_lp = [
            ["P-01", 24.30, 22.35, 14.10],
            ["P-02", 25.15, 23.05, 14.00]
        ]
        for i, (cid, mh, ms, cap) in enumerate(demos_lp):
            self.filas_lp[i]["id"].delete(0, "end"); self.filas_lp[i]["id"].insert(0, cid)
            self.filas_lp[i]["mh"].delete(0, "end"); self.filas_lp[i]["mh"].insert(0, f"{mh:.2f}")
            self.filas_lp[i]["ms"].delete(0, "end"); self.filas_lp[i]["ms"].insert(0, f"{ms:.2f}")
            self.filas_lp[i]["cap"].delete(0, "end"); self.filas_lp[i]["cap"].insert(0, f"{cap:.2f}")

        self.calcular()

    def exportar_pdf(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe Técnico de Límites de Atterberg",
            defaultextension=".pdf",
            initialfile=f"Informe_Atterberg_{self.controller.datos_proyecto.get('muestra', 'M-01')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return
        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = crear_cabecera_pdf(est, self.titulo, self.codigo_norma)
            elems.append(crear_tabla_metadatos(self.controller.datos_proyecto))
            elems.append(Spacer(1, 10))

            elems.append(Paragraph("SÍNTESIS DE LÍMITES DE CONSISTENCIA", est["seccion"]))
            d = self.datos_calculados
            if d.get("np"):
                elems.append(Paragraph("<b>Material clasificado como No Plástico (NP).</b>", est["celda_bold"]))
            else:
                t_data = [
                    ["Parámetro", "Símbolo", "Valor Obtenido", "Unidad"],
                    ["Límite Líquido (a 25 golpes)", "LL", f"{d['ll']:.1f}", "%"],
                    ["Límite Plástico", "LP", f"{d['lp']:.1f}", "%"],
                    ["Índice de Plasticidad", "IP", f"{d['ip']:.1f}", "%"],
                    ["Coeficiente de Regresión", "R²", f"{d['r2']:.4f}", "---"]
                ]
                t = Table(t_data, colWidths=[180, 80, 120, 100])
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                    ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                elems.append(t)
                elems.append(Spacer(1, 10))

                fig = self.generar_figura()
                img = figura_a_imagen_reportlab(fig, width=440, height=210)
                elems.append(img)

            elems.append(Spacer(1, 12))
            elems.append(crear_bloque_firmas(est))

            doc.build(elems)
            if messagebox.askyesno("PDF Generado", f"Informe guardado con éxito:\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))

# -------------------------------------------------------------------
# ENSAYO 06: CLASIFICACIÓN SUCS Y AASHTO (ASTM D2487 / AASHTO M 145)
# -------------------------------------------------------------------
class ClasificacionSuelos(BaseEnsayo):
    titulo = "06. CLASIFICACIÓN DE SUELOS (SUCS Y AASHTO)"
    subtitulo = "Clasificación geotécnica y carta de plasticidad de Casagrande"
    codigo_norma = "ASTM D2487 • AASHTO M 145"
    clave_ensayo = "clasificacion"

    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        scroll_in = ctk.CTkScrollableFrame(self.panel_izquierdo, fg_color="transparent")
        scroll_in.pack(fill="both", expand=True)

        # Botón de sincronización automática
        f_sync = ctk.CTkFrame(scroll_in, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        f_sync.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(f_sync, text="Asistente de Clasificación:", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=8)
        crear_boton(
            f_sync,
            "Sincronizar desde Granulometría y Atterberg",
            self.sincronizar_desde_ensayos,
            color=PRIMARY,
            hover=PRIMARY_HOVER,
            width=260,
            height=28,
            icon="🔗"
        ).pack(side="right", padx=10, pady=6)

        # Formulario de datos granulométricos
        self.form_gr = TablaFormulario(scroll_in, "Datos Granulométricos (% Que Pasa)", "🔬")
        self.form_gr.pack(fill="x", pady=4)
        self.form_gr.agregar_fila("p4", "Pasa Tamiz N° 4 (4.75 mm)", "%", "100.0")
        self.form_gr.agregar_fila("p10", "Pasa Tamiz N° 10 (2.00 mm)", "%", "99.5")
        self.form_gr.agregar_fila("p40", "Pasa Tamiz N° 40 (0.425 mm)", "%", "96.8")
        self.form_gr.agregar_fila("p200", "Pasa Tamiz N° 200 (0.075 mm)", "%", "78.4")
        self.form_gr.agregar_fila("cu", "Coeficiente de Uniformidad (Cu)", "", "")
        self.form_gr.agregar_fila("cc", "Coeficiente de Curvatura (Cc)", "", "")

        # Formulario de Atterberg
        self.form_att = TablaFormulario(scroll_in, "Límites de Consistencia (Plasticidad)", "🥣")
        self.form_att.pack(fill="x", pady=4)
        self.form_att.agregar_fila("ll", "Límite Líquido (LL)", "%", "39.7")
        self.form_att.agregar_fila("lp", "Límite Plástico (LP)", "%", "23.4")
        self.form_att.agregar_fila("ip", "Índice de Plasticidad (IP)", "%", "16.3")

        # Botonera
        b_bar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        b_bar.pack(fill="x", pady=8)
        crear_boton(b_bar, "Calcular", self.calcular, color=PRIMARY, hover=PRIMARY_HOVER, icon="⚡").pack(side="left", padx=3, fill="x", expand=True)
        crear_boton(b_bar, "Ejemplo (Demo)", self.cargar_demo, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, icon="🧪").pack(side="left", padx=3, fill="x", expand=True)
        b_bar.winfo_children()[-1].configure(text_color=PRIMARY)
        crear_boton(b_bar, "Limpiar", self.limpiar, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, icon="🗑").pack(side="left", padx=3, fill="x", expand=True)

    def sincronizar_desde_ensayos(self):
        g = self.controller.geo_state["ensayos"].get("granulometria", {})
        a = self.controller.geo_state["ensayos"].get("atterberg", {})

        cargados = []
        if g and "p4" in g:
            self.form_gr.set("p4", f"{g['p4']:.1f}")
            self.form_gr.set("p10", f"{g['p10']:.1f}")
            self.form_gr.set("p40", f"{g['p40']:.1f}")
            self.form_gr.set("p200", f"{g['p200']:.1f}")
            if g.get("cu"): self.form_gr.set("cu", f"{g['cu']:.2f}")
            if g.get("cc"): self.form_gr.set("cc", f"{g['cc']:.2f}")
            cargados.append("Granulometría")

        if a and "ll" in a:
            if a.get("np"):
                self.form_att.set("ll", "0.0")
                self.form_att.set("lp", "0.0")
                self.form_att.set("ip", "0.0")
            else:
                self.form_att.set("ll", f"{a['ll']:.1f}")
                self.form_att.set("lp", f"{a['lp']:.1f}")
                self.form_att.set("ip", f"{a['ip']:.1f}")
            cargados.append("Atterberg")

        if cargados:
            messagebox.showinfo("Sincronización Exitosa", f"Datos importados exitosamente desde: {', '.join(cargados)}.")
            self.calcular()
        else:
            messagebox.showwarning("Sin Ensayos Previos", "No se encontraron cálculos en Granulometría o Atterberg. Ingrese los datos manualmente.")

    def calcular(self):
        try:
            p4 = float(self.form_gr.get("p4") or 0.0)
            p10 = float(self.form_gr.get("p10") or 0.0)
            p40 = float(self.form_gr.get("p40") or 0.0)
            p200 = float(self.form_gr.get("p200") or 0.0)
            cu_s = self.form_gr.get("cu")
            cc_s = self.form_gr.get("cc")
            cu = float(cu_s) if cu_s else None
            cc = float(cc_s) if cc_s else None

            ll = float(self.form_att.get("ll") or 0.0)
            lp = float(self.form_att.get("lp") or 0.0)
            ip_s = self.form_att.get("ip")
            ip = float(ip_s) if ip_s else max(0.0, ll - lp)

            res = clasificar_sucs(p4, p10, p40, p200, ll, ip, cu, cc)
            sucs = res["sucs"]
            aashto = res["aashto"]

            self.datos_calculados = {
                "p4": p4, "p10": p10, "p40": p40, "p200": p200, "cu": cu, "cc": cc,
                "ll": ll, "lp": lp, "ip": ip,
                "sucs": sucs, "aashto": aashto, "pasos": res["pasos"]
            }
            self.calculado = True
            self.controller.geo_state["ensayos"]["clasificacion"] = self.datos_calculados
            self.mostrar_resultados()
            messagebox.showinfo("Clasificación Geotécnica", f"Resultados:\n• SUCS: {sucs['simbolo']} ({sucs['desc']})\n• AASHTO: {aashto['texto']}")

        except Exception as e:
            messagebox.showerror("Error en Clasificación", str(e))

    def mostrar_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()

        d = self.datos_calculados
        # Banner SUCS
        b_sucs = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        b_sucs.pack(fill="x", pady=(4, 4))
        ctk.CTkLabel(b_sucs, text="CLASIFICACIÓN SUCS (ASTM D2487):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).pack(pady=(6, 1))
        ctk.CTkLabel(b_sucs, text=d['sucs']['simbolo'], font=ctk.CTkFont(size=22, weight="bold"), text_color=PRIMARY).pack(pady=(0, 1))
        ctk.CTkLabel(b_sucs, text=d['sucs']['desc'], font=ctk.CTkFont(size=11, weight="bold"), text_color=NEUTRAL_BODY).pack(pady=(0, 6))

        # Banner AASHTO
        b_aash = ctk.CTkFrame(self.contenedor_resultados, fg_color=CARD_BG, corner_radius=6, border_width=1, border_color=BORDER_COLOR)
        b_aash.pack(fill="x", pady=3)
        f_ag = ctk.CTkFrame(b_aash, fg_color="transparent")
        f_ag.pack(fill="x", padx=10, pady=6)
        ctk.CTkLabel(f_ag, text="CLASIFICACIÓN AASHTO (M 145):", font=ctk.CTkFont(size=10, weight="bold"), text_color=NEUTRAL_MUTED).pack(side="left")
        ctk.CTkLabel(f_ag, text=f"{d['aashto']['texto']}  (IG = {d['aashto']['ig']})", font=ctk.CTkFont(size=13, weight="bold"), text_color=ACCENT_GREEN).pack(side="right")

        # Gráfico Carta de Casagrande
        fig = self.generar_figura()
        canvas = FigureCanvasTkAgg(fig, master=self.contenedor_resultados)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, pady=6)

    def generar_figura(self):
        d = self.datos_calculados
        fig, ax = plt.subplots(figsize=(5.5, 3.4), dpi=100)

        # Regiones coloreadas idénticas a la web
        # MH / OH
        poly_mh = patches.Polygon([[50, 0], [100, 0], [100, 0.73 * (100 - 20)], [50, 21.9]], closed=True, facecolor="#F4A582", alpha=0.85, label="MH / OH")
        # CH
        poly_ch = patches.Polygon([[50, 21.9], [100, 0.73 * (100 - 20)], [100, 0.9 * (100 - 8)], [50, 37.8]], closed=True, facecolor="#7CA1CC", alpha=0.85, label="CH")
        # CL
        poly_cl = patches.Polygon([[15.78, 7], [29.59, 7], [50, 21.9], [50, 37.8]], closed=True, facecolor="#A6D0D6", alpha=0.85, label="CL")
        # ML / OL
        poly_ml = patches.Polygon([[8, 0], [12.44, 4], [25.48, 4], [50, 21.9], [50, 0]], closed=True, facecolor="#FCD29F", alpha=0.85, label="ML / OL")
        # CL-ML
        poly_clml = patches.Polygon([[12.44, 4], [15.78, 7], [29.59, 7], [25.48, 4]], closed=True, facecolor="#C5D3E8", hatch="//", alpha=0.9, label="CL-ML")

        for p in [poly_mh, poly_ch, poly_cl, poly_ml, poly_clml]:
            ax.add_patch(p)

        # Línea A e Línea U
        xs_a = [20, 100]
        ys_a = [0, 0.73 * (100 - 20)]
        ax.plot(xs_a, ys_a, color="#111827", linestyle="-", linewidth=1.2, label="Línea A: IP = 0.73(LL-20)")

        xs_u = [8, 100]
        ys_u = [0, 0.9 * (100 - 8)]
        ax.plot(xs_u, ys_u, color="#6B7280", linestyle="--", linewidth=1, label="Línea U: IP = 0.9(LL-8)")

        ax.axvline(x=50, color="#374151", linestyle=":", linewidth=1)

        # Punto de ensayo
        ll = d["ll"]
        ip = d["ip"]
        ax.scatter([ll], [ip], color="#FBBF24", edgecolors="#111827", s=90, zorder=5, label=f"Muestra (LL={ll:.1f}, IP={ip:.1f})")

        ax.set_xlim(0, 100)
        ax.set_ylim(0, 60)
        ax.set_xlabel("Límite Líquido, LL (%)", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_ylabel("Índice de Plasticidad, IP (%)", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_title("CARTA DE PLASTICIDAD DE CASAGRANDE (SUCS)", fontsize=9, fontweight="bold", color=PRIMARY)
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(fontsize=6.5, loc="upper left", framealpha=0.9)

        fig.tight_layout()
        return fig

    def cargar_demo(self):
        self.form_gr.set("p4", "100.0")
        self.form_gr.set("p10", "99.5")
        self.form_gr.set("p40", "96.8")
        self.form_gr.set("p200", "78.4")
        self.form_att.set("ll", "39.7")
        self.form_att.set("lp", "23.4")
        self.form_att.set("ip", "16.3")
        self.calcular()

    def exportar_pdf(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe de Clasificación Geotécnica",
            defaultextension=".pdf",
            initialfile=f"Informe_Clasificacion_{self.controller.datos_proyecto.get('muestra', 'M-01')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return
        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = crear_cabecera_pdf(est, self.titulo, self.codigo_norma)
            elems.append(crear_tabla_metadatos(self.controller.datos_proyecto))
            elems.append(Spacer(1, 10))

            elems.append(Paragraph("RESULTADO OFICIAL DE CLASIFICACIÓN GEOTÉCNICA", est["seccion"]))
            d = self.datos_calculados
            t_data = [
                ["Sistema de Clasificación", "Símbolo / Grupo", "Descripción del Suelo", "Norma"],
                ["SUCS (ASTM D2487)", d['sucs']['simbolo'], d['sucs']['desc'], "ASTM D2487 / NTP 339.134"],
                ["AASHTO (M 145)", d['aashto']['texto'], f"Grupo {d['aashto']['grupo']} con Índice de Grupo {d['aashto']['ig']}", "AASHTO M 145 / MTC E 101"]
            ]
            t = Table(t_data, colWidths=[130, 95, 175, 100])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            elems.append(t)
            elems.append(Spacer(1, 10))

            fig = self.generar_figura()
            img = figura_a_imagen_reportlab(fig, width=440, height=220)
            elems.append(img)
            elems.append(Spacer(1, 12))
            elems.append(crear_bloque_firmas(est))

            doc.build(elems)
            if messagebox.askyesno("PDF Generado", f"Informe guardado con éxito:\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))

# -------------------------------------------------------------------
# ENSAYO 07: COMPACTACIÓN PROCTOR (ASTM D698 / ASTM D1557)
# -------------------------------------------------------------------
class CompactacionProctor(BaseEnsayo):
    titulo = "07. COMPACTACIÓN PROCTOR"
    subtitulo = "Máxima densidad seca (MDS) y óptimo contenido de humedad (OCH) según ASTM D698 / D1557"
    codigo_norma = "ASTM D698 • ASTM D1557 • NTP 339.141 / 142"
    clave_ensayo = "proctor"

    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        scroll_in = ctk.CTkScrollableFrame(self.panel_izquierdo, fg_color="transparent")
        scroll_in.pack(fill="both", expand=True)

        # Datos del molde y equipo
        self.form_molde = TablaFormulario(scroll_in, "Datos del Molde y Suelo", "🥫")
        self.form_molde.pack(fill="x", pady=(0, 6))
        self.form_molde.agregar_fila("vol", "Volumen del molde (V)", "cm³", "944.0")
        self.form_molde.agregar_fila("peso_molde", "Peso del molde vacío", "g", "4178.0")
        self.form_molde.agregar_fila("gs", "Gravedad Específica de sólidos (Gs)", "", "2.650")

        # Tabla de puntos de ensayo
        self.card_pts = ctk.CTkFrame(scroll_in, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        self.card_pts.pack(fill="x", pady=4)
        hdr = ctk.CTkFrame(self.card_pts, fg_color=PRIMARY_LIGHT, corner_radius=6, height=32)
        hdr.pack(fill="x", padx=4, pady=4)
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="📈  Puntos de Ensayo (Compactación)", font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY).pack(side="left", padx=10, pady=4)

        self.filas_pro = []
        f_tp = ctk.CTkFrame(self.card_pts, fg_color="transparent")
        f_tp.pack(fill="x", padx=6, pady=4)
        headers = ["Punto", "Molde+Suelo (g)", "Tarro (g)", "Tarro+Húm. (g)", "Tarro+Seco (g)"]
        cols_w = [40, 115, 95, 115, 115]
        hf = ctk.CTkFrame(f_tp, fg_color=CARD_BG_ALT, height=26)
        hf.pack(fill="x", pady=2)
        for h, w in zip(headers, cols_w):
            ctk.CTkLabel(hf, text=h, font=ctk.CTkFont(size=9, weight="bold"), text_color=NEUTRAL_HEADING, width=w).pack(side="left", padx=2)

        for i in range(1, 6):
            rf = ctk.CTkFrame(f_tp, fg_color="transparent")
            rf.pack(fill="x", pady=1)
            ctk.CTkLabel(rf, text=f"P-{i}", font=ctk.CTkFont(size=10, weight="bold"), text_color=PRIMARY, width=40).pack(side="left", padx=2)
            e_msh = ctk.CTkEntry(rf, height=24, width=115, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_msh.pack(side="left", padx=2)
            e_tarro = ctk.CTkEntry(rf, height=24, width=95, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_tarro.insert(0, "30.0")
            e_tarro.pack(side="left", padx=2)
            e_tsh = ctk.CTkEntry(rf, height=24, width=115, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_tsh.pack(side="left", padx=2)
            e_tss = ctk.CTkEntry(rf, height=24, width=115, fg_color="#FFFFFF", border_color=BORDER_COLOR)
            e_tss.pack(side="left", padx=2)
            self.filas_pro.append({"num": i, "msh": e_msh, "tarro": e_tarro, "tsh": e_tsh, "tss": e_tss})

        # Botonera
        b_bar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        b_bar.pack(fill="x", pady=8)
        crear_boton(b_bar, "Calcular", self.calcular, color=PRIMARY, hover=PRIMARY_HOVER, icon="⚡").pack(side="left", padx=3, fill="x", expand=True)
        crear_boton(b_bar, "Ejemplo (Demo)", self.cargar_demo, color=PRIMARY_LIGHT, hover=PRIMARY_BORDER, icon="🧪").pack(side="left", padx=3, fill="x", expand=True)
        b_bar.winfo_children()[-1].configure(text_color=PRIMARY)
        crear_boton(b_bar, "Limpiar", self.limpiar, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, icon="🗑").pack(side="left", padx=3, fill="x", expand=True)

    def calcular(self):
        try:
            vol = float(self.form_molde.get("vol") or 944.0)
            p_molde = float(self.form_molde.get("peso_molde") or 4178.0)
            gs_s = self.form_molde.get("gs")
            gs = float(gs_s) if gs_s else 2.650

            puntos = []
            for r in self.filas_pro:
                msh_s, tarro_s, tsh_s, tss_s = r["msh"].get().strip(), r["tarro"].get().strip(), r["tsh"].get().strip(), r["tss"].get().strip()
                if not msh_s and not tsh_s and not tss_s:
                    continue
                if not msh_s or not tarro_s or not tsh_s or not tss_s:
                    raise ValueError(f"En Punto {r['num']}, complete todas las pesadas.")
                msh, tarro, tsh, tss = float(msh_s), float(tarro_s), float(tsh_s), float(tss_s)
                if msh <= p_molde or tss <= tarro or tsh < tss:
                    raise ValueError(f"Datos incoherentes en Punto {r['num']}.")

                m_suelo = msh - p_molde
                m_seco = tss - tarro
                w = ((tsh - tss) / m_seco) * 100.0
                rho_h = m_suelo / vol
                rho_d = rho_h / (1.0 + w / 100.0)

                puntos.append({"num": r["num"], "msuelo": m_suelo, "rho_h": rho_h, "w": w, "rho_d": rho_d})

            if len(puntos) < 3:
                raise ValueError("Se requieren al menos 3 puntos válidos para ajustar la curva Proctor.")

            # Ajuste cuadrático: rho_d = a*w^2 + b*w + c
            fit = regresion_parabolica([p["w"] for p in puntos], [p["rho_d"] for p in puntos])
            if not fit or fit[0] >= 0:
                raise ValueError("Los datos no forman una parábola con máximo (cóncava hacia abajo). Verifique la progresión de humedades y densidades.")

            a, b, c, r2 = fit
            och = -b / (2.0 * a)
            mds = a * (och ** 2) + b * och + c
            mds95 = 0.95 * mds
            gamma_kn = mds * 9.80665

            self.datos_calculados = {
                "vol": vol, "peso_molde": p_molde, "gs": gs,
                "puntos": puntos,
                "a": a, "b": b, "c": c, "r2": r2,
                "och": och, "mds": mds, "mds95": mds95, "gamma_kn_m3": gamma_kn
            }
            self.calculado = True
            self.controller.geo_state["ensayos"]["proctor"] = self.datos_calculados
            self.mostrar_resultados()
            messagebox.showinfo("Cálculo Proctor", f"Resultados de Compactación:\n• Máxima Densidad Seca (MDS): {mds:.3f} g/cm³\n• Óptimo Contenido de Humedad (OCH): {och:.2f} %\n• Peso volumétrico seco: {gamma_kn:.2f} kN/m³")

        except Exception as e:
            messagebox.showerror("Error en Proctor", str(e))

    def mostrar_resultados(self):
        for w in self.contenedor_resultados.winfo_children():
            w.destroy()

        d = self.datos_calculados
        res_card = ctk.CTkFrame(self.contenedor_resultados, fg_color=PRIMARY_LIGHT, corner_radius=8, border_width=1, border_color=PRIMARY_BORDER)
        res_card.pack(fill="x", pady=(4, 6))
        f_grid = ctk.CTkFrame(res_card, fg_color="transparent")
        f_grid.pack(fill="x", padx=8, pady=6)
        f_grid.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(f_grid, text="MÁXIMA DENSIDAD SECA (MDS):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=0)
        ctk.CTkLabel(f_grid, text=f"{d['mds']:.3f} g/cm³", font=ctk.CTkFont(size=18, weight="bold"), text_color=PRIMARY).grid(row=1, column=0)

        ctk.CTkLabel(f_grid, text="ÓPTIMO CONTENIDO DE HUMEDAD (OCH):", font=ctk.CTkFont(size=9, weight="bold"), text_color=PRIMARY).grid(row=0, column=1)
        ctk.CTkLabel(f_grid, text=f"{d['och']:.2f} %", font=ctk.CTkFont(size=18, weight="bold"), text_color=PRIMARY).grid(row=1, column=1)

        ctk.CTkLabel(f_grid, text=f"95% de MDS: {d['mds95']:.3f} g/cm³   |   γd = {d['gamma_kn_m3']:.2f} kN/m³", font=ctk.CTkFont(size=10, weight="bold"), text_color=ACCENT_GREEN).grid(row=2, column=0, columnspan=2, pady=(4, 2))

        # Gráfico Curva de Compactación Matplotlib
        fig = self.generar_figura()
        canvas = FigureCanvasTkAgg(fig, master=self.contenedor_resultados)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, pady=6)

    def generar_figura(self):
        d = self.datos_calculados
        fig, ax = plt.subplots(figsize=(5.5, 3.2), dpi=100)

        pts = d["puntos"]
        xs = [p["w"] for p in pts]
        ys = [p["rho_d"] for p in pts]
        ax.scatter(xs, ys, color=PRIMARY, s=40, zorder=3, label="Puntos Ensayados")

        # Parábola suave
        a, b, c = d["a"], d["b"], d["c"]
        min_w = min(xs) - 1.5
        max_w = max(xs) + 1.5
        w_curve = [min_w + (max_w - min_w) * (i / 100.0) for i in range(101)]
        rho_curve = [a * (w ** 2) + b * w + c for w in w_curve]
        ax.plot(w_curve, rho_curve, color=PRIMARY, linewidth=1.8, label=f"Parábola (R²={d['r2']:.4f})")

        # Punto óptimo
        och, mds, mds95 = d["och"], d["mds"], d["mds95"]
        ax.scatter([och], [mds], color="#EF4444", marker="*", s=140, zorder=5, label=f"Óptimo ({och:.1f}%, {mds:.3f})")
        ax.axvline(x=och, color="#EF4444", linestyle=":", linewidth=1)
        ax.axhline(y=mds, color="#EF4444", linestyle=":", linewidth=1)
        ax.axhline(y=mds95, color=ACCENT_GREEN, linestyle="--", linewidth=1, label=f"95% MDS ({mds95:.3f})")

        # Curva de Saturación al 100% (ZAV)
        gs = d.get("gs") or 2.650
        zav_w = [min_w + (max_w - min_w) * (i / 50.0) for i in range(51)]
        zav_rho = [(gs * 1.0) / (1.0 + (w / 100.0) * gs) for w in zav_w]
        ax.plot(zav_w, zav_rho, color="#6B7280", linestyle="-.", linewidth=1, label=f"Saturación 100% (Gs={gs:.3f})")

        ax.set_xlabel("Contenido de Humedad, w (%)", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_ylabel("Densidad Seca, ρd (g/cm³)", fontsize=8, fontweight="bold", color=NEUTRAL_HEADING)
        ax.set_title("CURVA DE COMPACTACIÓN PROCTOR (ASTM D698 / D1557)", fontsize=9, fontweight="bold", color=PRIMARY)
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.legend(fontsize=6.5, loc="lower left", framealpha=0.9)

        fig.tight_layout()
        return fig

    def cargar_demo(self):
        self.form_molde.set("vol", "944.0")
        self.form_molde.set("peso_molde", "4178.0")
        self.form_molde.set("gs", "2.650")
        demos = [
            [5992.8, 30.0, 138.0, 130.0],
            [6109.4, 30.0, 140.0, 130.0],
            [6186.8, 30.0, 142.0, 130.0],
            [6190.5, 30.0, 144.0, 130.0],
            [6149.1, 30.0, 146.0, 130.0]
        ]
        for i, (msh, tarro, tsh, tss) in enumerate(demos):
            self.filas_pro[i]["msh"].delete(0, "end"); self.filas_pro[i]["msh"].insert(0, f"{msh:.1f}")
            self.filas_pro[i]["tarro"].delete(0, "end"); self.filas_pro[i]["tarro"].insert(0, f"{tarro:.1f}")
            self.filas_pro[i]["tsh"].delete(0, "end"); self.filas_pro[i]["tsh"].insert(0, f"{tsh:.1f}")
            self.filas_pro[i]["tss"].delete(0, "end"); self.filas_pro[i]["tss"].insert(0, f"{tss:.1f}")
        self.calcular()

    def exportar_pdf(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe Técnico de Compactación Proctor",
            defaultextension=".pdf",
            initialfile=f"Informe_Proctor_{self.controller.datos_proyecto.get('muestra', 'M-01')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return
        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = crear_cabecera_pdf(est, self.titulo, self.codigo_norma)
            elems.append(crear_tabla_metadatos(self.controller.datos_proyecto))
            elems.append(Spacer(1, 10))

            elems.append(Paragraph("SÍNTESIS DE COMPACTACIÓN PROCTOR", est["seccion"]))
            d = self.datos_calculados
            t_data = [
                ["Parámetro de Compactación", "Símbolo", "Valor Obtenido", "Unidad"],
                ["Máxima Densidad Seca", "MDS", f"{d['mds']:.3f}", "g/cm³"],
                ["Óptimo Contenido de Humedad", "OCH", f"{d['och']:.2f}", "%"],
                ["95% de la Máxima Densidad Seca", "95% MDS", f"{d['mds95']:.3f}", "g/cm³"],
                ["Peso Volumétrico Seco Máximo", "γd,max", f"{d['gamma_kn_m3']:.2f}", "kN/m³"],
                ["Gravedad Específica asumida", "Gs", f"{d['gs']:.3f}", "---"]
            ]
            t = Table(t_data, colWidths=[180, 80, 120, 100])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            elems.append(t)
            elems.append(Spacer(1, 10))

            fig = self.generar_figura()
            img = figura_a_imagen_reportlab(fig, width=440, height=210)
            elems.append(img)
            elems.append(Spacer(1, 12))
            elems.append(crear_bloque_firmas(est))

            doc.build(elems)
            if messagebox.askyesno("PDF Generado", f"Informe guardado con éxito:\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))

# -------------------------------------------------------------------
# PANEL PRINCIPAL / DASHBOARD (PORTADA CON LOS 7 ENSAYOS)
# -------------------------------------------------------------------
class MenuPrincipal(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=FONDO)
        self.controller = controller

        # Banner institucional formal
        Cabecera(
            self,
            "LABORATORIO DE MECÁNICA DE SUELOS • ING. GEOLÓGICA FIGMM",
            "Sistema profesional de cálculo geotécnico y emisión de informes técnicos de laboratorio"
        ).pack(fill="x", padx=20, pady=(14, 8))

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Cuadrícula de los 7 Ensayos
        grid_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        grid_frame.pack(fill="x", pady=4)
        grid_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.ensayos_info = [
            ("01", "Contenido de Humedad", "ASTM D2216 • NTP 339.127", "ContenidoHumedad", "humedad"),
            ("02", "Peso Volumétrico", "NTP 339.139 • ASTM D7263", "PesoVolumetrico", "volumetrico"),
            ("03", "Gravedad Específica (Gs)", "ASTM D854 • NTP 339.131", "GravedadEspecifica", "gravedad"),
            ("04", "Granulometría por Tamizado", "ASTM D6913 • NTP 339.128", "Granulometria", "granulometria"),
            ("05", "Límites de Atterberg", "ASTM D4318 • NTP 339.129", "LimitesAtterberg", "atterberg"),
            ("06", "Clasificación SUCS y AASHTO", "ASTM D2487 • AASHTO M 145", "ClasificacionSuelos", "clasificacion"),
            ("07", "Compactación Proctor", "ASTM D698 • ASTM D1557", "CompactacionProctor", "proctor"),
        ]

        self.chips_estado = {}

        for idx, (num, titulo, norma, destino, clave) in enumerate(self.ensayos_info):
            r = idx // 3
            c = idx % 3

            card = ctk.CTkFrame(grid_frame, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
            card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

            # Encabezado tarjeta
            h_top = ctk.CTkFrame(card, fg_color="transparent")
            h_top.pack(fill="x", padx=10, pady=(10, 4))

            # Número distintivo
            num_lbl = ctk.CTkLabel(
                h_top,
                text=num,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=PRIMARY,
                fg_color=PRIMARY_LIGHT,
                corner_radius=4,
                width=32,
                height=32
            )
            num_lbl.pack(side="left")

            # Chip de estado
            chip = ctk.CTkLabel(
                h_top,
                text="Pendiente",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=NEUTRAL_MUTED,
                fg_color=CARD_BG_ALT,
                corner_radius=4,
                width=75,
                height=22
            )
            chip.pack(side="right")
            self.chips_estado[clave] = chip

            # Título y norma
            ctk.CTkLabel(
                card,
                text=titulo,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=NEUTRAL_HEADING,
                anchor="w",
                justify="left"
            ).pack(fill="x", padx=12, pady=(4, 1))

            ctk.CTkLabel(
                card,
                text=norma,
                font=ctk.CTkFont(size=10),
                text_color=NEUTRAL_MUTED,
                anchor="w"
            ).pack(fill="x", padx=12, pady=(0, 10))

            # Botón de ingreso directo
            crear_boton(
                card,
                "Ingresar Datos / Revisar →",
                lambda d=destino: controller.mostrar(d),
                color=PRIMARY_LIGHT,
                hover=PRIMARY_BORDER,
                width=200,
                height=30
            ).pack(fill="x", padx=10, pady=(0, 10))
            card.winfo_children()[-1].configure(text_color=PRIMARY)

        # Barra inferior de consolidación general
        b_cons = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        b_cons.pack(fill="x", padx=20, pady=(4, 10))

        ctk.CTkLabel(
            b_cons,
            text="📑  Consolidación de Informes y Resumen Ejecutivo",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=PRIMARY
        ).pack(side="left", padx=16, pady=10)

        crear_boton(
            b_cons,
            "Resumen General de Resultados",
            self.abrir_resumen,
            color=PRIMARY_LIGHT,
            hover=PRIMARY_BORDER,
            width=210,
            height=32,
            icon="📋"
        ).pack(side="right", padx=(4, 12), pady=8)
        b_cons.winfo_children()[-1].configure(text_color=PRIMARY)

        crear_boton(
            b_cons,
            "Exportar Informe Consolidado (PDF)",
            self.controller.exportar_informe_consolidado,
            color=ACCENT_GREEN,
            hover=ACCENT_GREEN_HOVER,
            width=250,
            height=32,
            icon="📄"
        ).pack(side="right", padx=4, pady=8)

    def actualizar_estados(self):
        for num, tit, norma, dest, clave in self.ensayos_info:
            frame = self.controller.frames.get(dest)
            ok = bool(frame and frame.calculado)
            chip = self.chips_estado.get(clave)
            if chip:
                if ok:
                    chip.configure(text="Calculado", text_color=ACCENT_GREEN, fg_color=ACCENT_GREEN_LIGHT)
                else:
                    chip.configure(text="Pendiente", text_color=NEUTRAL_MUTED, fg_color=CARD_BG_ALT)

    def abrir_resumen(self):
        ResumenGeneralDialog(self, self.controller)

class ResumenGeneralDialog(ctk.CTkToplevel):
    """Ventana modal de síntesis de propiedades geotécnicas."""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.title("Resumen General de Resultados Geotécnicos")
        self.geometry("740x580")
        self.transient(parent.winfo_toplevel())
        self.configure(fg_color=FONDO)

        Cabecera(self, "SÍNTESIS GEOTÉCNICA DEL SUELO", "Resultados consolidados de todos los ensayos de laboratorio").pack(fill="x", padx=16, pady=(16, 8))

        scroll = ctk.CTkScrollableFrame(self, fg_color=CARD_BG, corner_radius=8, border_width=1, border_color=BORDER_COLOR)
        scroll.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        # Construir tabla
        st = controller.geo_state["ensayos"]
        hum = st.get("humedad", {})
        vol = st.get("volumetrico", {})
        gs = st.get("gravedad", {})
        gran = st.get("granulometria", {})
        att = st.get("atterberg", {})
        cls = st.get("clasificacion", {})
        pro = st.get("proctor", {})

        filas = [
            ("Contenido de humedad (w)", f"{hum['promedio']:.1f} %" if hum.get('promedio') else "Pendiente", "01. Humedad"),
            ("Densidad natural húmeda (ρ)", f"{vol['rho_humeda']:.3f} g/cm³" if vol.get('rho_humeda') else "Pendiente", "02. Peso Volumétrico"),
            ("Peso volumétrico húmedo (γ)", f"{vol['gamma_kn_m3']:.2f} kN/m³" if vol.get('gamma_kn_m3') else "Pendiente", "02. Peso Volumétrico"),
            ("Densidad seca (ρd)", f"{vol['rho_seca']:.3f} g/cm³" if vol.get('rho_seca') else "---", "02. Peso Volumétrico"),
            ("Peso volumétrico seco (γd)", f"{vol['gamma_seca']:.2f} kN/m³" if vol.get('gamma_seca') else "---", "02. Peso Volumétrico"),
            ("Gravedad específica (Gs)", f"{gs['gs']:.3f}" if gs.get('gs') else "Pendiente", "03. Gravedad Específica"),
        ]

        # Relaciones de fases estimadas
        val_gs = gs.get("gs")
        val_rhod = vol.get("rho_seca")
        val_w = hum.get("promedio")
        if val_gs and val_rhod and val_rhod > 0:
            e_rel = (val_gs * 1.0 / val_rhod) - 1.0
            if e_rel > 0:
                n_poro = (e_rel / (1.0 + e_rel)) * 100.0
                filas.append(("Relación de vacíos estimada (e)", f"{e_rel:.3f}", "Fases (Gs y ρd)"))
                filas.append(("Porosidad estimada (n)", f"{n_poro:.1f} %", "Fases (Gs y ρd)"))
                if val_w:
                    sr = (val_w * val_gs) / e_rel
                    filas.append(("Grado de saturación (Sr)", f"{sr:.1f} %", "Fases (w, Gs y e)"))

        filas.extend([
            ("Fracción Grava / Arena / Finos", f"{gran['grava']:.1f}% / {gran['arena']:.1f}% / {gran['finos']:.1f}%" if gran.get('grava') is not None else "Pendiente", "04. Granulometría"),
            ("Coeficientes Cu / Cc", f"Cu={gran['cu']:.2f} / Cc={gran['cc']:.2f}" if gran.get('cu') else "---", "04. Granulometría"),
            ("Límites LL / LP / IP", f"LL={att['ll']:.1f}% / LP={att['lp']:.1f}% / IP={att['ip']:.1f}%" if att.get('ll') is not None else ("No Plástico (NP)" if att.get('np') else "Pendiente"), "05. Atterberg"),
            ("Clasificación SUCS", f"{cls['sucs']['simbolo']} ({cls['sucs']['desc']})" if cls.get('sucs') else "Pendiente", "06. Clasificación"),
            ("Clasificación AASHTO", f"{cls['aashto']['texto']}" if cls.get('aashto') else "Pendiente", "06. Clasificación"),
            ("Proctor: MDS / OCH", f"MDS={pro['mds']:.3f} g/cm³ / OCH={pro['och']:.2f}%" if pro.get('mds') else "Pendiente", "07. Proctor"),
        ])

        # Renderizar filas
        for i, (param, val, origen) in enumerate(filas):
            f = ctk.CTkFrame(scroll, fg_color="#FFFFFF" if i % 2 == 0 else CARD_BG_ALT)
            f.pack(fill="x", pady=1)
            ctk.CTkLabel(f, text=param, font=ctk.CTkFont(size=11, weight="bold"), text_color=NEUTRAL_HEADING, width=280, anchor="w").pack(side="left", padx=10, pady=5)
            ctk.CTkLabel(f, text=val, font=ctk.CTkFont(size=11, weight="bold"), text_color=PRIMARY if "Pendiente" not in val else NEUTRAL_MUTED, width=250, anchor="w").pack(side="left", padx=6)
            ctk.CTkLabel(f, text=origen, font=ctk.CTkFont(size=10, slant="italic"), text_color=NEUTRAL_MUTED, anchor="e").pack(side="right", padx=10)

        btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        btn_bar.pack(fill="x", padx=16, pady=(0, 16))
        crear_boton(btn_bar, "Cerrar", self.destroy, color=NEUTRAL_MUTED, hover=NEUTRAL_BODY, width=120).pack(side="right")

# -------------------------------------------------------------------
# APLICACIÓN PRINCIPAL (CONTROLLER)
# -------------------------------------------------------------------
class SoftwareMecanicaSuelos(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("GeoLab - Sistema de Mecánica de Suelos (FIGMM / UNI)")
        self.geometry("1300x800")
        self.minsize(1120, 680)
        self.configure(fg_color=FONDO)

        # Datos globales de proyecto
        self.datos_proyecto = DEFAULT_PROYECTO.copy()

        # Estado global de ensayos GeoState idéntico a app.js
        self.geo_state = {
            "proyecto": self.datos_proyecto,
            "ensayos": {
                "humedad": {},
                "volumetrico": {},
                "gravedad": {},
                "granulometria": {},
                "atterberg": {},
                "clasificacion": {},
                "proctor": {}
            }
        }

        # Cinta superior de datos de proyecto
        self.barra_proyecto = BarraProyecto(self, self)
        self.barra_proyecto.pack(fill="x")

        # Contenedor para alternar vistas
        self.contenedor = ctk.CTkFrame(self, fg_color=FONDO)
        self.contenedor.pack(fill="both", expand=True)
        self.contenedor.grid_rowconfigure(0, weight=1)
        self.contenedor.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for Clase in (
            MenuPrincipal,
            ContenidoHumedad,
            PesoVolumetrico,
            GravedadEspecifica,
            Granulometria,
            LimitesAtterberg,
            ClasificacionSuelos,
            CompactacionProctor
        ):
            frame = Clase(self.contenedor, self)
            self.frames[Clase.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.mostrar("MenuPrincipal")

    def mostrar(self, nombre):
        frame = self.frames.get(nombre)
        if frame:
            if nombre == "MenuPrincipal":
                frame.actualizar_estados()
            frame.tkraise()

    def exportar_informe_consolidado(self):
        """Genera el informe consolidado completo con todos los 7 ensayos en PDF."""
        calculados = []
        for name, fr in self.frames.items():
            if name != "MenuPrincipal" and getattr(fr, "calculado", False):
                calculados.append(fr)

        if not calculados:
            messagebox.showwarning(
                "Sin Ensayos Calculados",
                "Aún no se ha calculado ningún ensayo.\n\nIngrese a cualquiera de los ensayos y presione '⚡ Calcular'."
            )
            return

        ruta = filedialog.asksaveasfilename(
            title="Guardar Informe Técnico Consolidado",
            defaultextension=".pdf",
            initialfile=f"Informe_Consolidado_{self.datos_proyecto.get('muestra', 'M-01')}_{datetime.datetime.now().strftime('%Y%m%d')}.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )
        if not ruta:
            return

        try:
            doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
            est = obtener_estilos_pdf()
            elems = []

            # Encabezado consolidado
            elems.append(Paragraph("LABORATORIO DE MECÁNICA DE SUELOS • ING. GEOLÓGICA FIGMM", est["titulo_institucion"]))
            elems.append(Paragraph("INFORME TÉCNICO GENERAL CONSOLIDADO DE LABORATORIO", est["titulo_informe"]))
            elems.append(Paragraph("Ensayos de Caracterización Física, Propiedades Índice y Mecánica de Suelos", est["norma_ref"]))
            elems.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor(PRIMARY), spaceAfter=6))
            elems.append(crear_tabla_metadatos(self.datos_proyecto))
            elems.append(Spacer(1, 10))

            # Resumen Ejecutivo
            elems.append(Paragraph("SÍNTESIS DE PROPIEDADES GEOTÉCNICAS OBTENIDAS", est["seccion"]))
            st = self.geo_state["ensayos"]
            hum = st.get("humedad", {})
            vol = st.get("volumetrico", {})
            gs = st.get("gravedad", {})
            gran = st.get("granulometria", {})
            att = st.get("atterberg", {})
            cls = st.get("clasificacion", {})
            pro = st.get("proctor", {})

            res_data = [
                ["Parámetro Físico / Geotécnico", "Símbolo", "Valor Obtenido", "Unidad", "Estado"],
                ["Contenido de humedad", "w", f"{hum['promedio']:.1f}" if hum.get('promedio') else "---", "%", "Calculado" if hum.get('promedio') else "Pendiente"],
                ["Densidad húmeda", "ρ", f"{vol['rho_humeda']:.4f}" if vol.get('rho_humeda') else "---", "g/cm³", "Calculado" if vol.get('rho_humeda') else "Pendiente"],
                ["Peso volumétrico húmedo", "γ", f"{vol['gamma_kn_m3']:.3f}" if vol.get('gamma_kn_m3') else "---", "kN/m³", "Calculado" if vol.get('gamma_kn_m3') else "Pendiente"],
                ["Densidad seca", "ρd", f"{vol['rho_seca']:.4f}" if vol.get('rho_seca') else "---", "g/cm³", "Calculado" if vol.get('rho_seca') else "---"],
                ["Peso volumétrico seco", "γd", f"{vol['gamma_seca']:.3f}" if vol.get('gamma_seca') else "---", "kN/m³", "Calculado" if vol.get('gamma_seca') else "---"],
                ["Gravedad específica", "Gs", f"{gs['gs']:.3f}" if gs.get('gs') else "---", "---", "Calculado" if gs.get('gs') else "Pendiente"],
                ["Límite Líquido", "LL", f"{att['ll']:.1f}" if att.get('ll') is not None else ("NP" if att.get('np') else "---"), "%", "Calculado" if att.get('ll') is not None or att.get('np') else "Pendiente"],
                ["Límite Plástico", "LP", f"{att['lp']:.1f}" if att.get('lp') is not None else ("NP" if att.get('np') else "---"), "%", "Calculado" if att.get('lp') is not None or att.get('np') else "Pendiente"],
                ["Índice de Plasticidad", "IP", f"{att['ip']:.1f}" if att.get('ip') is not None else ("NP" if att.get('np') else "---"), "%", "Calculado" if att.get('ip') is not None or att.get('np') else "Pendiente"],
                ["Clasificación SUCS", "SUCS", f"{cls['sucs']['simbolo']}" if cls.get('sucs') else "---", "---", "Calculado" if cls.get('sucs') else "Pendiente"],
                ["Clasificación AASHTO", "AASHTO", f"{cls['aashto']['texto']}" if cls.get('aashto') else "---", "---", "Calculado" if cls.get('aashto') else "Pendiente"],
                ["Máxima Densidad Seca", "MDS", f"{pro['mds']:.3f}" if pro.get('mds') else "---", "g/cm³", "Calculado" if pro.get('mds') else "Pendiente"],
                ["Óptimo Contenido de Humedad", "OCH", f"{pro['och']:.2f}" if pro.get('och') else "---", "%", "Calculado" if pro.get('och') else "Pendiente"],
            ]

            t_res = Table(res_data, colWidths=[170, 55, 115, 70, 130])
            t_res.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRIMARY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BORDER_COLOR)),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            elems.append(t_res)
            elems.append(Spacer(1, 14))

            # Gráficos si están calculados
            f_gran = self.frames.get("Granulometria")
            if f_gran and f_gran.calculado:
                elems.append(Paragraph("CURVA GRANULOMÉTRICA (ASTM D6913)", est["seccion"]))
                fig_g = f_gran.generar_figura()
                elems.append(figura_a_imagen_reportlab(fig_g, width=440, height=210))
                elems.append(Spacer(1, 10))

            f_cls = self.frames.get("ClasificacionSuelos")
            if f_cls and f_cls.calculado:
                elems.append(Paragraph("CARTA DE PLASTICIDAD DE CASAGRANDE (SUCS)", est["seccion"]))
                fig_c = f_cls.generar_figura()
                elems.append(figura_a_imagen_reportlab(fig_c, width=440, height=210))
                elems.append(Spacer(1, 10))

            f_pro = self.frames.get("CompactacionProctor")
            if f_pro and f_pro.calculado:
                elems.append(Paragraph("CURVA DE COMPACTACIÓN PROCTOR (ASTM D698 / D1557)", est["seccion"]))
                fig_p = f_pro.generar_figura()
                elems.append(figura_a_imagen_reportlab(fig_p, width=440, height=210))
                elems.append(Spacer(1, 10))

            elems.append(KeepTogether([
                crear_bloque_firmas(est),
                Spacer(1, 6),
                Paragraph("Documento oficial emitido por GeoLab • FIGMM / UNI", est["subtitulo_sistema"])
            ]))

            doc.build(elems)
            if messagebox.askyesno("Informe Consolidado Generado", f"Informe Técnico Consolidado guardado con éxito:\n\n{ruta}\n\n¿Desea abrirlo ahora?"):
                os.startfile(ruta)

        except Exception as e:
            messagebox.showerror("Error al generar Informe Consolidado", str(e))

if __name__ == "__main__":
    try:
        app = SoftwareMecanicaSuelos()
        app.mainloop()
    except Exception as error:
        print(f"Error al ejecutar GeoLab Desktop: {error}")
