class DestinoDTO:
    def __init__(
        self,
        id_destino,
        nombre,
        descripcion,
        ubicacion,
        costo_base,
        activo=True,
    ):
        self.id_destino = id_destino
        self.nombre = nombre
        self.descripcion = descripcion
        self.ubicacion = ubicacion
        self.costo_base = costo_base
        self.activo = activo
