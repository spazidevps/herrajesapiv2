"""
Levantamiento: de las medidas del claro a las medidas finales del portón.

Es la ÚNICA fuente de cálculo para el asistente de medidas: tanto el endpoint que
usa el navegador (/asistente/calcular) como la ruta /calcular llaman a
calcular_levantamiento(), así que el resultado nunca puede diferir entre ambos.

Campos esperados (request.form):
    claro_ancho                       centímetros, de lado a lado
    claro_alto                        centímetros, del piso a la parte de ABAJO de la trabe (o al techo si no hay trabe)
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
    altura_trabe_directo_cm           cm de la trabe existente (opcional, 0 si no hay)
                                      trabe + antepecho deben sumar al menos 35 cm
"""

from antepecho import (
    ANTEPECHO_ESTANDAR_CM,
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

# Todo lo que ve y captura el usuario va en CENTÍMETROS. El motor de cálculo
# (antepecho.py, instalacion.py, c_herrajes.py...) sigue trabajando en metros, así que
# esta es la única frontera: aquí se convierte cm -> m para el motor.
# Mismos límites que valida la calculadora (GHerrajes.html), aplicados a las medidas FINALES.
ANCHO_MAX_CM = 732
ALTO_MAX_CM = 270
CLARO_ANCHO_MIN_M_SOSPECHOSO = 20   # un claro de ancho menor a 20 cm casi seguro está en metros
CLARO_ALTO_MIN_M_SOSPECHOSO = 10    # idem para el alto
COLUMNA_MAX_CM = 100   # tope de cordura para el ancho de una columna/muro (evita metros capturados como cm)


class LevantamientoError(ValueError):
    """Error de captura/validación. .errores es una lista de mensajes para el usuario."""

    def __init__(self, errores):
        self.errores = list(errores)
        super().__init__("; ".join(self.errores))


def _fmt(numero):
    """300.0 -> '300' | 239.5 -> '239.5' | 7.25 -> '7.25'"""
    return f"{numero:.2f}".rstrip('0').rstrip('.')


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


def _texto_antepecho(antepecho, ancho_claro_cm):
    """Textos del antepecho para mostrar en el resultado (lenguaje sencillo)."""
    if not antepecho['necesita']:
        return {'etiqueta': None, 'texto': None, 'detalle': None}

    medida = _fmt(antepecho['medida_cm'])
    ancho = _fmt(ancho_claro_cm)
    trabe = antepecho.get('trabe_cm', 0)  # None = modo directo

    if antepecho['material'] == 'panel':
        etiqueta = "Panel de antepecho"
        texto = f"1 panel fijo de {medida} cm de alto x {ancho} cm de ancho, que se coloca arriba del portón"
    else:
        etiqueta = "Antepecho de herrería"
        texto = f"pieza fija de herrería (no es panel) de {medida} cm de alto x {ancho} cm de ancho, que se coloca arriba del portón"

    if trabe is None:
        detalle = None  # modo directo: no se sabe si hay trabe, no se afirma nada
    elif trabe > 0:
        detalle = (f"La trabe que ya existe mide {_fmt(trabe)} cm; con {medida} cm de antepecho "
                   f"se completan los {_fmt(ANTEPECHO_ESTANDAR_CM)} cm que debe haber arriba del portón.")
    else:
        detalle = f"No hay trabe, por eso el antepecho es de {_fmt(ANTEPECHO_ESTANDAR_CM)} cm completos."

    return {'etiqueta': etiqueta, 'texto': texto, 'detalle': detalle}


def _desgloses(tipo, claro_ancho_cm, ancho_final_cm, claro_alto_cm, alto_final_cm, antepecho, trabe_cm):
    """Textos que explican, paso a paso, de dónde sale cada medida final."""
    if tipo == POR_DENTRO:
        ancho = (f"Ancho del claro {_fmt(claro_ancho_cm)} + {_fmt(AJUSTE_POR_DENTRO_CM)} cm "
                 f"(3.5 cm por lado para fijar el portón) = {_fmt(ancho_final_cm)} cm")
    else:
        ancho = (f"Ancho del claro {_fmt(claro_ancho_cm)} − {_fmt(AJUSTE_ENTRE_PAREDES_CM)} cm "
                 f"(las 2 chambranas, 3.5 cm cada una) = {_fmt(ancho_final_cm)} cm")
    if not antepecho['necesita']:
        alto = (f"Alto del claro {_fmt(claro_alto_cm)} cm: no se resta nada "
                f"(la trabe ya mide {_fmt(ANTEPECHO_ESTANDAR_CM)} cm o más, por eso no lleva antepecho) = {_fmt(alto_final_cm)} cm")
    elif trabe_cm:
        alto = (f"Alto del claro {_fmt(claro_alto_cm)} − {_fmt(antepecho['medida_cm'])} cm de antepecho "
                f"(trabe {_fmt(trabe_cm)} + antepecho {_fmt(antepecho['medida_cm'])} = {_fmt(ANTEPECHO_ESTANDAR_CM)} cm) = {_fmt(alto_final_cm)} cm")
    else:
        alto = (f"Alto del claro {_fmt(claro_alto_cm)} − {_fmt(antepecho['medida_cm'])} cm de antepecho "
                f"(como no hay trabe, el antepecho es de {_fmt(ANTEPECHO_ESTANDAR_CM)} cm completos) = {_fmt(alto_final_cm)} cm")
    return ancho, alto


def _avisos(claro_ancho_cm, claro_alto_cm, trabe_cm, tiene_trabe):
    """Avisos que NO bloquean el cálculo: datos que conviene confirmar."""
    avisos = []
    if tiene_trabe and not trabe_cm:
        avisos.append("Dijiste que hay trabe pero escribiste 0 cm: se calculó como si no hubiera trabe.")
    if claro_alto_cm < 150:
        avisos.append(f"El alto del claro ({_fmt(claro_alto_cm)} cm) es muy bajo. Confirma que lo mediste del piso a la parte de abajo de la trabe (o al techo).")
    if claro_ancho_cm > 600:
        avisos.append(f"El ancho del claro ({_fmt(claro_ancho_cm)} cm) es mayor a 6 metros. Confirma que lo mediste de pared a pared.")
    return avisos


def _plano(tipo, ancho_final_cm, alto_final_cm, antepecho, textos, perfil, desglose_ancho, desglose_alto):
    """Resumen en lenguaje sencillo para el vendedor: qué se pide/fabrica y cómo se calculó."""
    piezas = []
    if tipo == ENTRE_PAREDES:
        por_lado = _fmt(AJUSTE_ENTRE_PAREDES_CM / 2)
        piezas.append({'titulo': 'Chambranas',
                       'texto': (f"1 par (una por lado), de {por_lado} cm de ancho cada una. Son los perfiles que se ponen "
                                 f"a los lados del hueco para fijar el portón, porque ahí no hay muro ni columna.")})
    else:
        piezas.append({'titulo': 'Fijación',
                       'texto': "El portón se fija directo en los muros o columnas del lugar. No lleva chambranas."})
        if perfil.get('aplica'):
            if perfil['necesita']:
                partes = []
                for l in perfil['lados']:
                    if l['necesita']:
                        partes.append(f"a la {l['lado']} {_fmt(l['perfil_cm'])} cm (la columna mide {_fmt(l['columna_cm'])} cm)")
                piezas.append({'titulo': 'Perfil de relleno',
                               'texto': ("Una columna mide menos de 7 cm, así que se agrega un perfil para completarla: "
                                         + "; ".join(partes) + ". No cambia el ancho del portón.")})
            else:
                piezas.append({'titulo': 'Perfil de relleno',
                               'texto': "No se necesita: las columnas miden 7 cm o más."})
    if antepecho['necesita']:
        piezas.append({'titulo': 'Antepecho', 'texto': textos['texto'][0].upper() + textos['texto'][1:] + ".",
                       'detalle': textos['detalle']})
    else:
        piezas.append({'titulo': 'Antepecho',
                       'texto': f"No lleva. La trabe ya mide {_fmt(ANTEPECHO_ESTANDAR_CM)} cm o más."})
    return {
        'titular': f"{_fmt(ancho_final_cm)} cm de ancho × {_fmt(alto_final_cm)} cm de alto",
        'piezas': piezas,
        'como_se_calculo': [desglose_ancho, desglose_alto],
    }


def calcular_levantamiento(form):
    """
    Calcula ancho y alto finales, tipo de instalación y antepecho.

    Raises:
        LevantamientoError: si falta información, es inválida, o el portón
        resultante excede los límites de la calculadora.
    """
    errores = []

    claro_ancho_cm = _numero(form, 'claro_ancho', 'Ancho del claro (cm)', errores, minimo=1)
    claro_alto_cm = _numero(form, 'claro_alto', 'Alto del claro, del piso a la parte de abajo de la trabe (cm)', errores, minimo=1)

    if claro_ancho_cm is not None and claro_ancho_cm < CLARO_ANCHO_MIN_M_SOSPECHOSO:
        errores.append("El ancho del claro parece estar en metros. Ingresa el valor en centímetros (ejemplo: 309).")
    if claro_alto_cm is not None and claro_alto_cm < CLARO_ALTO_MIN_M_SOSPECHOSO:
        errores.append("El alto del claro parece estar en metros. Ingresa el valor en centímetros (ejemplo: 241).")

    modo = _opcion(form, 'modo', 'el modo del asistente', ('guiado', 'directo'), errores)

    tipo = None
    antepecho = None
    columnas = (None, None)
    trabe_total_cm = 0   # trabe existente (para el remate), 0 si no hay

    if modo == 'guiado':
        tiene_columnas = _opcion(form, 'tiene_columnas', "¿Hay muro o columna a los lados del hueco donde fijar el portón?", ('si', 'no'), errores)
        tiene_trabe = _opcion(form, 'tiene_trabe', "¿Hay una trabe (viga) que baje del techo sobre el hueco?", ('si', 'no'), errores)

        altura_trabe_cm = 0
        if tiene_trabe == 'si':
            altura_trabe_cm = _numero(form, 'altura_trabe_cm', 'Altura de la trabe (cm)', errores, minimo=0)

        if tiene_columnas == 'si':
            columnas = _leer_columnas(form, errores)
        if tiene_columnas is not None:
            tipo = calcular_tipo_instalacion(tiene_columnas == 'si')
        if tiene_trabe is not None and altura_trabe_cm is not None:
            antepecho = calcular_antepecho(tiene_trabe == 'si', altura_trabe_cm)
            trabe_total_cm = altura_trabe_cm

    elif modo == 'directo':
        tipo = _opcion(form, 'tipo_instalacion_directo', 'el tipo de instalación', (ENTRE_PAREDES, POR_DENTRO), errores)
        if tipo == POR_DENTRO:
            columnas = _leer_columnas(form, errores)
        medida = _numero(form, 'antepecho_directo_cm', 'Antepecho a fabricar (cm, escribe 0 si no lleva)', errores, minimo=0)
        trabe_directa = 0
        if (form.get('altura_trabe_directo_cm') or '').strip() != '':
            trabe_directa = _numero(form, 'altura_trabe_directo_cm', 'Altura de la trabe (cm)', errores, minimo=0)
        if medida is not None and trabe_directa is not None:
            if trabe_directa + medida < ANTEPECHO_ESTANDAR_CM - 1e-9:
                errores.append(
                    f"La trabe ({_fmt(trabe_directa)} cm) más el antepecho ({_fmt(medida)} cm) deben sumar al menos "
                    f"{_fmt(ANTEPECHO_ESTANDAR_CM)} cm para cubrir el motor y la flecha."
                )
            else:
                antepecho = resolver_antepecho(medida)
                antepecho['trabe_cm'] = None if antepecho['necesita'] else trabe_directa  # con antepecho no se afirma el detalle de la trabe
                trabe_total_cm = trabe_directa

    if errores:
        raise LevantamientoError(errores)

    # ---- Cálculo (el motor trabaja en metros) ----
    claro_ancho = claro_ancho_cm / 100
    claro_alto = claro_alto_cm / 100
    ancho_final = calcular_ancho_final(claro_ancho, tipo)
    alto_final = calcular_alto_final(claro_alto, antepecho['medida_cm'])
    ancho_final_cm = round(ancho_final * 100, 2)
    alto_final_cm = round(alto_final * 100, 2)

    if alto_final <= 0:
        raise LevantamientoError([
            "El antepecho es mayor que el alto del claro: revisa las medidas capturadas."
        ])

    # ---- Límites de la calculadora (sobre las medidas finales) ----
    if ancho_final_cm > ANCHO_MAX_CM + 1e-6:
        ajuste = AJUSTE_POR_DENTRO_CM if tipo == POR_DENTRO else -AJUSTE_ENTRE_PAREDES_CM
        errores.append(
            f"El portón resultante ({_fmt(ancho_final_cm)} cm de ancho) excede el máximo de {_fmt(ANCHO_MAX_CM)} cm. "
            f"Con instalación {describir_instalacion(tipo)['texto'].split(' (')[0].lower()}, "
            f"el claro máximo es {_fmt(ANCHO_MAX_CM - ajuste)} cm."
        )

    if alto_final_cm > ALTO_MAX_CM + 1e-6:
        errores.append(
            f"El portón resultante ({_fmt(alto_final_cm)} cm de alto) excede el máximo de {_fmt(ALTO_MAX_CM)} cm. "
            f"Con un antepecho de {_fmt(antepecho['medida_cm'])} cm, el alto del claro máximo es {_fmt(ALTO_MAX_CM + antepecho['medida_cm'])} cm. "
            f"Revisa que lo hayas medido del piso a la parte de abajo de la trabe (o al techo si no hay trabe)."
        )

    if errores:
        raise LevantamientoError(errores)

    # ---- Resultado ----
    textos = _texto_antepecho(antepecho, claro_ancho_cm)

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

    desglose_ancho, desglose_alto = _desgloses(tipo, claro_ancho_cm, ancho_final_cm, claro_alto_cm,
                                                alto_final_cm, antepecho, trabe_total_cm)
    avisos = _avisos(claro_ancho_cm, claro_alto_cm, trabe_total_cm, modo == 'guiado' and tiene_trabe == 'si')
    plano = _plano(tipo, ancho_final_cm, alto_final_cm, antepecho, textos, perfil, desglose_ancho, desglose_alto)

    return {
        'modo': modo,
        'desglose_ancho': desglose_ancho,
        'desglose_alto': desglose_alto,
        'avisos': avisos,
        'plano': plano,
        'remate': remate,
        'claro_ancho_cm': round(claro_ancho_cm, 2),
        'claro_alto_cm': round(claro_alto_cm, 2),     # piso a la parte de abajo de la trabe (o al techo)
        'remate_cm': round((trabe_total_cm or 0) + antepecho['medida_cm'], 2),   # trabe + antepecho (solo informativo)
        # Para mostrar y llenar el formulario (cm):
        'ancho_final_cm': ancho_final_cm,
        'alto_final_cm': alto_final_cm,
        # Para el motor de cálculo (m). Solo lo usa app.py:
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
            'ancho_cm': round(claro_ancho_cm, 2),
            'etiqueta': textos['etiqueta'],
            'texto': textos['texto'],
            'detalle': textos['detalle'],
        },
    }