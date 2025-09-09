from ninja import Router

router = Router()


@router.get("/", auth=None, summary="Health check endpoint")
def health_check(request):
    return {"status": "ok"}


@router.get("/exception", auth=None, summary="Endpoint that raises an exception to test Sentry")
def trigger_exception(request):
    # sourcery skip: raise-specific-error
    raise Exception("This is a test exception for Sentry!")
