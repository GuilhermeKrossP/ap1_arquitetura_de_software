from typing import List
from .base_platform import PlatformInterface
from .playstation import PlayStationPlatform
from .xbox import XboxPlatform

_platforms: List[PlatformInterface] = [
    PlayStationPlatform(),
    XboxPlatform(),
]

def get_all_platforms() -> List[PlatformInterface]:
    return _platforms
