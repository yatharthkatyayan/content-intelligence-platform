from .analysis_proxy import router as analysis_proxy_router
from .main import app
from .review_artifacts import router as review_artifact_router
from .multiplane_depth_travel import router as multiplane_depth_travel_router
from .cinematic_multiplane import router as cinematic_multiplane_router
from .word_multiplane import router as word_multiplane_router
from .asset_library import router as asset_library_router
from .battle_foreground_multiplane import router as lanka_foreground_router
from .lanka_premium_arrow_volley import router as lanka_premium_arrow_router
from .lanka_premium_arrow_volley_r2 import router as lanka_premium_arrow_r2_router


app.include_router(analysis_proxy_router)
app.include_router(review_artifact_router)
app.include_router(multiplane_depth_travel_router)
app.include_router(cinematic_multiplane_router)
app.include_router(word_multiplane_router)
app.include_router(asset_library_router)
app.include_router(lanka_foreground_router)
app.include_router(lanka_premium_arrow_router)
app.include_router(lanka_premium_arrow_r2_router)

