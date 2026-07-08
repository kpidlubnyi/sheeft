from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Type, Union

from pydantic import BaseModel, RootModel
from sqlalchemy import ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

from enums import (
    BikesAllowedType,
    DropOffType,
    ExceptionType,
    LocationType,
    PickupType,
    RouteType,
    TransferType,
    WheelchairAccessibleType,
    WheelchairBoardingType,
)

##### OWN ANNOTATIONS #####

int_pk = Annotated[int, mapped_column(primary_key=True)]
timestamp = Annotated[datetime, mapped_column(server_default=func.now())]
time_plus = Annotated[str, mapped_column(String(8))]
rgb_color = Annotated[str, mapped_column(String(6))]
shape_coordinate = Annotated[Decimal, mapped_column(Numeric(precision=17, scale=15))]
stop_coordinate = Annotated[Decimal, mapped_column(Numeric(precision=13, scale=11))]

##### TABLE META #####

class PydanticJSONB(TypeDecorator):
    impl = JSONB
    cache_ok = True

    def __init__(self, pydantic_model: Type[BaseModel] = None, **kwargs): #type: ignore
        kwargs.pop('astext_type', None)
        super().__init__(**kwargs)
        self.model = pydantic_model

    def process_bind_param(self, value, dialect):
        if not value:
            return None
        if isinstance(value, BaseModel):
            return value.model_dump()
        return value

    def process_result_value(self, value, dialect):
        if not value:
            return None
        if self.model:
            return self.model.model_validate(value)
        return value


class KM_StopMeta(BaseModel):
    carrier_type: Literal["KM"] = "KM"
    location_type: LocationType
    parent_station: int | None
    stop_timezone: str | None
    country: str | None
    plk_secondary_id: int | None


class WTP_StopMeta(BaseModel):
    carrier_type: Literal["WTP"] = "WTP"
    stop_code: str | None
    platform_code: int | None
    location_type: LocationType
    parent_station: str | None
    wheelchair_boarding: WheelchairBoardingType
    zone_id: str
    stop_name_stem: str | None
    town_name: str | None
    street_name: str | None


class WKD_StopMeta(BaseModel):
    carrier_type: Literal["WKD"] = "WKD"
    stop_code: str | None
    wheelchair_boarding: WheelchairBoardingType


class KM_StopTimesMeta(BaseModel):
    carrier_type: Literal["KM"] = "KM"
    shape_dist_traveled: float | None
    pickup_type: PickupType
    drop_off_type: DropOffType
    platform: str | None
    track: str | None
    plk_category_code: str | None
    plk_sequence: float | None


class WTP_StopTimesMeta(BaseModel):
    carrier_type: Literal["WTP"] = "WTP"
    pickup_type: PickupType
    drop_off_type: DropOffType
    shape_dist_traveled: float


class WKD_StopTimesMeta(BaseModel):
    carrier_type: Literal["WKD"] = "WKD"


class KM_TripMeta(BaseModel):
    plk_category_code: str | None
    plk_train_number: str | None
    plk_train_name: str | None


class WTP_TripMeta(BaseModel):
    exceptional: int | None # bool
    wheelchair_accessible: WheelchairAccessibleType
    block_id: str | None
    block_short_name: str | None
    variant_code: str | None
    fleet_type: str | None


class WKD_TripMeta(BaseModel):
    wheelchair_accessible: WheelchairAccessibleType
    bikes_allowed: BikesAllowedType


StopMeta = RootModel[Union[KM_StopMeta, WTP_StopMeta, WKD_StopMeta]]
StopTimeMeta = RootModel[Union[KM_StopTimesMeta, WTP_StopTimesMeta, WKD_StopTimesMeta]]
TripMeta = RootModel[Union[KM_TripMeta, WTP_TripMeta, WKD_TripMeta]]


##### TABLES / MODELS #####

class Base(DeclarativeBase):
    pass


class Agencies(Base):
    __tablename__ = "Agencies"

    agency_id: Mapped[str] = mapped_column(String(3), primary_key=True)
    agency_name: Mapped[str] = mapped_column(String(64))


class CalendarDates(Base):
    __tablename__ = "CalendarDates"

    id: Mapped[int_pk]

    agency_id = mapped_column(ForeignKey("Agencies.agency_id", ondelete="CASCADE"))
    date: Mapped[str] = mapped_column(String(8))
    service_id: Mapped[str] = mapped_column(String(14))
    exception_type: Mapped[ExceptionType] = mapped_column(Integer)


class Routes(Base):
    __tablename__ = "Routes"

    route_id: Mapped[str] = mapped_column(String(16), primary_key=True)

    agency_id = mapped_column(ForeignKey("Agencies.agency_id", ondelete="CASCADE"))
    route_short_name: Mapped[str] = mapped_column(String(8))
    route_long_name: Mapped[str] = mapped_column(String(64))
    route_type: Mapped[RouteType] = mapped_column(Integer)
    route_color: Mapped[rgb_color]
    route_text_color: Mapped[rgb_color]


class Shapes(Base):
    __tablename__ = "Shapes"

    shape_id: Mapped[str] = mapped_column(
        String(8),
        primary_key=True
    )
    shape_pt_sequence: Mapped[int] = mapped_column(
        Integer(),
        primary_key=True
    )

    agency_id = mapped_column(ForeignKey("Agencies.agency_id", ondelete="CASCADE"))
    shape_pt_lan: Mapped[shape_coordinate]
    shape_pt_lon: Mapped[shape_coordinate]


class Stops(Base):
    __tablename__ = "Stops"

    agency_id = mapped_column(
        ForeignKey("Agencies.agency_id", ondelete="CASCADE"),
        primary_key=True
    )
    stop_id: Mapped[str] = mapped_column(
        String(16),
        primary_key=True
    )

    stop_name: Mapped[str] = mapped_column(String(64))
    stop_lat: Mapped[stop_coordinate]
    stop_lon: Mapped[stop_coordinate]
    meta: Mapped[StopMeta] = mapped_column(PydanticJSONB(StopMeta))


class Trips(Base):
    __tablename__ = "Trips"

    trip_id: Mapped[str] = mapped_column(String(64), primary_key=True)

    agency_id = mapped_column(ForeignKey("Agencies.agency_id", ondelete="CASCADE"))
    route_id = mapped_column(ForeignKey("Routes.route_id", ondelete="CASCADE"))
    service_id: Mapped[str] = mapped_column(String(14))
    trip_headsign: Mapped[str] = mapped_column(String(64))
    trip_short_name: Mapped[str | None] = mapped_column(String(16), nullable=True)
    direction_id: Mapped[int | None]
    shape_id: Mapped[str | None] = mapped_column(String(8), index=True)
    meta: Mapped[TripMeta] = mapped_column(PydanticJSONB(TripMeta))

    shapes: Mapped[list["Shapes"]] = relationship(
            "Shapes",
            primaryjoin="Trips.shape_id == Shapes.shape_id",
            foreign_keys=[shape_id],
            viewonly=True
        )


class Transfers(Base):
    __tablename__ = "Transfers"

    id: Mapped[int_pk]
    agency_id: Mapped[str] = mapped_column(ForeignKey("Agencies.agency_id", ondelete="CASCADE"))

    from_stop_id: Mapped[str] = mapped_column(String(64))
    to_stop_id: Mapped[str] = mapped_column(String(64))

    from_trip_id: Mapped[str | None] = mapped_column(ForeignKey("Trips.trip_id", ondelete="CASCADE"), nullable=True)
    to_trip_id: Mapped[str | None] = mapped_column(ForeignKey("Trips.trip_id", ondelete="CASCADE"), nullable=True)

    transfer_type: Mapped[TransferType] = mapped_column(Integer)

    __table_args__ = (
        ForeignKeyConstraint(
            [ "agency_id", "from_stop_id",],
            ["Stops.agency_id", "Stops.stop_id",],
            ondelete="CASCADE"
        ),
        ForeignKeyConstraint(
            [ "agency_id", "to_stop_id"],
            [ "Stops.agency_id", "Stops.stop_id",],
            ondelete="CASCADE"
        ),
    )


class Frequencies(Base):
    __tablename__ = "Frequencies"

    id: Mapped[int_pk]

    agency_id = mapped_column(ForeignKey("Agencies.agency_id", ondelete="CASCADE"))
    trip_id = mapped_column(ForeignKey("Trips.trip_id", ondelete="CASCADE"))
    start_time: Mapped[time_plus]
    end_time: Mapped[time_plus]
    headway_secs: Mapped[int]
    exact_times: Mapped[int]


class StopTimes(Base):
    __tablename__ = "StopTimes"

    trip_id = mapped_column(ForeignKey("Trips.trip_id", ondelete="CASCADE"), primary_key=True)
    stop_sequence: Mapped[int] = mapped_column(Integer(), primary_key=True)

    agency_id = mapped_column(String(4))
    stop_id: Mapped[str] = mapped_column(String(16))
    arrival_time: Mapped[time_plus]
    departure_time: Mapped[time_plus]
    meta: Mapped[StopTimeMeta] = mapped_column(PydanticJSONB(StopTimeMeta))

    __table_args__ = (
        ForeignKeyConstraint(
            [ "agency_id", "stop_id",],
            ["Stops.agency_id", "Stops.stop_id",],
            ondelete="CASCADE"
        ),
    )
