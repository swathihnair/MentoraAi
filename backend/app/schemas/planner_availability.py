from datetime import datetime, time
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Weekday = Literal["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
StudyPeriod = Literal["morning", "afternoon", "evening", "night"]
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


class AvailabilityTimeSlot(BaseModel):
    start_time: time
    end_time: time

    @model_validator(mode="after")
    def validate_range(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be later than start time")
        return self


class DayAvailability(BaseModel):
    day: Weekday
    enabled: bool
    slots: list[AvailabilityTimeSlot]


class RecurringUnavailablePeriod(BaseModel):
    id: UUID
    title: str = Field(min_length=1, max_length=160)
    day: Weekday
    start_time: time
    end_time: time

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Commitment title is required")
        return normalized

    @model_validator(mode="after")
    def validate_range(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be later than start time")
        return self


class StudyAvailabilityPreferencesInput(BaseModel):
    weekly_availability: list[DayAvailability] = Field(min_length=7, max_length=7)
    recurring_unavailable_periods: list[RecurringUnavailablePeriod]
    max_daily_study_minutes: int = Field(gt=0, le=1440)
    preferred_min_session_minutes: int = Field(gt=0, le=1440)
    preferred_max_session_minutes: int = Field(gt=0, le=1440)
    break_duration_minutes: int = Field(ge=0, le=1440)
    max_continuous_study_minutes: int = Field(gt=0, le=1440)
    preferred_study_periods: list[StudyPeriod]
    revision_days_before_exam: int = Field(ge=0, le=30)
    reserve_day_before_exam: bool
    revision_sessions_per_topic: int | None = Field(default=None, ge=1, le=20)
    buffer_between_major_sessions: bool

    @field_validator("weekly_availability")
    @classmethod
    def validate_weekday_set(cls, value: list[DayAvailability]) -> list[DayAvailability]:
        days = [item.day for item in value]
        if len(set(days)) != len(WEEKDAYS) or set(days) != set(WEEKDAYS):
            raise ValueError("Availability must include each day of the week exactly once")
        for item in value:
            slots = sorted(item.slots, key=lambda slot: slot.start_time)
            for previous, current in zip(slots, slots[1:]):
                if current.start_time < previous.end_time:
                    raise ValueError(f"Availability slots overlap on {item.day}")
        return value

    @field_validator("preferred_study_periods")
    @classmethod
    def validate_unique_periods(cls, value: list[StudyPeriod]) -> list[StudyPeriod]:
        if len(value) != len(set(value)):
            raise ValueError("Preferred study periods must not be repeated")
        return value

    @model_validator(mode="after")
    def validate_preferences(self):
        if self.preferred_min_session_minutes > self.preferred_max_session_minutes:
            raise ValueError("Minimum session duration cannot exceed the maximum")
        if self.preferred_max_session_minutes > self.max_continuous_study_minutes:
            raise ValueError("Maximum session duration cannot exceed maximum continuous study time")
        if self.max_continuous_study_minutes > self.max_daily_study_minutes:
            raise ValueError("Maximum continuous study time cannot exceed the daily study limit")

        periods_by_day: dict[str, list[RecurringUnavailablePeriod]] = {}
        for period in self.recurring_unavailable_periods:
            periods_by_day.setdefault(period.day, []).append(period)
        for day, periods in periods_by_day.items():
            ordered = sorted(periods, key=lambda period: period.start_time)
            for previous, current in zip(ordered, ordered[1:]):
                if current.start_time < previous.end_time:
                    raise ValueError(f"Recurring commitments overlap on {day}")

        capacities: list[int] = []
        commitments_by_day = periods_by_day
        for day in self.weekly_availability:
            if not day.enabled:
                continue
            capacity = sum(
                (
                    slot.end_time.hour * 60 + slot.end_time.minute
                    - slot.start_time.hour * 60 - slot.start_time.minute
                )
                for slot in day.slots
            )
            blocked_minutes = sum(
                max(
                    0,
                    min(
                        slot.end_time.hour * 60 + slot.end_time.minute,
                        period.end_time.hour * 60 + period.end_time.minute,
                    )
                    - max(
                        slot.start_time.hour * 60 + slot.start_time.minute,
                        period.start_time.hour * 60 + period.start_time.minute,
                    ),
                )
                for slot in day.slots
                for period in commitments_by_day.get(day.day, [])
            )
            capacities.append(capacity - blocked_minutes)

        if not capacities or max(capacities) < self.max_daily_study_minutes:
            raise ValueError("Daily study limit cannot exceed study time available on any enabled day")
        if self.preferred_max_session_minutes > self.max_daily_study_minutes:
            raise ValueError("Maximum session duration cannot exceed the daily study limit")
        return self


class StudyAvailabilityPreferencesResponse(StudyAvailabilityPreferencesInput):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
