from app.routes.dashboard import dashboard_bp
from app.routes.invoices import invoices_bp
from app.routes.pages import pages_bp
from app.routes.parties import parties_bp
from app.routes.reports import reports_bp
from app.routes.transport import transport_bp
from app.routes.vehicles import vehicles_bp

__all__ = [
    "dashboard_bp",
    "invoices_bp",
    "pages_bp",
    "parties_bp",
    "reports_bp",
    "transport_bp",
    "vehicles_bp",
]
