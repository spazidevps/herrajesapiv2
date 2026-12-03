"""
Levantamiento: de las medidas del claro a las medidas finales del portón.

Es la ÚNICA fuente de cálculo para el asistente de medidas: tanto el endpoint que
usa el navegador (/asistente/calcular) como la ruta /calcular llaman a
calcular_levantamiento(), así que el resultado nunca puede diferir entre ambos.

Campos esperados (request.form):
    claro_ancho, claro_alto           metros (alto: del piso a la parte de abajo de la trabe,
                                      o al techo si no hay trabe)
    modo                              'guiado' | 'directo'

  modo guiado (para quien no tiene experiencia):
    tiene_columnas                    'si' | 'no'   (columnas o muros propios donde fijar el portón)
    columna_izq_cm, columna_der_cm    cm, ancho de cada columna/muro (solo si tiene_columnas == 'si')
    tiene_trabe                       'si' | 'no'
    altura_trabe_cm                   cm (solo si tiene_trabe == 'si')

  modo directo (para quien ya sabe qué aplica):
    tipo_instalacion_directo          'entre_paredes' | 'por_dentro'
    columna_izq_cm, columna_der_cm    cm, ancho de cada columna/muro (solo si es por_dentro)
    antepecho_directo_cm              cm de antepecho a fabricar (0 si no lleva)
"""

from antepecho import (
    ANTEPECHO_ESTANDAR_CM,
    TRASLAPE_CM,
    calcular_antepecho,
    calcular_alto_final,
    resolver_antepecho,
)
from instalacion import (
    ENTRE_PAREDES,
    POR_DENTRO,
    AJUSTE_ENTRE_PAREDES_CM,
    AJUSTE_POR_DENTRO_CM,
    calcular_tipo_instalacion,
    calcular_ancho_final,
    describir_instalacion,
    calcular_perfiles,
    describir_perfiles,
)

# Mismos límites que valida hoy la calculadora (GHerrajes.html), ahora aplicados
# a las medidas FINALES del portón.
ANCHO_MAX_M = 7.32
ALTO_MAX_M = 2.70
COLUMNA_MAX_CM = 100   # tope de cordura para el ancho de una columna/muro (evita metros capturados como cm)


class LevantamientoError(ValueError):
    """Error de captura/validación. .errores es una lista de mensajes para el usuario."""

    def __init__(self, errores):
        self.errores = list(errores)
        super().__init__("; ".join(self.errores))


def _fmt(numero):
    """3.0 -> '3' | 2.39 -> '2.39' | 7.25 -> '7.25'"""
    return f"{numero:.3f}".rstrip('0').rstrip('.')


def _numero(form, campo, etiqueta, errores, minimo=None):
    """Lee un número del formulario. Agrega un error y devuelve None si no es válido."""
    crudo = (form.get(campo) or '').strip()
    if crudo == '':
        errores.append(f"Falta capturar: {etiqueta}.")
        return None
    try:
        valor = float(crudo)
    except ValueError:
        errores.append(f"{etiqueta}: '{crudo}' no es un número válido.")
        return None
    if minimo is not None and valor < minimo:
        errores.append(f"{etiqueta} no puede ser menor a {_fmt(minimo)}.")
        return None
    return valor


def _opcion(form, campo, etiqueta, validas, errores):
    valor = (form.get(campo) or '').strip()
    if valor not in validas:
        errores.append(f"Falta responder: {etiqueta}" + ("" if etiqueta.endswith("?") else "."))
        return None
    return valor


def _leer_columnas(form, errores):
    """Lee el ancho (cm) de la columna/muro izquierda y derecha. Devuelve (izq, der); None si hay error."""
    izq = _numero(form, 'columna_izq_cm', 'Ancho de la columna izquierda (cm)', errores, minimo=0)
    der = _numero(form, 'columna_der_cm', 'Ancho de la columna derecha (cm)', errores, minimo=0)
    for valor, lado in ((izq, 'izquierda'), (der, 'derecha')):
        if valor is not None and valor > COLUMNA_MAX_CM:
            errores.append(f"El ancho de la columna {lado} ({_fmt(valor)} cm) parece incorrecto: revisa la medida (en cm).")
    return izq, der


def _texto_antepecho(antepecho, ancho_claro_m):
    """Textos del antepecho para mostrar en el resultado."""
    if not antepecho['necesita']:
        return {'etiqueta': None, 'texto': None, 'detalle': None}

    medida = _fmt(antepecho['medida_cm'])
    ancho = _fmt(ancho_claro_m)
    trabe = antepecho.get('trabe_cm', 0)  # None = modo directo

    if antepecho['material'] == 'panel':
        etiqueta = "Panel de antepecho"
        texto = f"1 panel a la medida, {medida} cm de alto x {ancho} m de ancho"
    else:
        etiqueta = "Antepecho de herrería"
        texto = f"{medida} cm de alto x {ancho} m de ancho (se fabrica en herrería, no es panel)"

    if trabe is None:
        detalle = None  # modo directo: no se sabe si hay trabe, no se afirma nada
    elif trabe > 0:
        detalle = (f"Trabe existente de {_fmt(trabe)} cm + {medida} cm a fabricar = "
                   f"{_fmt(ANTEPECHO_ESTANDAR_CM)} cm de antepecho total.")
    else:
        detalle = "No hay trabe: se fabrica el antepecho completo."

    return {'etiqueta': etiqueta, 'texto': texto, 'detalle': detalle}


def calcular_levantamiento(form):
    """
    Calcula ancho y alto finales, tipo de instalación y antepecho.

    Raises:
        LevantamientoError: si falta información, es inválida, o el portón
        resultante excede los límites de la calculadora.
    """
    errores = []

    claro_ancho = _numero(form, 'claro_ancho', 'Ancho del claro (m)', errores, minimo=0.01)
    claro_alto = _numero(form, 'claro_alto', 'Alto del claro (m)', errores, minimo=0.01)

    if claro_ancho is not None and claro_ancho > 20:
        errores.append("El ancho del claro parece estar en centímetros. Ingresa el valor en metros (ejemplo: 3.09).")
    if claro_alto is not None and claro_alto > 20:
        errores.append("El alto del claro parece estar en centímetros. Ingresa el valor en metros (ejemplo: 2.41).")

    modo = _opcion(form, 'modo', 'el modo del asistente', ('guiado', 'directo'), errores)

    tipo = None
    antepecho = None
    columnas = (None, None)

    if modo == 'guiado':
        tiene_columnas = _opcion(form, 'tiene_columnas', "¿El lugar tiene columnas o muros propios?", ('si', 'no'), errores)
        tiene_trabe = _opcion(form, 'tiene_trabe', "¿Hay trabe o cadena?", ('si', 'no'), errores)

        altura_trabe_cm = 0
        if tiene_trabe == 'si':
            altura_trabe_cm = _numero(form, 'altura_trabe_cm', 'Altura de la trabe (cm)', errores, minimo=0)

        if tiene_columnas == 'si':
            columnas = _leer_columnas(form, errores)
        if tiene_columnas is not None:
            tipo = calcular_tipo_instalacion(tiene_columnas == 'si')
        if tiene_trabe is not None and altura_trabe_cm is not None:
            antepecho = calcular_antepecho(tiene_trabe == 'si', altura_trabe_cm)

    elif modo == 'directo':
        tipo = _opcion(form, 'tipo_instalacion_directo', 'el tipo de instalación', (ENTRE_PAREDES, POR_DENTRO), errores)
        if tipo == POR_DENTRO:
            columnas = _leer_columnas(form, errores)
        medida = _numero(form, 'antepecho_directo_cm', 'Antepecho a fabricar (cm, escribe 0 si no lleva)', errores, minimo=0)
        if medida is not None:
            antepecho = resolver_antepecho(medida)
            antepecho['trabe_cm'] = None  # en modo directo no se captura la trabe

    if errores:
        raise LevantamientoError(errores)

    # ---- Cálculo ----
    ancho_final = calcular_ancho_final(claro_ancho, tipo)
    alto_final = calcular_alto_final(claro_alto, antepecho['medida_cm'])

    if alto_final <= 0:
        raise LevantamientoError([
            "El antepecho es mayor que el alto del claro: revisa las medidas capturadas."
        ])

    # ---- Límites de la calculadora (sobre las medidas finales) ----
    if ancho_final > ANCHO_MAX_M + 1e-9:
        ajuste = AJUSTE_POR_DENTRO_CM if tipo == POR_DENTRO else -AJUSTE_ENTRE_PAREDES_CM
        errores.append(
            f"El portón resultante ({_fmt(ancho_final)} m de ancho) excede el máximo de {_fmt(ANCHO_MAX_M)} m. "
            f"Con instalación {describir_instalacion(tipo)['texto'].split(' (')[0].lower()}, "
            f"el claro máximo es {_fmt(round(ANCHO_MAX_M - ajuste / 100, 3))} m."
        )

    if alto_final > ALTO_MAX_M + 1e-9:
        if antepecho['necesita']:
            alto_claro_max = round(ALTO_MAX_M + antepecho['medida_cm'] / 100 - TRASLAPE_CM / 100, 3)
        else:
            alto_claro_max = ALTO_MAX_M
        errores.append(
            f"El portón resultante ({_fmt(alto_final)} m de alto) excede el máximo de {_fmt(ALTO_MAX_M)} m. "
            f"Con este antepecho, el alto máximo del claro es {_fmt(alto_claro_max)} m."
        )

    if errores:
        raise LevantamientoError(errores)

    # ---- Resultado ----
    textos = _texto_antepecho(antepecho, claro_ancho)

    # El perfil solo aplica por dentro y NO modifica el ancho final del portón.
    if tipo == POR_DENTRO:
        perfiles = calcular_perfiles(columnas[0], columnas[1])
        perfil = {'aplica': True, **perfiles, 'texto': describir_perfiles(perfiles)}
    else:
        perfil = {'aplica': False, 'necesita': False, 'lados': [], 'texto': None}

    # Remate superior que se dibuja en la tarjeta. Siempre hay algo arriba del portón:
    #   'trabe'           trabe existente de 35 cm o más (no se añade nada)
    #   'trabe_antepecho' trabe existente + antepecho que la completa a 35 cm
    #   'antepecho'       no hay trabe: el antepecho hace la función de trabe
    # En modo directo no se captura la trabe: con antepecho se dibuja 'antepecho'; sin él, 'trabe'.
    if not antepecho['necesita']:
        remate = 'trabe'
    elif (antepecho.get('trabe_cm') or 0) > 0:
        remate = 'trabe_antepecho'
    else:
        remate = 'antepecho'

    return {
        'modo': modo,
        'remate': remate,
        'claro_ancho': round(claro_ancho, 3),
        'claro_alto': round(claro_alto, 3),
        'ancho_final': ancho_final,
        'alto_final': alto_final,
        'tipo_instalacion': describir_instalacion(tipo),
        'perfil': perfil,
        'antepecho': {
            'necesita': antepecho['necesita'],
            'medida_cm': antepecho['medida_cm'],
            'material': antepecho['material'],
            'trabe_cm': antepecho.get('trabe_cm') or 0,
            # El panel/herrería usa el ancho del CLARO (confirmado por producción)
            'ancho_m': round(claro_ancho, 3),
            'etiqueta': textos['etiqueta'],
            'texto': textos['texto'],
            'detalle': textos['detalle'],
        },
    }