from flask import Blueprint, request, render_template, jsonify
import itertools

# Crear Blueprint para resortes
resortes_blueprint = Blueprint('resortes', __name__, template_folder='templates')



# Datos de los resortes proporcionados
resortes = [
    {'tipo': '9X7', 'vueltas': 5.5, 'peso_por_resorte': 26.7, 'longitud': 0.80}, #se agrega la longitud de los resortes en metros.
    {'tipo': '9X7', 'vueltas': 6, 'peso_por_resorte': 28.0, 'longitud': 0.80},   #09-09-2026 se cambian/actualizan los pesos_por_resorte co forme a nueva 
    {'tipo': '9X7', 'vueltas': 6.5, 'peso_por_resorte': 29.4, 'longitud': 0.80}, #lista CI SEP 4 2026. Anteriormente teni las listas de CI SEP 1 2026 y anteriores
    {'tipo': '9X7', 'vueltas': 7, 'peso_por_resorte': 30.9, 'longitud': 0.80},
    {'tipo': '9X7', 'vueltas': 7.5, 'peso_por_resorte': 32.4, 'longitud': 0.80},
    {'tipo': '9X7', 'vueltas': 8, 'peso_por_resorte': 34, 'longitud': 0.80},
    {'tipo': '9X7', 'vueltas': 8.5, 'peso_por_resorte': 35.7, 'longitud': 0.80},
    {'tipo': '9X7', 'vueltas': 9, 'peso_por_resorte': 37.5, 'longitud': 0.80},
    {'tipo': '9X7', 'vueltas': 9.5, 'peso_por_resorte': 39.4, 'longitud': 0.80},


    {'tipo': '9X8', 'vueltas': 5.5, 'peso_por_resorte': 28.8, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 6, 'peso_por_resorte': 30.3, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 6.5, 'peso_por_resorte': 31.8, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 7, 'peso_por_resorte': 33.4, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 7.5, 'peso_por_resorte': 35.0, 'longitud': 0.64}, #se agrega la longitud de los resortes en metros.
    {'tipo': '9X8', 'vueltas': 8, 'peso_por_resorte': 36.8, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 8.5, 'peso_por_resorte': 38.6, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 9, 'peso_por_resorte': 40.5, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 9.5, 'peso_por_resorte': 42.6, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 10, 'peso_por_resorte': 44.7, 'longitud': 0.64},
    {'tipo': '9X8', 'vueltas': 10.5, 'peso_por_resorte': 46.9, 'longitud': 0.64},



    {'tipo': '10X7', 'vueltas': 5.5, 'peso_por_resorte': 29.6, 'longitud': 1.02},
    {'tipo': '10X7', 'vueltas': 6, 'peso_por_resorte': 31.1, 'longitud': 1.02}, #se agrega la longitud de los resortes en metros.
    {'tipo': '10X7', 'vueltas': 6.5, 'peso_por_resorte': 32.6, 'longitud': 1.02},
    {'tipo': '10X7', 'vueltas': 7, 'peso_por_resorte': 34.2, 'longitud': 1.02},
    {'tipo': '10X7', 'vueltas': 7.5, 'peso_por_resorte': 36, 'longitud': 1.02},
    {'tipo': '10X7', 'vueltas': 8, 'peso_por_resorte': 37.7, 'longitud': 1.02},
    {'tipo': '10X7', 'vueltas': 8.5, 'peso_por_resorte': 39.6, 'longitud': 1.02},
    {'tipo': '10X7', 'vueltas': 9, 'peso_por_resorte': 41.6, 'longitud': 1.02},
    {'tipo': '10X7', 'vueltas': 9.5, 'peso_por_resorte': 43.7, 'longitud': 1.02},



    {'tipo': '10X8', 'vueltas': 5.5, 'peso_por_resorte': 32.0, 'longitud': 0.74}, #se agrega la longitud de los resortes en metros.
    {'tipo': '10X8', 'vueltas': 6, 'peso_por_resorte': 33.6, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 6.5, 'peso_por_resorte': 35.3, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 7, 'peso_por_resorte': 37.0, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 7.5, 'peso_por_resorte': 38.9, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 8, 'peso_por_resorte': 40.8, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 8.5, 'peso_por_resorte': 42.9, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 9, 'peso_por_resorte': 45.0, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 9.5, 'peso_por_resorte': 47.3, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 10, 'peso_por_resorte': 49.6, 'longitud': 0.74},
    {'tipo': '10X8', 'vueltas': 10.5, 'peso_por_resorte': 52.1, 'longitud': 0.74},



    {'tipo': '12X7', 'vueltas': 5.5, 'peso_por_resorte': 35.1, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 6, 'peso_por_resorte': 36.9, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 6.5, 'peso_por_resorte': 38.7, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 7, 'peso_por_resorte': 40.7, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 7.5, 'peso_por_resorte': 42.7, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 8, 'peso_por_resorte': 44.8, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 8.5, 'peso_por_resorte': 47.1, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 9, 'peso_por_resorte': 49.4, 'longitud': 0.69},
    {'tipo': '12X7', 'vueltas': 9.5, 'peso_por_resorte': 51.9, 'longitud': 0.69},#se agrega la longitud de los resortes en metros.
    #pausa para continuar con ajuste de poeso 12X7

 
    {'tipo': '12X8', 'vueltas': 5.5, 'peso_por_resorte': 38, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 6, 'peso_por_resorte': 39.9, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 6.5, 'peso_por_resorte': 41.9, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 7, 'peso_por_resorte': 44.0, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 7.5, 'peso_por_resorte': 46.2, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 8, 'peso_por_resorte': 48.5, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 8.5, 'peso_por_resorte': 50.9, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 9, 'peso_por_resorte': 53.5, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 9.5, 'peso_por_resorte': 56.1, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 10, 'peso_por_resorte': 58.9, 'longitud': 0.86},
    {'tipo': '12X8', 'vueltas': 10.5, 'peso_por_resorte': 61.9, 'longitud': 0.86},



    {'tipo': '14X7', 'vueltas': 5.5, 'peso_por_resorte': 40.7, 'longitud': 0.60}, #se agrega la longitud de los resortes en metros.
    {'tipo': '14X7', 'vueltas': 6, 'peso_por_resorte': 42.7, 'longitud': 0.60},
    {'tipo': '14X7', 'vueltas': 6.5, 'peso_por_resorte': 44.9, 'longitud': 0.60},
    {'tipo': '14X7', 'vueltas': 7, 'peso_por_resorte': 47.1, 'longitud': 0.60},
    {'tipo': '14X7', 'vueltas': 7.5, 'peso_por_resorte': 49.5, 'longitud': 0.60},
    {'tipo': '14X7', 'vueltas': 8, 'peso_por_resorte': 51.9, 'longitud': 0.60},
    {'tipo': '14X7', 'vueltas': 8.5, 'peso_por_resorte': 54.5, 'longitud': 0.60},
    {'tipo': '14X7', 'vueltas': 9, 'peso_por_resorte': 57.2, 'longitud': 0.60},
    {'tipo': '14X7', 'vueltas': 9.5, 'peso_por_resorte': 60.1, 'longitud': 0.60},



    {'tipo': '14X8', 'vueltas': 5.5, 'peso_por_resorte': 44.0, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 6, 'peso_por_resorte': 46.2, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 6.5, 'peso_por_resorte': 48.5, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 7, 'peso_por_resorte': 50.9, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 7.5, 'peso_por_resorte': 53.5, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 8, 'peso_por_resorte': 56.2, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 8.5, 'peso_por_resorte': 59.0, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 9, 'peso_por_resorte': 61.9, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 9.5, 'peso_por_resorte': 65.0, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 10, 'peso_por_resorte': 68.3, 'longitud': 0.91},
    {'tipo': '14X8', 'vueltas': 10.5, 'peso_por_resorte': 71.7, 'longitud': 0.91},


   
    {'tipo': '16X7', 'vueltas': 5.5, 'peso_por_resorte': 46.0, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 6, 'peso_por_resorte': 48.3, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 6.5, 'peso_por_resorte': 50.8, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 7, 'peso_por_resorte': 53.3, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 7.5, 'peso_por_resorte': 56.0, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 8, 'peso_por_resorte': 58.8, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 8.5, 'peso_por_resorte': 61.7, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 9, 'peso_por_resorte': 64.8, 'longitud': 0.78},
    {'tipo': '16X7', 'vueltas': 9.5, 'peso_por_resorte': 68.0, 'longitud': 0.78},


   
    {'tipo': '16X8', 'vueltas': 5.5, 'peso_por_resorte': 49.8, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 6, 'peso_por_resorte': 52.3, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 6.5, 'peso_por_resorte': 54.9, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 7, 'peso_por_resorte': 57.6, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 7.5, 'peso_por_resorte': 60.5, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 8, 'peso_por_resorte': 63.5, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 8.5, 'peso_por_resorte': 66.7, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 9, 'peso_por_resorte': 70.0, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 9.5, 'peso_por_resorte': 73.5, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 10, 'peso_por_resorte': 77.2, 'longitud': 1.13},
    {'tipo': '16X8', 'vueltas': 10.5, 'peso_por_resorte': 81.1, 'longitud': 1.13},


 
    {'tipo': '18X7', 'vueltas': 5.5, 'peso_por_resorte': 51.5, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 6, 'peso_por_resorte': 54.1, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 6.5, 'peso_por_resorte': 56.8, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 7, 'peso_por_resorte': 59.6, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 7.5, 'peso_por_resorte': 62.6, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 8, 'peso_por_resorte': 65.7, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 8.5, 'peso_por_resorte': 69.0, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 9, 'peso_por_resorte': 72.5, 'longitud': 0.80},
    {'tipo': '18X7', 'vueltas': 9.5, 'peso_por_resorte': 76.1, 'longitud': 0.80},




    {'tipo': '18X8', 'vueltas': 5.5, 'peso_por_resorte': 55.7, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 6, 'peso_por_resorte': 58.5, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 6.5, 'peso_por_resorte': 61.4, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 7, 'peso_por_resorte': 64.5, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 7.5, 'peso_por_resorte': 67.7, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 8, 'peso_por_resorte': 71.1, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 8.5, 'peso_por_resorte': 74.6, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 9, 'peso_por_resorte': 78.4, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 9.5, 'peso_por_resorte': 82.3, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 10, 'peso_por_resorte': 86.4, 'longitud': 1.02},
    {'tipo': '18X8', 'vueltas': 10.5, 'peso_por_resorte': 90.7, 'longitud': 1.02},


   
    {'tipo': '20X7', 'vueltas': 5.5, 'peso_por_resorte': 56.9, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 6, 'peso_por_resorte': 59.8, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 6.5, 'peso_por_resorte': 62.8, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 7, 'peso_por_resorte': 65.9, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 7.5, 'peso_por_resorte': 69.2, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 8, 'peso_por_resorte': 72.7, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 8.5, 'peso_por_resorte': 76.3, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 9, 'peso_por_resorte': 80.1, 'longitud': 0.84},
    {'tipo': '20X7', 'vueltas': 9.5, 'peso_por_resorte': 84.1, 'longitud': 0.84},


   
    {'tipo': '20X8', 'vueltas': 5.5, 'peso_por_resorte': 61.5, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 6, 'peso_por_resorte': 64.6, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 6.5, 'peso_por_resorte': 67.9, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 7, 'peso_por_resorte': 71.2, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 7.5, 'peso_por_resorte': 74.8, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 8, 'peso_por_resorte': 78.5, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 8.5, 'peso_por_resorte': 82.5, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 9, 'peso_por_resorte': 86.6, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 9.5, 'peso_por_resorte': 90.9, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 10, 'peso_por_resorte': 95.5, 'longitud': 0.89},
    {'tipo': '20X8', 'vueltas': 10.5, 'peso_por_resorte': 100.3, 'longitud': 0.89},



    {'tipo': '24X7', 'vueltas': 5.5, 'peso_por_resorte': 67.9, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 6, 'peso_por_resorte': 71.3, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 6.5, 'peso_por_resorte': 74.8, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 7, 'peso_por_resorte': 78.6, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 7.5, 'peso_por_resorte': 82.5, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 8, 'peso_por_resorte': 86.6, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 8.5, 'peso_por_resorte': 90.9, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 9, 'peso_por_resorte': 95.5, 'longitud': 0.83},
    {'tipo': '24X7', 'vueltas': 9.5, 'peso_por_resorte': 100.3, 'longitud': 0.83},


   
    {'tipo': '24X8', 'vueltas': 5.5, 'peso_por_resorte': 73.3, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 6, 'peso_por_resorte': 77.0, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 6.5, 'peso_por_resorte': 80.8, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 7, 'peso_por_resorte': 84.9, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 7.5, 'peso_por_resorte': 89.1, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 8, 'peso_por_resorte': 93.6, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 8.5, 'peso_por_resorte': 98.3, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 9, 'peso_por_resorte': 103.2, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 9.5, 'peso_por_resorte': 108.3, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 10, 'peso_por_resorte': 113.7, 'longitud': 1.07},
    {'tipo': '24X8', 'vueltas': 10.5, 'peso_por_resorte': 119.4, 'longitud': 1.07},


   
    {'tipo': '28X7', 'vueltas': 5.5, 'peso_por_resorte': 83.1, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 6, 'peso_por_resorte': 87.2, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 6.5, 'peso_por_resorte': 91.6, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 7, 'peso_por_resorte': 96.2, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 7.5, 'peso_por_resorte': 101.0, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 8, 'peso_por_resorte': 106.0, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 8.5, 'peso_por_resorte': 111.3, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 9, 'peso_por_resorte': 116.9, 'longitud': 1.19},
    {'tipo': '28X7', 'vueltas': 9.5, 'peso_por_resorte': 122.7, 'longitud': 1.19},



    {'tipo': '28X8', 'vueltas': 5.5, 'peso_por_resorte': 89.8, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 6, 'peso_por_resorte': 94.3, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 6.5, 'peso_por_resorte': 99.0, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 7, 'peso_por_resorte': 104.0, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 7.5, 'peso_por_resorte': 109.2, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 8, 'peso_por_resorte': 114.6, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 8.5, 'peso_por_resorte': 120.3, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 9, 'peso_por_resorte': 126.4, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 9.5, 'peso_por_resorte': 132.7, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 10, 'peso_por_resorte': 139.3, 'longitud': 1.55},
    {'tipo': '28X8', 'vueltas': 10.5, 'peso_por_resorte': 146.3, 'longitud': 1.55},

]



def calcular_vueltas(altura_cm):
    """
    Calcula las vueltas reales del portón considerando
    el cambio de sistema arriba de 3.00 m
    """

    if altura_cm <= 300:
        vueltas_reales = altura_cm / 30.5
    else:
        vueltas_reales = altura_cm / 43

    # Precarga obligatoria
    vueltas_reales += 0.5

    # Normalización mecánica:
    # 0.00 – 0.24 → .0
    # 0.25 – 0.74 → .5
    # 0.75 – 0.99 → siguiente entero
    entero = int(vueltas_reales)
    decimal = vueltas_reales - entero

    if decimal < 0.25:
        vueltas_finales = float(entero)
    elif decimal < 0.75:
        vueltas_finales = entero + 0.5
    else:
        vueltas_finales = float(entero + 1)

    return round(vueltas_finales, 2)



def normalizar_vueltas(vueltas):
    """
    Regla mecánica correcta:
    0.00–0.24 → baja
    0.25–0.74 → .5
    0.75–0.99 → sube
    """
    base = int(vueltas)
    dec = vueltas - base

    if dec < 0.25:
        return float(base)
    elif dec < 0.75:
        return base + 0.5
    else:
        return float(base + 1)

#-----------------------------------------13/03/2026 prioridad de combinación-------------------------------------
def prioridad_combinacion(c):
    """
    Define jerarquía de combinaciones:
    1 = dos resortes iguales
    2 = dos resortes diferentes
    3 = cualquier otra combinación
    """

    if c["cantidad"] == 2:
        r1 = c["resortes"][0]["tipo"]
        r2 = c["resortes"][1]["tipo"]

        if r1 == r2:
            return 1
        else:
            return 2

    return 3


#-----------------------------------------04/02/2026-------------------------------
def encontrar_combinaciones_resortes(peso_objetivo, vueltas_objetivo, resortes, tolerancia=4, ancho=None): #se agrega el ancho en las variables de la función.
    """
    Devuelve TODAS las combinaciones posibles dentro de la tolerancia.
    Incluye combinaciones de 1, 2 y 3 resortes.
    """

    resultados = []

    resortes_vuelta = [r for r in resortes if r['vueltas'] == vueltas_objetivo]

    if not resortes_vuelta:
        return resultados

    # 1 resorte
    for r in resortes_vuelta:
        peso_total = r['peso_por_resorte']
        diferencia = abs(peso_total - peso_objetivo)
        if ancho: #valida la longitud de resortes
            if r['longitud'] > (ancho - 0.50): #valida la longitud de resortes
                continue #valida la longitud de resortes
        if diferencia <= tolerancia:
            resultados.append({
                "resortes": [r],
                "cantidad": 1,
                "peso_total": round(peso_total, 2),
                "diferencia": round(diferencia, 2)
            })


    # 2 resortes (permitir iguales y diferentes)
    for r1, r2 in itertools.combinations_with_replacement(resortes_vuelta, 2):
        peso_total = r1['peso_por_resorte'] + r2['peso_por_resorte']
        diferencia = abs(peso_total - peso_objetivo)
        #para validar la sumatoria de la longitud de los resortes
        long_total = r1['longitud'] + r2['longitud']
        if ancho:
            if long_total > (ancho - 0.50):
                continue
        #para validar la sumatoria de la longitud de los resortes

        if diferencia <= tolerancia:
            resultados.append({
                "resortes": [r1, r2],
                "cantidad": 2,
                "peso_total": round(peso_total, 2),
                "diferencia": round(diferencia, 2)
            })


    # 3 resortes
    for combo in itertools.combinations_with_replacement(resortes_vuelta, 3):
        peso_total = sum(r['peso_por_resorte'] for r in combo)
        diferencia = abs(peso_total - peso_objetivo)
        #para validar la sumatoria de la longitud de los resortes
        long_total = sum(r['longitud'] for r in combo)
        if ancho:
            if long_total > (ancho - 0.50):
                continue
        #para validar la sumatoria de la longitud de los resortes
        if diferencia <= tolerancia:
            resultados.append({
                "resortes": list(combo),
                "cantidad": 3,
                "peso_total": round(peso_total, 2),
                "diferencia": round(diferencia, 2)
            })

    #13/03/2026 ordena por jerarquia 2 resortes iguales y luego peso
    resultados.sort(key=lambda x: (prioridad_combinacion(x), x["diferencia"]))
    # ordenar por mejor ajuste
    # resultados.sort(key=lambda x: x["diferencia"]) #cometada el 13/03/2026
    # resultados.sort(key=lambda x: (x["diferencia"], x["cantidad"])) # Ordena por menor cantidad de resortes y menor diferencia


    return resultados
#----------------------------------------------------------------------------
def seleccionar_top_resortes(peso_objetivo, vueltas_reales, resortes, limite=3, ancho=None): #se agrega el ancho en las variables de la función.
    vueltas_objetivo = normalizar_vueltas(vueltas_reales)

    combinaciones = encontrar_combinaciones_resortes(
        peso_objetivo,
        vueltas_objetivo,
        resortes,
        ancho=ancho #se agrega el ancho
    )

    return combinaciones[:limite]

#------------------------- aqui termina 04/02/2026------------------------------------------

# ============SELECCIÓN AUTOMÁTICA FINAL======================
def seleccionar_resorte_automatico(peso_objetivo, vueltas_reales, resortes):
    """
    Flujo correcto:
    1) Vueltas reales + 0.5 precarga
    2) Normalizar vueltas
    3) Buscar SOLO en esa vuelta
    4) Jerarquía:
       - 2 resortes iguales
       - 1 resorte
       - 3 resortes
    """

    # vueltas_objetivo = normalizar_vueltas(vueltas_reales + 0.5)
    vueltas_objetivo = normalizar_vueltas(vueltas_reales)

    tolerancia = 4

    resortes_vuelta = [
        r for r in resortes
        if r['vueltas'] == vueltas_objetivo
    ]

    if not resortes_vuelta:
        return None

    # ==============DOS RESORTES IGUALES====================
    #--------------Código comentado, solo permite resortes iguales-----------
    # candidatos = []
    # for r in resortes_vuelta:
    #     peso_total = r['peso_por_resorte'] * 2
    #     if abs(peso_total - peso_objetivo) <= tolerancia:
    #         candidatos.append((abs(peso_total - peso_objetivo), [r, r]))

    # if candidatos:
    #     return min(candidatos, key=lambda x: x[0])[1]
    #------------------------------------------------------------------------
    candidatos = []

    for r1, r2 in itertools.combinations_with_replacement(resortes_vuelta, 2):
        peso_total = r1['peso_por_resorte'] + r2['peso_por_resorte']
        diferencia = abs(peso_total - peso_objetivo)

        if diferencia <= tolerancia:
            candidatos.append((diferencia, [r1, r2]))

    if candidatos:
        return min(candidatos, key=lambda x: x[0])[1]

    # ==============UN SOLO RESORTE=====================
    for r in resortes_vuelta:
        if abs(r['peso_por_resorte'] - peso_objetivo) <= tolerancia:
            return [r]

    # ===================TRES RESORTES==================
    for combo in itertools.combinations_with_replacement(resortes_vuelta, 3):
        peso_total = sum(r['peso_por_resorte'] for r in combo)
        if abs(peso_total - peso_objetivo) <= tolerancia:
            return list(combo)

    return None

# ================RUTA PRINCIPAL========================
# @resortes_blueprint.route('/', methods=['GET', 'POST'])
# def index():
#     tipos_unicos = {r['tipo'] for r in resortes}

#     if request.method == 'POST':
#         peso = float(request.form['peso'])
#         altura_m = float(request.form['altura'])
#         altura_cm = altura_m * 100

#         vueltas_reales = calcular_vueltas(altura_cm)

#         seleccion = seleccionar_resorte_automatico(
#             peso,
#             vueltas_reales,
#             resortes
#         )

#         return render_template(
#             'resultados.html',
#             seleccion=seleccion,
#             peso=peso,
#             altura=altura_m,
#             vueltas=round(vueltas_reales, 2)
#         )

#     return render_template('resortes.html', tipos_unicos=tipos_unicos)


#codigo agregado para que funcione la calculadora de herrajes de manera indepoendiente. 
from collections import defaultdict

@resortes_blueprint.route('/', methods=['GET', 'POST'])
def index():
    tipos_unicos = sorted({r['tipo'] for r in resortes})

    if request.method == 'POST':
        peso = float(request.form['peso'])
        altura_m = float(request.form['altura'])
        altura_cm = altura_m * 100

        vueltas_reales = calcular_vueltas(altura_cm)

        #  AQUÍ USAMOS MODO "CALCULADORA MANUAL" (TODAS LAS OPCIONES)
        combinaciones = encontrar_combinaciones_resortes(
            peso,
            # normalizar_vueltas(vueltas_reales), #se comenta debido a que ya se estan normalizando las bueltas en la linea 483
            vueltas_reales,  # uso directo en las vueltas
            resortes
        )

        # Agrupar por número de resortes
        combinaciones_por_numero = defaultdict(list)
        # for c in combinaciones:
        #     combinaciones_por_numero[c["cantidad"]].append(c["resortes"])
        for c in combinaciones:
            combinaciones_por_numero[c["cantidad"]].append(c)


        return render_template(
            'resultados.html',
            peso=peso,
            altura=altura_m,
            vueltas=round(vueltas_reales, 2),
            combinaciones_por_numero=combinaciones_por_numero,
            tipos_unicos=tipos_unicos,
            tipos_seleccionados=tipos_unicos
        )

    return render_template('resortes.html', tipos_unicos=tipos_unicos)

#-------------------------
@resortes_blueprint.route('/filtrar_resultados', methods=['POST'])
def filtrar_resultados():
    peso = float(request.form['peso'])
    altura_m = float(request.form['altura'])
    altura_cm = altura_m * 100

    tipos_seleccionados = request.form.getlist('resortes_disponibles')

    vueltas_reales = calcular_vueltas(altura_cm)
    vueltas_objetivo = normalizar_vueltas(vueltas_reales)

    # Filtrar resortes según stock disponible
    resortes_filtrados = [
        r for r in resortes
        if r['tipo'] in tipos_seleccionados and r['vueltas'] == vueltas_objetivo
    ]

    combinaciones = encontrar_combinaciones_resortes(
        peso,
        vueltas_objetivo,
        resortes_filtrados
    )

    from collections import defaultdict
    combinaciones_por_numero = defaultdict(list)
    # for c in combinaciones:
    #     combinaciones_por_numero[c["cantidad"]].append(c["resortes"])
    for c in combinaciones:
        combinaciones_por_numero[c["cantidad"]].append(c)

    tipos_unicos = sorted({r['tipo'] for r in resortes})

    return render_template(
        'resultados.html',
        peso=peso,
        altura=altura_m,
        vueltas=round(vueltas_reales, 2),
        combinaciones_por_numero=combinaciones_por_numero,
        tipos_unicos=tipos_unicos,
        tipos_seleccionados=tipos_seleccionados
    )


@resortes_blueprint.route('/imprimir_ticket')
def imprimir_ticket():

    peso = float(request.args.get('peso'))
    altura = float(request.args.get('altura'))
    combo_index = int(request.args.get('combo'))

    altura_cm = altura * 100
    vueltas_reales = calcular_vueltas(altura_cm)

    combinaciones = encontrar_combinaciones_resortes(
        peso,
        vueltas_reales,
        resortes
    )

    if combo_index >= len(combinaciones):
        return "Error: combinación no válida", 400

    combo = combinaciones[combo_index]

    # Formatear para el ticket
    resortes_ticket = []
    for r in combo["resortes"]:
        resortes_ticket.append({
            "tipo": r["tipo"],
            "vueltas": r["vueltas"],
            "peso": r["peso_por_resorte"]
        })

    return render_template(
        'ticket.html',
        peso=peso,
        altura=altura,
        resortes=resortes_ticket
    )
