from enum import IntEnum, StrEnum


class Agency(StrEnum):
    KM = "KM"
    WTP = "WTP"
    WKD = "WKD"


class LocationType(IntEnum):
    STOP_OR_PLATFORM = 0
    STATION = 1
    ENTRANCE_OR_EXIT = 2
    GENERIC_NODE = 3
    BOARDING_AREA = 4


class WheelchairBoardingType(IntEnum):
    NO_INFO_OR_INHERITS = 0
    POSSIBLE = 1
    NOT_POSSIBLE = 2


class WheelchairAccessibleType(IntEnum):
    NO_INFO = 0
    POSSIBLE = 1
    NOT_POSSIBLE = 2

class PickupType(IntEnum):
    REGULAR = 0
    NOT_AVAILABLE = 1
    ON_REQUEST = 3


class DropOffType(IntEnum):
    REGULAR = 0
    NOT_AVAILABLE = 1
    MUST_PHONE = 2
    ON_REQUEST = 3


class ExceptionType(IntEnum):
    ADDED = 1


class RouteType(IntEnum):
    TRAM = 0
    METRO = 1
    RAIL = 2
    BUS = 3


class BikesAllowedType(IntEnum):
    NO_INFO = 0
    ALLOWED = 1
    NOT_ALLOWED = 2


class TransferType(IntEnum):
    TIMED_BETWEEN_ROUTES = 1
