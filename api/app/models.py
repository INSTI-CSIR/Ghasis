from datetime import date
from pydantic import BaseModel, Field


class Project(BaseModel):
    project_id: int
    name: str


class ProjectDetail(Project):
    sites: list["SiteSummary"] = []


class SiteSummary(BaseModel):
    site_id: int
    site_code: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class Site(SiteSummary):
    typical_profile: int | None = None
    plots: list["PlotSummary"] = []


class PlotSummary(BaseModel):
    plot_id: int
    plot_code: str | None = None
    altitude: float | None = None
    time_stamp: date | None = None
    latitude: float | None = None
    longitude: float | None = None


class Plot(PlotSummary):
    site_id: int
    map_sheet_code: str | None = None
    positional_accuracy: float | None = None
    profiles: list["ProfileSummary"] = []
    specimens: list["SpecimenSummary"] = []


class ProfileSummary(BaseModel):
    profile_id: int
    profile_code: str | None = None


class Profile(ProfileSummary):
    plot_id: int | None = None
    surface_id: int | None = None
    elements: list["ElementSummary"] = []


class ElementSummary(BaseModel):
    element_id: int
    order_element: int | None = None
    upper_depth: int
    lower_depth: int
    type: str


class SpecimenSummary(BaseModel):
    specimen_id: int
    code: str | None = None
    upper_depth: int | None = None
    lower_depth: int | None = None


class Specimen(SpecimenSummary):
    plot_id: int
    specimen_prep_process_id: int | None = None
    organisation_id: int | None = None
    phys_chem_results: list["PhysChemResult"] = []
    desc_results: list["DescResult"] = []
    text_results: list["TextResult"] = []


class PhysChemProperty(BaseModel):
    property_phys_chem_id: int
    label: str
    uri: str


class PhysChemProcedure(BaseModel):
    procedure_phys_chem_id: int
    label: str
    uri: str
    broader_id: int | None = None


class UnitOfMeasure(BaseModel):
    unit_of_measure_id: int
    label: str
    uri: str


class PhysChemObservation(BaseModel):
    observation_phys_chem_specimen_id: int
    property: PhysChemProperty
    procedure: PhysChemProcedure
    unit: UnitOfMeasure
    value_min: float | None = None
    value_max: float | None = None


class PhysChemResult(BaseModel):
    result_phys_chem_specimen_id: int
    observation: PhysChemObservation
    value: float
    organisation_id: int | None = None


class DescProperty(BaseModel):
    property_desc_specimen_id: int
    label: str
    uri: str


class ThesaurusTerm(BaseModel):
    thesaurus_desc_specimen_id: int
    label: str
    definition: str | None = None
    uri: str | None = None


class DescResult(BaseModel):
    property: DescProperty
    thesaurus_term: ThesaurusTerm


class TextResult(BaseModel):
    result_text_specimen_id: int
    property_label: str
    value: str


class Organisation(BaseModel):
    organisation_id: int
    name: str
    email: str | None = None
    telephone: str | None = None
    url: str | None = None


class Individual(BaseModel):
    individual_id: int
    name: str
    honorific_title: str | None = None
    email: str | None = None
    telephone: str | None = None
    url: str | None = None


class Paginated(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    pages: int


class ResultFilterParams(BaseModel):
    property_id: int | None = None
    specimen_id: int | None = None
    plot_id: int | None = None
    site_id: int | None = None
    project_id: int | None = None
    depth_min: int | None = None
    depth_max: int | None = None
    value_min: float | None = None
    value_max: float | None = None
