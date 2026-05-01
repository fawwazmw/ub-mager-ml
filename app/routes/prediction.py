from fastapi import APIRouter

router = APIRouter()


@router.post("/predict/demand")
async def predict_demand():
    # TODO: implement demand prediction
    return {"message": "not implemented"}


@router.post("/predict/surge")
async def predict_surge():
    # TODO: implement surge prediction
    return {"message": "not implemented"}
