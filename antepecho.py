"""
Reglas del antepecho (contramarco).

Fuente: notas de las juntas con producción + documento "Tipos de Instalaciones",
con los valores confirmados por la usuaria.

El antepecho es una pieza FIJA que se coloca arriba del portón: NO forma parte
del portón móvil, así que nunca debe sumarse a paneles, rieles, chicote, resortes
ni peso. Lo único que afecta del portón es su ALTO FINAL (calcular_alto_final).

Convención de medidas:
    - alto_claro: del piso a la parte de ABAJO de la trabe (o al techo si no hay trabe).
    - Todas las medidas de entrada/salida de alto y ancho van en METROS.
    - Todas las medidas de antepecho/trabe van en CENTÍMETROS.
"""

ANTEPECHO_ESTANDAR_CM = 35   # Altura mínima de antepecho (espacio sólido para anclar el mecanismo)
TRASLAPE_CM = 5              # Traslape entre el antepecho y el panel superior del portón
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
    Alto final del portón.

    Con antepecho:  alto_final = alto_claro - antepecho + traslape (5 cm)
    Sin antepecho:  alto_final = alto_claro

    Ejemplos validados:
        claro 2.425, sin trabe (antepecho 35)  -> 2.425 - 0.35 + 0.05 = 2.125
        claro 2.40,  trabe 12 cm (antepecho 23) -> 2.40  - 0.23 + 0.05 = 2.22
        claro 2.41,  trabe 28 cm (antepecho 7)  -> 2.41  - 0.07 + 0.05 = 2.39
    """
    if antepecho_cm and antepecho_cm > 0:
        return round(alto_claro_m - (antepecho_cm / 100) + (TRASLAPE_CM / 100), 3)
    return round(alto_claro_m, 3)
