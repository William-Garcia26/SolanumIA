"""Bound the diagnosis request stream before multipart parsing."""

from starlette.formparsers import MultiPartException
from starlette.responses import JSONResponse

# Bounds multipart headers, boundaries and optional text as well as file bytes.
MULTIPART_OVERHEAD_BYTES = 64 * 1024


class DiagnosisBodyLimit:
    def __init__(self, app, settings):
        self.app = app
        self.settings = settings

    async def __call__(self, scope, receive, send):
        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"] != f"{self.settings.api_v1_prefix}/diagnoses"
        ):
            await self.app(scope, receive, send)
            return

        limit = self.settings.image_max_bytes + MULTIPART_OVERHEAD_BYTES
        received = 0
        exceeded = False
        sent_rejection = False

        async def limited_receive():
            nonlocal received, exceeded
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > limit:
                    exceeded = True
                    # Starlette closes multipart temporary files on parser errors.
                    raise MultiPartException("Request body too large")
            return message

        async def limited_send(message):
            nonlocal sent_rejection
            if exceeded:
                if not sent_rejection:
                    sent_rejection = True
                    response = JSONResponse(
                        status_code=413,
                        content={
                            "error": {
                                "code": "request_too_large",
                                "message": "La solicitud supera el tama\u00f1o permitido.",
                                "details": {},
                            }
                        },
                    )
                    await response(scope, receive, send)
                return
            await send(message)

        await self.app(scope, limited_receive, limited_send)
