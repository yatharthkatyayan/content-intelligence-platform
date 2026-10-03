from .analysis_proxy import router as analysis_proxy_router
from .main import app
from .review_artifacts import router as review_artifact_router


app.include_router(analysis_proxy_router)
app.include_router(review_artifact_router)

