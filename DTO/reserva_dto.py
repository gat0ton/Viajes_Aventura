class ReservaDTO:
    def __init__(
        self,
        id_reserva,
        id_cliente,
        id_paquete,
        fecha_emision,
        moneda_usuario,
        monto_local,
        tasa_usd,
        monto_usd,
        estado,
        nombre_paquete=None,
        nombre_cliente=None,
        correo_cliente=None,
        fecha_inicio=None,
        fecha_fin=None,
    ):
        self.id_reserva = id_reserva
        self.id_cliente = id_cliente
        self.id_paquete = id_paquete
        self.fecha_emision = fecha_emision
        self.moneda_usuario = moneda_usuario
        self.monto_local = monto_local
        self.tasa_usd = tasa_usd
        self.monto_usd = monto_usd
        self.estado = estado
        self.nombre_paquete = nombre_paquete
        self.nombre_cliente = nombre_cliente
        self.correo_cliente = correo_cliente
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
