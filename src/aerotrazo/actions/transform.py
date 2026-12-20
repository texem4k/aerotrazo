"""TransformAction: mueve, escala y rota el trazo seleccionado.

Dependencias: config, app_state, model (document, transforms), detection.types.
Contrato: update(events, state), según actions/__init__.py.
Notas:
- Una mano en SELECT desplaza; dos escalan (distancia) y rotan (ángulo).
- Guardar trazo, manos y pivote al empezar y transformar siempre desde ese original, para
  no acumular errores ni desplazar el pivote. Reiniciar la referencia si cambia el número
  de manos.
- Si la distancia inicial entre manos es casi 0, no escalar: el factor no sería fiable.
- Actualiza con Document.replace_stroke: el id no cambia.
- Escalar no cambia el grosor: se conserva el Brush del trazo.
- Pendiente: qué hacer si el trazo sale del área de dibujo.
"""
