"""Skracena sema za IE iz sazetaka o kreatinu (stil: nap2026/llms/IE_with_LangChain.ipynb)."""
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class StudyType(Enum):
    RANDOMIZED = "randomized trial"
    OTHER_TRIAL = "non-randomized trial"
    REVIEW = "review or meta-analysis"
    OTHER = "other"


class Effect(Enum):
    FAVORS_CREATINE = "favors creatine"
    NO_DIFFERENCE = "no significant difference"
    FAVORS_CONTROL = "favors control"
    NO_CONTROL_GROUP = "no control group"
    UNCLEAR = "unclear"
    NOT_MEASURED = "not measured"


class CreatineStudy(BaseModel):
    """Information about one study of creatine supplementation and muscle mass, extracted from its abstract."""

    study_type: StudyType = Field(
        description="Type of the study, as stated or clearly implied.", examples=[StudyType.RANDOMIZED])
    is_eligible: bool = Field(
        description="True only if the study has its own human participants who took creatine AND a muscle-size outcome was measured (lean mass, fat-free mass, muscle mass, thickness, cross-sectional area). False for reviews, animal/cell studies and protocols without results.",
        examples=[True])
    sample_size: Optional[int] = Field(
        default=None, description="Total number of participants, only if stated. Do not add up groups.", examples=[24])
    population: Optional[str] = Field(
        default=None, description="Short literal description of the participants: age, sex, training or health status.",
        examples=["resistance-trained young men"])
    creatine_dose: Optional[str] = Field(
        default=None, description="Creatine dose exactly as written, including any loading phase.",
        examples=["20 g/day for 5 days, then 5 g/day", "0.1 g/kg/day"])
    co_supplement: Optional[str] = Field(
        default=None, description="Other supplement given together with creatine, if any. Not the placebo.",
        examples=["whey protein"])
    duration_weeks: Optional[float] = Field(
        default=None, description="Total intervention duration in weeks (convert: 7 days = 1 week, 1 month = 4.3 weeks).",
        examples=[12])
    resistance_training: Optional[bool] = Field(
        default=None, description="True if participants did resistance training during the study, False if stated they did not, empty if not stated.",
        examples=[True])
    muscle_outcome: Optional[str] = Field(
        default=None, description="Main muscle-size outcome as named in the text. If several, take the whole-body one first.",
        examples=["lean body mass"])
    measurement_method: Optional[str] = Field(
        default=None, description="How that outcome was measured, if stated.", examples=["DXA", "ultrasound"])
    creatine_change: Optional[str] = Field(
        default=None, description="Change of that outcome in the creatine group, literal number with unit, only if stated. Never compute it.",
        examples=["+2.2 kg"])
    control_change: Optional[str] = Field(
        default=None, description="Change of that outcome in the control/placebo group, literal number with unit, only if stated. Never compute it.",
        examples=["+0.9 kg"])
    effect: Effect = Field(
        description="Creatine vs control effect on that muscle outcome, as reported by the authors. 'not measured' if there is no muscle-size outcome.",
        examples=[Effect.FAVORS_CREATINE])
    evidence: Optional[str] = Field(
        default=None, description="One sentence copied verbatim from the abstract that supports the effect.")
