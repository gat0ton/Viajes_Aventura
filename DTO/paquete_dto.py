class PaqueteDTO:
    def __init__(
        self,
        id_paquete,
        nombre,
        fecha_inicio,
        fecha_fin,
        cupos_disponibles,
        costo_total,
        estado,
        motivo_rechazo=None,
        activo=True,
        destinos=None,
    ):
        self.id_paquete = id_paquete
        self.nombre = nombre
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.cupos_disponibles = cupos_disponibles
        self.costo_total = costo_total
        self.estado = estado
        self.motivo_rechazo = motivo_rechazo
        self.activo = activo
        self.destinos = list(destinos or [])
