from shared.enums import ResolutionLevel


def get_resolution_level(width: int, height: int) -> ResolutionLevel:
    if width >= 7680 and height >= 4320:
        return ResolutionLevel.EIGHT_K
    elif width >= 3840 and height >= 2160:
        return ResolutionLevel.UHD  # 4K UHD
    elif width >= 2560 and height >= 1440:
        return ResolutionLevel.QHD  # 2K / WQHD
    elif width >= 1920 and height >= 1080:
        return ResolutionLevel.FHD
    elif width >= 1280 and height >= 720:
        return ResolutionLevel.HD
    else:
        return ResolutionLevel.SD
