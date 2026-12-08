from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class Sex(Enum):
    MALE = "male"
    FEMALE = "female"
    MIXED = "mixed"
    NOT_REPORTED = "not reported"


class AgeGroup(Enum):
    CHILDREN = "children"
    YOUNG = "young"
    MIDDLE = "middle-aged"
    OLDER = "older"
    MIXED = "mixed"
    NOT_REPORTED = "not reported"


class TrainingStatus(Enum):
    UNTRAINED = "untrained"
    TRAINED = "trained"
    MIXED = "mixed"
    NOT_REPORTED = "not reported"


class Result(Enum):
    BETTER = "better"
    NO_DIFFERENCE = "no difference"
    WORSE = "worse"
    UNCLEAR = "unclear"
    NOT_MEASURED = "not measured"


class DoseUnit(Enum):
    G_DAY = "g/day"
    G_KG_DAY = "g/kg/day"


class CoSupplement(Enum):
    NONE = "none"
    PROTEIN = "protein or amino acids"
    CARBS = "carbohydrates"
    HMB = "HMB"
    CAFFEINE = "caffeine"
    MULTIPLE = "multiple"
    OTHER = "other"


class Measure(Enum):
    LEAN_MASS = "lean mass"
    FAT_FREE_MASS = "fat-free mass"
    MUSCLE_MASS = "muscle mass"
    THICKNESS = "muscle thickness"
    CSA = "cross-sectional area"
    OTHER = "other"


class Unit(Enum):
    KG = "kg"
    PERCENT = "%"
    CM = "cm"
    MM = "mm"
    CM2 = "cm2"
    OTHER = "other"


class MuscleOutcome(BaseModel):
    """One muscle size result from the abstract. Numbers are copied, not calculated."""

    measure: Measure = Field(description="What was measured, not body weight or fat")

    unit: Optional[Unit] = Field(default=None, description="Unit of the change numbers, empty if there are no numbers")

    creatine_change: Optional[float] = Field(default=None, description="Change in the creatine group (after minus before), only if written", examples=[2.2])

    control_change: Optional[float] = Field(default=None, description="Change in the control group (after minus before), only if written", examples=[0.9])

    result: Result = Field(description="Effect of creatine on this outcome compared with control")


class CreatineStudy(BaseModel):
    """Information about a study on creatine and muscle growth."""

    sample_size: Optional[int] = Field(
        default=None, description="Total number of participants, if written", examples=[24])

    sex: Sex = Field(description="Sex of the participants")

    age_group: AgeGroup = Field(
        description="Children are under 18, young 18-39, middle-aged 40-59, older 60+")

    training_status: TrainingStatus = Field(
        description="Were the participants trained before the study")

    creatine_dose: Optional[float] = Field(
        default=None, description="Daily dose after the loading phase. If there was only loading, use that dose", examples=[5, 0.1])

    dose_unit: Optional[DoseUnit] = Field(
        default=None, description="Unit of the dose, empty if there is no dose")

    loading_phase: Optional[bool] = Field(
        default=None, description="True if there was a loading phase (about 20 g/day for a few days), False if the dose is written without it")

    duration_weeks: Optional[float] = Field(
        default=None, description="How long creatine was taken, converted to weeks", examples=[12])

    co_supplement: CoSupplement = Field(
        description="Other supplement taken with creatine, placebo does not count")

    creatine_isolated: Optional[bool] = Field(
        default=None, description="True if creatine is the only difference between the groups, empty if there is no control group")

    muscle_result: Result = Field(
        description="""Effect of creatine on muscle size or lean mass compared with control, numbers are not needed.
        If there is no control group, compare with the start of the study.
        If both groups improved the same, it is 'no difference'.
        Use 'not measured' if there is no result about muscle size, strength and body weight do not count.""")

    muscle_evidence: Optional[str] = Field(
        default=None, description="Sentence from the abstract that supports muscle_result")

    fat_result: Result = Field(description="Effect of creatine on body fat compared with control, less fat is better")

    body_mass_increased: Optional[bool] = Field(
        default=None, description="Did body mass increase with creatine, empty if not mentioned")

    outcomes: list[MuscleOutcome] = Field(
        description="All muscle size results, also the ones without numbers. Empty list if there are none")
