# fontes/ — de dónde viene el texto

`rv1909-actualizada/` es una copia exacta (09/12/2026) de la carpeta `actualizada/` del proyecto
**Reina-Valera 1909 — Ortografía actualizada**:
https://github.com/RomuloCSR/reina-valera-1909-ortografia-actualizada

- Texto: Santa Biblia Reina-Valera 1909, de dominio público (original en eBible.org:
  https://ebible.org/find/details.php?id=spaRV1909). En ese proyecto solo se puso al día la ortografía;
  las palabras y el sentido son los de 1909.
- Licencia: CC0 1.0 (dominio público). Cualquiera puede copiar, usar y publicar sin pedir permiso.
- Este sitio **no cambia nada** del texto. `scripts/verificar_site.py` compara cada versículo del sitio,
  byte a byte, con `rv1909-ortografia-actualizada_vpl.txt` (31 102 líneas, 18 versículos vacíos en la fuente).

| Archivo | Qué es | Lo usa |
|---|---|---|
| `rv1909-actualizada/rv1909-ortografia-actualizada_vpl.txt` | un versículo por línea: `GEN 1:1 texto` | el generador y el verificador (fuente única) |
| `rv1909-actualizada/json/NN-XXX.json` | 66 archivos, lista de `{"cap", "vers", "texto"}` | copia de referencia (para las apps de la etapa 2) |
| `rv1909-actualizada/txt/NN-Libro.txt` | 66 archivos, `cap:vers texto` | copia de referencia |

Para actualizar: vuelva a copiar la carpeta `actualizada/` de ese proyecto aquí y siga el README (pasos 1 a 4).
