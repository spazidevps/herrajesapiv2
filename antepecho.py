"""
Reglas del antepecho (contramarco).

Fuente: notas de las juntas con producción + documento "Tipos de Instalaciones",
con los valores confirmados por la usuaria.

El antepecho es una pieza FIJA que se coloca arriba del portón: NO forma parte
del portón móvil, así que nunca debe sumarse a paneles, rieles, chicote, resortes
ni peso. Lo único que afecta del portón es su ALTO FINAL (calcular_alto_final).

Convención de medidas:
    - alto_claro: del piso a la parte de ABAJO de la trabe (o al techo si no hay trabe).
    - Al usuario SIEMPRE se le muestra y pide en CENTÍMETROS.
    - Internamente, el alto y el ancho del motor van en METROS (la conversión cm <-> m
      se hace solo en levantamiento.py y app.py).
    - Las medidas de antepecho/trabe van en CENTÍMETROS.
"""

ANTEPECHO_ESTANDAR_CM = 35   # Altura mínima de antepecho (espacio sólido para anclar el mecanismo)
UMBRAL_PANEL_CM = 15         # Antepecho a fabricar >= 15 cm -> panel Spazi | < 15 cm -> herrería


def resolver_antepecho(medida_cm):
    """
    Dada la medida (cm) del antepecho A FABRICAR, devuelve si se necesita y de qué material.

    Returns:
        dict: necesita (bool), medida_cm (float), material ('panel' | 'herreria' | None)
    """
    medida_cm = round(float(medida_cm or 0), 2)

    if medida_cm <= 0:
        return {'necesita': False, 'medida_cm': 0, 'material': None}

    material = 'panel' if medida_cm >= UMBRAL_PANEL_CM else 'herreria'
    return {'necesita': True, 'medida_cm': medida_cm, 'material': material}


def calcular_antepecho(tiene_trabe, altura_trabe_cm=0):
    """
    Determina el antepecho a fabricar a partir de la trabe/cadena existente.

    - Sin trabe:                 antepecho = 35 cm (completo)
    - Trabe menor a 35 cm:       antepecho = 35 - altura de la trabe
    - Trabe de 35 cm o más:      antepecho = 0 (no se añade nada)

    Returns:
        dict: necesita, medida_cm, material, trabe_cm (trabe existente que se aprovecha)
    """
    altura_trabe_cm = float(altura_trabe_cm or 0) if tiene_trabe else 0

    if not tiene_trabe:
        a_fabricar = ANTEPECHO_ESTANDAR_CM
    elif altura_trabe_cm >= ANTEPECHO_ESTANDAR_CM:
        a_fabricar = 0
    else:
        a_fabricar = ANTEPECHO_ESTANDAR_CM - altura_trabe_cm

    resultado = resolver_antepecho(a_fabricar)
    resultado['trabe_cm'] = altura_trabe_cm
    return resultado


def calcular_alto_final(alto_claro_m, antepecho_cm):
    """
    Alto final del portón (m).

    El alto del claro se mide del PISO a la parte de ABAJO de la trabe
    (o al techo si no hay trabe) y no hay traslape:
        alto_final = alto_claro - antepecho

    Ejemplos (cm):
        claro 241, sin trabe            -> antepecho 35 -> 241 - 35 = 206
        claro 241, trabe 28             -> antepecho  7 -> 241 -  7 = 234
        claro 241, trabe de 35 o más    -> sin antepecho -> 241
    """
    return round(alto_claro_m - (float(antepecho_cm or 0) / 100), 3)