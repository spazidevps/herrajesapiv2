"""
Reglas del tipo de instalación y ancho final.

Fuente: documento "Tipos de Instalaciones" + notas de producción, con los
valores confirmados por la usuaria.

- ENTRE PAREDES: el lugar NO tiene columnas ni muros propios donde fijar el portón,
  así que se fabrican chambranas (sustituyen a las columnas).
      ancho_final = ancho_claro - 7 cm   (7 cm EN TOTAL = un par de chambranas de 3.5 cm c/u)

- POR DENTRO: el lugar SÍ tiene columnas o muros propios; no se agrega material.
      ancho_final = ancho_claro + 7 cm

Ya no existe umbral de 7 cm para castillos: cualquier columna o muro propio
cuenta como "por dentro".

PERFIL (solo por dentro): cada columna o muro propio debe medir al menos 7 cm de ancho
para poder fijar el portón. Si mide menos, se usa un perfil para completar la diferencia:
      perfil = 7 cm - ancho de la columna      (se valida cada lado por separado)
El perfil NO cambia el ancho final del portón (sigue siendo ancho_claro + 7 cm).
"""

ENTRE_PAREDES = 'entre_paredes'
POR_DENTRO = 'por_dentro'

AJUSTE_ENTRE_PAREDES_CM = 7   # resta TOTAL (par de chambranas)
AJUSTE_POR_DENTRO_CM = 7      # suma
COLUMNA_MINIMA_CM = 7         # ancho mínimo de cada columna/muro propio (menos -> perfil)


def _fmt(numero):
    """3.5 -> '3.5' | 7.0 -> '7'"""
    return f"{numero:.2f}".rstrip('0').rstrip('.')


def calcular_tipo_instalacion(tiene_columnas):
    """Con columnas o muros propios -> por dentro. Sin ellos -> entre paredes."""
    return POR_DENTRO if tiene_columnas else ENTRE_PAREDES


def calcular_ancho_final(ancho_claro_m, tipo_instalacion):
    """Ancho final del portón (m) según el tipo de instalación."""
    if tipo_instalacion == ENTRE_PAREDES:
        return round(ancho_claro_m - (AJUSTE_ENTRE_PAREDES_CM / 100), 3)
    return round(ancho_claro_m + (AJUSTE_POR_DENTRO_CM / 100), 3)


def describir_instalacion(tipo_instalacion):
    """Texto listo para mostrar en el resultado."""
    if tipo_instalacion == ENTRE_PAREDES:
        por_chambrana = AJUSTE_ENTRE_PAREDES_CM / 2
        return {
            'clave': ENTRE_PAREDES,
            'texto': f"Entre paredes: no hay muro ni columna a los lados, se ponen chambranas (1 par de {_fmt(por_chambrana)} cm de ancho cada una)",
            'chambrana_cm': por_chambrana,
        }
    return {
        'clave': POR_DENTRO,
        'texto': "Por dentro: se fija en los muros o columnas del lugar (sin chambranas)",
        'chambrana_cm': 0,
    }


def calcular_perfiles(columna_izq_cm, columna_der_cm):
    """
    Perfil necesario en cada lado para completar la columna/muro hasta COLUMNA_MINIMA_CM.

    Returns:
        dict: necesita (bool), lados (lista de dict: lado, columna_cm, perfil_cm, necesita)
    """
    lados = []
    for lado, medida in (('izquierda', columna_izq_cm), ('derecha', columna_der_cm)):
        medida = round(float(medida), 2)
        faltante = round(max(0.0, COLUMNA_MINIMA_CM - medida), 2)
        lados.append({
            'lado': lado,
            'columna_cm': medida,
            'perfil_cm': faltante,
            'necesita': faltante > 0,
        })
    return {'necesita': any(l['necesita'] for l in lados), 'lados': lados}


def describir_perfiles(perfiles):
    """Texto listo para mostrar. perfiles = resultado de calcular_perfiles()."""
    minimo = _fmt(COLUMNA_MINIMA_CM)
    if not perfiles['necesita']:
        return f"Las columnas miden {minimo} cm o más: no se necesita perfil."
    partes = []
    for l in perfiles['lados']:
        if l['necesita']:
            partes.append(f"{l['lado']} {_fmt(l['perfil_cm'])} cm (columna de {_fmt(l['columna_cm'])} cm)")
        else:
            partes.append(f"{l['lado']} no requiere (columna de {_fmt(l['columna_cm'])} cm)")
    return f"Una columna mide menos de {minimo} cm, por eso se agrega un perfil para completarla: " + ", ".join(partes) + "."