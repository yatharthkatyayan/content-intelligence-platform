from .analysis_proxy import router as analysis_proxy_router
from .main import app


app.include_router(analysis_proxy_router)

