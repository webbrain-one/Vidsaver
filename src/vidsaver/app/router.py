from dataclasses import dataclass
from enum import Enum


class Route(Enum):
    HOME = "home"
    DOWNLOADS = "downloads"
    PLAYER = "player"
    SETTINGS = "settings"


@dataclass(frozen=True)
class RouteState:
    route: Route = Route.HOME
    data: object = None


NAV_ROUTES = (Route.HOME, Route.DOWNLOADS, Route.SETTINGS)
