"""TransformAction: mueve, escala y rota el trazo seleccionado.

Dependencias: config, app_state, model (document, transforms), detection.types.
Contrato: update(events, state), según actions/__init__.py.
Notas:
- Una mano en SELECT desplaza; dos escalan (distancia) y rotan (ángulo).
- Guardar trazo y manos al empezar y transformar siempre desde ese original, para no
  acumular errores. Reiniciar la referencia si cambia el número de manos.
- Actualiza con Document.replace_stroke: el id no cambia.
- Escalar no cambia el grosor: se conserva el Brush del trazo.
- Pendiente: qué hacer si el trazo sale del área de dibujo.
"""
