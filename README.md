# SantiDelivery System

Aplicación web ligera para gestión de entregas con roles de administrador y repartidor.

## Características
- Inicio de sesión con roles Admin y Delivery.
- Panel de administración con métricas, creación de órdenes, asignación de repartidores y cambio de estados.
- Vista optimizada para móvil para repartidores con actualización rápida de estados.
- Base de datos SQLite inicializada automáticamente con usuarios demo.

## Requisitos
- Python 3.11+
- Dependencias del archivo `requirements.txt`.

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso
Ejecuta el servidor de desarrollo:
```bash
FLASK_APP=app flask run --debug
```

Usuarios de prueba:
- Admin: `admin` / `admin123`
- Delivery: `delivery` / `delivery123`

La base de datos SQLite (`app/santi_delivery.db`) se crea y llena con los usuarios demo al iniciar la app.

## Estados de orden
- `pending` → `assigned` → `picked_up` → `delivered`
- En cualquier punto puede marcarse como `cancelled` según permisos.

## Estructura
- `app/__init__.py`: configuración de Flask y base de datos.
- `app/models.py`: modelos de usuario y orden más siembra inicial.
- `app/routes.py`: vistas, lógica de autenticación y dashboards.
- `app/templates/`: plantillas HTML.
- `app/static/styles.css`: estilos básicos y responsivos.

## Desarrollo futuro
- Agregar autenticación basada en tokens o SSO.
- Historial de eventos por orden y notificaciones push.
