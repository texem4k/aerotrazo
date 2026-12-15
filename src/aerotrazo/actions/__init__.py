"""Acciones del usuario: traducen gestos en cambios del estado y del documento.

Contrato común: update(events: list[GestureEvent], state: AppState) -> None, una vez
por fotograma y también sin manos (events vacío), para poder cerrar lo que esté a medias.
"""
