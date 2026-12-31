"""FastAPI dependencies (injected per request, easy to override in tests)."""

from typing import Annotated

from fastapi import Depends, Request

from sdc.config import Settings
from sdc.repository import DataRepository
from sdc.triage import Triager, get_triager


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_repository(settings: Annotated[Settings, Depends(get_app_settings)]) -> DataRepository:
    return DataRepository(settings.data_dir)


def get_triager_dep(settings: Annotated[Settings, Depends(get_app_settings)]) -> Triager:
    if settings.triage_engine == "bedrock":
        return get_triager(
            "bedrock", model_id=settings.bedrock_model_id, region=settings.aws_region
        )
    return get_triager("rules")


RepoDep = Annotated[DataRepository, Depends(get_repository)]
TriagerDep = Annotated[Triager, Depends(get_triager_dep)]
