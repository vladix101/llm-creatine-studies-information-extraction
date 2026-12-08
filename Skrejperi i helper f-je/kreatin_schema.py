"""
IE schema for creatine RCT abstracts (NAP projekat, Tema 3).
Same style as nap2026/llms/IE_with_LangChain.ipynb:
pydantic BaseModel + Field(description, examples) + Enum,
Optional fields with default=None for anything that is literally extracted
(so the LLM leaves it empty instead of inventing a value).
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# ---------- Enums (allowed values) ----------

class StudyDesign(Enum):
    PARALLEL_RCT = "parallel RCT"
    CROSSOVER_RCT = "crossover RCT"
    NON_RANDOMIZED = "non-randomized controlled"
    SINGLE_GROUP = "single-group pre-post"
    OBSERVATIONAL = "observational"
    CASE_STUDY = "case study"
    OTHER = "other"


class TrainingStatus(Enum):
    UNTRAINED = "untrained"
    RECREATIONALLY_ACTIVE = "recreationally active"
    TRAINED = "trained"
    ATHLETES = "athletes"
    NOT_REPORTED = "not reported"


class Sex(Enum):
    MALE = "male"
    FEMALE = "female"
    MIXED = "mixed"
    NOT_REPORTED = "not reported"


class OutcomeMeasure(Enum):
    LEAN_BODY_MASS = "lean body mass"
    FAT_FREE_MASS = "fat-free mass"
    SKELETAL_MUSCLE_MASS = "skeletal muscle mass"
    MUSCLE_THICKNESS = "muscle thickness"
    CROSS_SECTIONAL_AREA = "muscle cross-sectional area"
    MUSCLE_FIBER_AREA = "muscle fiber area"
    BODY_MASS = "total body mass"
    OTHER = "other"


class MeasurementMethod(Enum):
    DXA = "DXA"
    BIA = "BIA"
    SKINFOLDS = "skinfolds"
    HYDROSTATIC = "hydrostatic weighing"
    AIR_DISPLACEMENT = "air displacement plethysmography"
    ULTRASOUND = "ultrasound"
    MRI = "MRI"
    CT = "CT"
    BIOPSY = "muscle biopsy"
    OTHER = "other"
    NOT_REPORTED = "not reported"


class EffectDirection(Enum):
    FAVORS_CREATINE = "favors creatine"
    NO_DIFFERENCE = "no significant difference"
    FAVORS_CONTROL = "favors control"
    NO_CONTROL_GROUP = "no control group"
    UNCLEAR = "unclear"


# ---------- Nested schemas ----------

class MuscleOutcome(BaseModel):
    """One muscle-size outcome reported in the abstract (creatine group vs control/placebo group)."""

    measure: OutcomeMeasure = Field(
        description="What was measured. Use 'other' only if none of the options fit.",
        examples=[OutcomeMeasure.LEAN_BODY_MASS])

    method: MeasurementMethod = Field(
        default=MeasurementMethod.NOT_REPORTED,
        description="How the outcome was measured, if stated in the abstract.",
        examples=[MeasurementMethod.DXA])

    body_region: Optional[str] = Field(
        default=None,
        description="Muscle or body region if the outcome is regional (e.g. 'elbow flexors', 'quadriceps', 'upper limb'). Leave empty for whole-body outcomes.",
        examples=['quadriceps'])

    unit: Optional[str] = Field(
        default=None,
        description="Unit of the reported numbers exactly as in the text: 'kg', '%', 'cm', 'mm', 'cm2', 'um2'.",
        examples=['kg'])

    creatine_change: Optional[float] = Field(
        default=None,
        description="Pre-to-post CHANGE in the creatine group, only if a number is explicitly stated. Do not compute it from pre/post values.",
        examples=[2.2])

    control_change: Optional[float] = Field(
        default=None,
        description="Pre-to-post CHANGE in the control/placebo group, only if a number is explicitly stated.",
        examples=[0.9])

    creatine_sd: Optional[float] = Field(
        default=None,
        description="Standard deviation of the creatine group's change, only if explicitly reported (e.g. the number after ±). Leave empty if the ± value is a standard error or unclear.",
        examples=[1.1])

    control_sd: Optional[float] = Field(
        default=None,
        description="Standard deviation of the control group's change, only if explicitly reported.",
        examples=[0.8])

    between_group_difference: Optional[float] = Field(
        default=None,
        description="Difference between creatine and control changes, only if the abstract states it directly (e.g. 'gained 0.51 kg more than control').",
        examples=[0.51])

    p_value: Optional[str] = Field(
        default=None,
        description="P-value for the creatine vs control comparison, as written (e.g. 'p<0.05', 'p=0.03').",
        examples=['p=0.03'])

    direction: EffectDirection = Field(
        description="Direction of the creatine vs control effect on this outcome, as concluded by the authors. Use 'no control group' if the study has only a creatine group.",
        examples=[EffectDirection.FAVORS_CREATINE])

    within_group_significant: Optional[bool] = Field(
        default=None,
        description="True if the authors report a significant pre-to-post change in the creatine group itself, False if they report no significant change, empty if not stated.",
        examples=[True])

    evidence: str = Field(
        description="The exact sentence(s) from the abstract that support the numbers and direction above, copied verbatim.",
        examples=['LBM increased more in the creatine group (2.2 kg) than in the placebo group (0.9 kg; p<0.05).'])


# ---------- Main schema ----------

class CreatineStudy(BaseModel):
    """Information about one study of creatine supplementation and muscle size, extracted from its abstract."""

    # --- screening (always filled) ---
    is_eligible: bool = Field(
        description="True only if: the study has its own human participants who took creatine, and at least one muscle-size outcome (lean/fat-free mass, muscle mass, thickness, cross-sectional area) was measured. A control group is NOT required. False for reviews, opinion pieces, animal/cell studies and studies without a muscle-size outcome.",
        examples=[True])

    exclusion_reason: Optional[str] = Field(
        default=None,
        description="If not eligible, a short reason (e.g. 'review article', 'no muscle size outcome', 'animal study', 'no own participants').",
        examples=['no muscle size outcome'])

    has_control_group: Optional[bool] = Field(
        default=None,
        description="True if the creatine group is compared with a placebo or control group, False if only a creatine group was studied.",
        examples=[True])

    # --- design & population ---
    study_design: StudyDesign = Field(
        description="Study design as stated or clearly implied in the abstract.",
        examples=[StudyDesign.PARALLEL_RCT])

    sample_size_total: Optional[int] = Field(
        default=None,
        description="Total number of participants who were randomized or analysed, if stated.",
        examples=[24])

    n_creatine: Optional[int] = Field(
        default=None, description="Number of participants in the creatine group, if stated.", examples=[12])

    n_control: Optional[int] = Field(
        default=None, description="Number of participants in the control/placebo group, if stated.", examples=[12])

    sex: Sex = Field(
        default=Sex.NOT_REPORTED, description="Sex of participants.", examples=[Sex.MALE])

    mean_age_years: Optional[float] = Field(
        default=None, description="Mean age of participants in years, if stated.", examples=[22.5])

    older_adults: Optional[bool] = Field(
        default=None, description="True if participants are older adults (about 50+ years), False if younger adults, empty if not stated.", examples=[False])

    training_status: TrainingStatus = Field(
        default=TrainingStatus.NOT_REPORTED, description="Training status of participants at baseline.", examples=[TrainingStatus.UNTRAINED])

    health_status: Optional[str] = Field(
        default=None,
        description="'healthy' or the clinical condition of participants (e.g. 'knee osteoarthritis').",
        examples=['healthy'])

    # --- intervention ---
    creatine_form: Optional[str] = Field(
        default=None, description="Form of creatine (e.g. 'monohydrate', 'hydrochloride', 'ethyl ester').", examples=['monohydrate'])

    loading_dose_g_per_day: Optional[float] = Field(
        default=None, description="Loading-phase daily dose in grams, if a loading phase is described.", examples=[20])

    loading_days: Optional[int] = Field(
        default=None, description="Duration of the loading phase in days.", examples=[5])

    maintenance_dose_g_per_day: Optional[float] = Field(
        default=None, description="Daily (maintenance) dose in grams per day, only if given in g/day.", examples=[5])

    dose_g_per_kg_per_day: Optional[float] = Field(
        default=None, description="Daily dose in g per kg body mass, only if the dose is given relative to body mass.", examples=[0.1])

    co_supplement: Optional[str] = Field(
        default=None, description="Any other supplement given together with creatine in the creatine group (e.g. 'whey protein', 'HMB').", examples=['whey protein'])

    resistance_training: Optional[bool] = Field(
        default=None, description="True if both groups performed a resistance/strength training program during the study.", examples=[True])

    duration_weeks: Optional[float] = Field(
        default=None, description="Total intervention duration in weeks (convert days/months to weeks).", examples=[12])

    # --- outcomes ---
    outcomes: list[MuscleOutcome] = Field(
        default_factory=list,
        description="All muscle-size outcomes comparing creatine vs control reported in the abstract. Empty list if none.")

    authors_conclusion: Optional[str] = Field(
        default=None, description="One-sentence summary of the authors' conclusion about creatine and muscle size.")
