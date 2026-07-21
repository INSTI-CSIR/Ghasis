--! Previous: -
--! Hash: sha1:09a8ecdf3d3bf4af1695e79d05c2caa466eac124
--! Message: Ghasis specific configurations

-- ============================================================================
-- GhaSIS Project-Specific Data Inserts
-- ============================================================================
-- IMPORTANT: This file must be idempotent, i.e. it must not fail if executed
-- multiple times. All INSERT statements use ON CONFLICT DO NOTHING.
-- ============================================================================


-- ============================================================================
-- PART 1: Insert GhaSIS Project
-- ============================================================================
-- The project must exist before any sites can be created.

INSERT INTO core.project (name)
VALUES ('GhaSIS')
ON CONFLICT (name) DO NOTHING;


-- ============================================================================
-- PART 2: Schema modifications for GhaSIS
-- ============================================================================
-- Allow NULL values for lower_depth in specimen table
-- Some soil specimens may not have a defined lower depth (e.g., surface samples)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = 'core'
          AND table_name = 'specimen'
          AND column_name = 'lower_depth'
          AND is_nullable = 'NO'
    ) THEN
        ALTER TABLE core.specimen ALTER COLUMN lower_depth DROP NOT NULL;
    END IF;
END $$;


-- ============================================================================
-- PART 7: Add missing units of measure for GhaSIS observations
-- ============================================================================

INSERT INTO core.unit_of_measure (label, uri)
VALUES ('Kilogram Per Cubic Metre', 'http://qudt.org/vocab/unit/KiloGM-PER-M3')
ON CONFLICT DO NOTHING;

INSERT INTO core.unit_of_measure (label, uri)
VALUES ('Millimetre', 'http://qudt.org/vocab/unit/MilliM')
ON CONFLICT DO NOTHING;

INSERT INTO core.unit_of_measure (label, uri)
VALUES ('Parts Per Million', 'http://qudt.org/vocab/unit/PPM')
ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 8: Add missing procedures for GhaSIS observations
-- ============================================================================

INSERT INTO core.procedure_phys_chem (label, uri)
VALUES ('pSA-hydrometer-disp', 'http://w3id.org/glosis/model/procedure/pSAProcedure-hydrometer-disp')
ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 9: Add missing properties for GhaSIS observations
-- ============================================================================

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Sand', 'http://w3id.org/glosis/model/layerhorizon/Sand')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Silt', 'http://w3id.org/glosis/model/layerhorizon/Silt')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Clay', 'http://w3id.org/glosis/model/layerhorizon/Clay')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Bulk Density Whole Soil', 'http://w3id.org/glosis/model/layerhorizon/BulkDensityWholeSoil')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('pH', 'http://w3id.org/glosis/model/layerhorizon/PH')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Electrical Conductivity', 'http://w3id.org/glosis/model/layerhorizon/ElectricalConductivity')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Calcium Exchangeable Bases', 'http://w3id.org/glosis/model/layerhorizon/CalciumExchangeableBases')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Magnesium Exchangeable Bases', 'http://w3id.org/glosis/model/layerhorizon/MagnesiumExchangeableBases')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Sodium Exchangeable Bases', 'http://w3id.org/glosis/model/layerhorizon/SodiumExchangeableBases')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Potassium Exchangeable Bases', 'http://w3id.org/glosis/model/layerhorizon/PotassiumExchangeableBases')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Exchangeable Bases', 'http://w3id.org/glosis/model/codelists/physioChemicalPropertyCode-Basexc')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Cation Exchange Capacity Soil', 'http://w3id.org/glosis/model/layerhorizon/CationExchangeCapacitycSoil')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Base Saturation', 'http://w3id.org/glosis/model/layerhorizon/BaseSaturation')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Carbon Organic', 'http://w3id.org/glosis/model/layerhorizon/CarbonOrganic')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Nitrogen Total', 'http://w3id.org/glosis/model/layerhorizon/NitrogenTotal')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Coarse Fragments', 'http://w3id.org/glosis/model/layerhorizon/CoarseFragments')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Acidity Exchangeable', 'http://w3id.org/glosis/model/layerhorizon/AcidityExchangeable')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Organic Matter', 'http://w3id.org/glosis/model/layerhorizon/OrganicMatter')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Phosphorus Total Elements', 'http://w3id.org/glosis/model/layerhorizon/PhosphorusTotalElements')
ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 10: Insert physico-chemical observations for GhaSIS
-- Each observation is a triple of (property, procedure, unit)
-- ============================================================================

-- Sand (pSA hydrometer-disp, PERCENT, 0-100)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min, value_max)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/Sand'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/pSAProcedure-hydrometer-disp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PERCENT'),
    0, 100
) ON CONFLICT DO NOTHING;

-- Silt (pSA hydrometer-disp, PERCENT, 0-100)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min, value_max)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/Silt'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/pSAProcedure-hydrometer-disp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PERCENT'),
    0, 100
) ON CONFLICT DO NOTHING;

-- Clay (pSA hydrometer-disp, PERCENT, 0-100)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min, value_max)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/Clay'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/pSAProcedure-hydrometer-disp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PERCENT'),
    0, 100
) ON CONFLICT DO NOTHING;

-- Bulk Density (BlkDensW_we-co-unkn, KiloGM-PER-M3, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/BulkDensityWholeSoil'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/bulkDensityWholeSoilProcedure-BlkDensW_we-co-unkn'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/KiloGM-PER-M3'),
    0
) ON CONFLICT DO NOTHING;

-- pH (pHH2O_ratio1-1, PH, 0-14)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min, value_max)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/PH'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/pHProcedure-pHH2O_ratio1-1'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PH'),
    0, 14
) ON CONFLICT DO NOTHING;

-- EC (EC_ratio1-2.5, DeciS-PER-M, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/ElectricalConductivity'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/electricalConductivityProcedure-EC_ratio1-2.5'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/DeciS-PER-M'),
    0
) ON CONFLICT DO NOTHING;

-- ExCa - Calcium Exchangeable Bases (ExchBases_ph7-nh4oac-fp, CentiMOL-PER-KiloGM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/CalciumExchangeableBases'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/exchangeableBasesProcedure-ExchBases_ph7-nh4oac-fp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiMOL-PER-KiloGM'),
    0
) ON CONFLICT DO NOTHING;

-- ExMg - Magnesium Exchangeable Bases (ExchBases_ph7-nh4oac-fp, CentiMOL-PER-KiloGM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/MagnesiumExchangeableBases'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/exchangeableBasesProcedure-ExchBases_ph7-nh4oac-fp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiMOL-PER-KiloGM'),
    0
) ON CONFLICT DO NOTHING;

-- ExNa - Sodium Exchangeable Bases (ExchBases_ph7-nh4oac-fp, CentiMOL-PER-KiloGM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/SodiumExchangeableBases'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/exchangeableBasesProcedure-ExchBases_ph7-nh4oac-fp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiMOL-PER-KiloGM'),
    0
) ON CONFLICT DO NOTHING;

-- ExK - Potassium Exchangeable Bases (ExchBases_ph7-nh4oac-fp, CentiMOL-PER-KiloGM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/PotassiumExchangeableBases'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/exchangeableBasesProcedure-ExchBases_ph7-nh4oac-fp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiMOL-PER-KiloGM'),
    0
) ON CONFLICT DO NOTHING;

-- ExBases - Total Exchangeable Bases (ExchBases_ph7-nh4oac-fp, CentiMOL-PER-KiloGM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/codelists/physioChemicalPropertyCode-Basexc'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/exchangeableBasesProcedure-ExchBases_ph7-nh4oac-fp'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiMOL-PER-KiloGM'),
    0
) ON CONFLICT DO NOTHING;

-- CecSoil - Cation Exchange Capacity (CEC_ph7-nh4oac, CentiMOL-PER-KiloGM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/CationExchangeCapacitycSoil'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/cationExchangeCapacitySoilProcedure-CEC_ph7-nh4oac'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiMOL-PER-KiloGM'),
    0
) ON CONFLICT DO NOTHING;

-- Bsat - Base Saturation (BSat_calcul-cec, PERCENT, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/BaseSaturation'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/baseSaturationProcedure-BSat_calcul-cec'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PERCENT'),
    0
) ON CONFLICT DO NOTHING;

-- OrgC - Carbon Organic (OrgC_wc-cro3-walkleyblack, PERCENT, 0-100)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min, value_max)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/CarbonOrganic'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/carbonOrganicProcedure-OrgC_wc-cro3-walkleyblack'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PERCENT'),
    0, 100
) ON CONFLICT DO NOTHING;

-- TotalN - Nitrogen Total (TotalN_kjeldahl, PERCENT, 0-100)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min, value_max)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/NitrogenTotal'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/nitrogenTotalProcedure-TotalN_kjeldahl'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PERCENT'),
    0, 100
) ON CONFLICT DO NOTHING;

-- COAsFrg - Coarse Fragments (CrsFrg_lab, MilliM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/CoarseFragments'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/coarseFragmentsProcedure-CrsFrg_lab'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/MilliM'),
    0
) ON CONFLICT DO NOTHING;

-- AvailP - Available Phosphorus (Extr_hcl-nh4f-bray1, PPM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/codelists/physioChemicalPropertyCode-Phoext'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/extractableElementsProcedure-Extr_hcl-nh4f-bray1'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PPM'),
    0
) ON CONFLICT DO NOTHING;

-- AvailK - Available Potassium (Extr_hcl-nh4f-bray1, PPM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/codelists/physioChemicalPropertyCode-Potext'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/extractableElementsProcedure-Extr_hcl-nh4f-bray1'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PPM'),
    0
) ON CONFLICT DO NOTHING;

-- ExAcids - Exchangeable Acidity (ExchAcid_ph0-kcl1m, CentiMOL-PER-KiloGM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/AcidityExchangeable'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/acidityExchangeableProcedure-ExchAcid_ph0-kcl1m'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiMOL-PER-KiloGM'),
    0
) ON CONFLICT DO NOTHING;

-- OM - Organic Matter (OrgM_calcul-oc1.73, PERCENT, 0-100)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min, value_max)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/OrganicMatter'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/organicMatterProcedure-OrgM_calcul-oc1.73'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PERCENT'),
    0, 100
) ON CONFLICT DO NOTHING;

-- TotalP - Total Phosphorus (Total_h2so4, PPM, min 0)
INSERT INTO core.observation_phys_chem_specimen
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/layerhorizon/PhosphorusTotalElements'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/totalElementsProcedure-Total_h2so4'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/PPM'),
    0
) ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 11: Add descriptive properties for Plot observations (GhaSIS)
-- ============================================================================

-- Insert descriptive properties for plots
INSERT INTO core.property_desc_plot (label, uri)
VALUES ('soilClassificationFAOProperty', 'http://w3id.org/glosis/model/profile/soilClassificationFAOProperty')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_desc_plot (label, uri)
VALUES ('SoilClassification', 'http://w3id.org/glosis/model/profile/SoilClassification')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_desc_plot (label, uri)
VALUES ('LandformComplex', 'http://w3id.org/glosis/model/siteplot/LandformComplex')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_desc_plot (label, uri)
VALUES ('parentLithologyProperty', 'http://w3id.org/glosis/model/siteplot/parentLithologyProperty')
ON CONFLICT DO NOTHING;

INSERT INTO core.property_desc_plot (label, uri)
VALUES ('infiltrationRateClassProperty', 'http://w3id.org/glosis/model/common/infiltrationRateClassProperty')
ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 11.1: Thesaurus entries for soilClassificationFAOProperty
-- ============================================================================

INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Calcic Vertisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Calcic_Vertisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chromic Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Chromic_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chromic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Chromic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chromic Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Chromic_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Cutanic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Cutanic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystri-Haplic Nitisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystri-Haplic_Nitisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Fluvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Leptosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Leptosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Nitisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Nitisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Planosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Planosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Plinthosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Plinthosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Regosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Regosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric/Eutric Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Dystric_Eutric_Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutri-Gleyic Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutri-Gleyic_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Dystric', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Dystric') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Fluvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Leptosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Leptosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Planosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Planosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Plinthosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Plinthosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric Vertisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Vertisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric-Gleyic Fluvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric-Gleyic_Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric/Dystric Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Dystric_Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eutric/Dystric Nitisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Eutric_Dystric_Nitisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferralic Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferralic_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferralsol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferralsol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferri-Plinthic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferri-Plinthic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferric Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferric_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferric Alisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferric_Alisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferric Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferric_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferric Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferric_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferric Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferric_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ferric-Chromic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Ferric-Chromic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fluvi-Dystric Leptosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Fluvi-Dystric_Leptosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fluvi-Dystric Leptosol (Rudic)', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Fluvi-Dystric_Leptosol_Rudic') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fluvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyi-Dystric Fluvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyi-Dystric_Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyi-Plinthic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyi-Plinthic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Alisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Alisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Arenosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Arenosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Fluvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Lixisol (Ferric)', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Lixisol_Ferric') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Plinthosl', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Plinthosl') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Plinthosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Plinthosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Solonchak', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Solonchak') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleyic Solonetz', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleyic_Solonetz') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hapli-Plinthic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Hapli-Plinthic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Haplic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Haplic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Haplic Arenosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Haplic_Arenosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Haplic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Haplic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Haplic Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Haplic_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Haplic Nitisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Haplic_Nitisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Haplic Nitisol (senelic)', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Haplic_Nitisol_senelic') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Humic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Humic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Humic Alisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Humic_Alisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Leptosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Leptosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lithic Leptosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Lithic_Leptosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Luvic Arenosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Luvic_Arenosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nitisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Nitisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Orthi-Dystric Fluvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Orthi-Dystric_Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Orthi-Dystric/Eutric Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Orthi-Dystric_Eutric_Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Orthi-Ferric Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Orthi-Ferric_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Orthi-Ferric Acrisol (Senilic)', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Orthi-Ferric_Acrisol_Senilic') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Orthic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Orthic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Orthic Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Orthic_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pellic Vertisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Pellic_Vertisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Petroplinthic Arenosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Petroplinthic_Arenosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Petroplinthic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Petroplinthic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pisolithic Plinthosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Pisolithic_Plinthosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Plinthic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Plinthic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Plinthic Gleyic', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Plinthic_Gleyic') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Plinthic Gleyic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Plinthic_Gleyic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Plinthic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Plinthic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Plinthic-Haplic Acrisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Plinthic-Haplic_Acrisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Plinthosol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Plinthosol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Rhodic Ferralsol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Rhodic_Ferralsol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Rhodic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Rhodic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Rhodic Nitisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Rhodic_Nitisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Rudi-Haplic Lixisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Rudi-Haplic_Lixisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Solonetz', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Solonetz') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Stagni-Dystric Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Stagni-Dystric_Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Stagnic Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Stagnic_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Umbric Alisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Umbric_Alisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Verti-Eutric Gleysol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Verti-Eutric_Gleysol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Vertic Cambisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Vertic_Cambisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Vertic Luvisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Vertic_Luvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Vertisol', 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-Vertisol') ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 11.2: Thesaurus entries for SoilClassification (Ghana soil series)
-- ============================================================================

INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ablade series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ablade_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Abonku series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Abonku_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Abotakyi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Abotakyi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Abro series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Abro_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Abuem series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Abuem_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Abuma series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Abuma_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Achimfu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Achimfu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ada series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ada_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adawso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adawso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adawso series (Concretional Phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adawso_series_Concretional_Phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adawso series (Normal)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adawso_series_Normal') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adawso series (Shallow Phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adawso_series_Shallow_Phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adema series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adema_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adiembra series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adiembra_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adjade series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adjade_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adjuanso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adjuanso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adomi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adomi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adunutsi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adunutsi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Adzintam series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Adzintam_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Afeyi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Afeyi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Afrancho series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Afrancho_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agadja seriess', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agadja_seriess') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agawtaw series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agawtaw_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agbozome series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agbozome_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agome series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agome_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agona series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agona_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agorkpo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agorkpo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agramma series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agramma_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Agu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Agu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ahavo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ahavo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ahenkro series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ahenkro_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akomadan series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akomadan_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akpadefi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akpadefi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akroso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akroso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akrubu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akrubu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akumadan (Deep) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akumadan_Deep_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akumadan series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akumadan_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akuse series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akuse_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Akwatsi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Akwatsi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alabo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Alabo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alajo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Alajo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluvium', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Aloi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Aloi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Amantin series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Amantin_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Amedzofe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Amedzofe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Amo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Amo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Amuni series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Amuni_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Anfe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Anfe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Angela series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Angela_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ankasa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ankasa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Anochi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Anochi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Anomabu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Anomabu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ansum series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ansum_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Apam series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Apam_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Apaso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Apaso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asafa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asafa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asatu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asatu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Aseibi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Aseibi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ashaiman series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ashaiman_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asikuma series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asikuma_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asokwa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asokwa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asuansi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asuansi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asuansi series (Fleshly series)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asuansi_series_Fleshly_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asuboa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asuboa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Asuboi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Asuboi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Atabadzi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Atabadzi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Atewa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Atewa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Atewiredu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Atewiredu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ati series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ati_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Atome series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Atome_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Atonsu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Atonsu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Atukrom series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Atukrom_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Aveime series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Aveime_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Aviepe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Aviepe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Awaham series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Awaham_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Awamo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Awamo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Awuaya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Awuaya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Awuku series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Awuku_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Awurase series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Awurase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Aya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Aya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ayoma series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ayoma_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Babile series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Babile_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bajua series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bajua_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Baleufili', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Baleufili') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Baleufili deep Phase', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Baleufili_deep_Phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Balifioli series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Balifioli_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bambo', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bambo') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bame series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bame_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bamkpama (Shallow Phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bamkpama_Shallow_Phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bamkpama series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bamkpama_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Banda series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Banda_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bankuda series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bankuda_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Banso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Banso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bare', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bare') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Basute', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Basute') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bawjiase series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bawjiase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bechem series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bechem_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bediesi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bediesi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Beififrom series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Beififrom_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bejua series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bejua_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bekwai Deep Phase series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bekwai_Deep_Phase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bekwai Shallow series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bekwai_Shallow_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bekwai series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bekwai_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Beme series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Beme_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Benya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Benya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bereku series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bereku_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Berenyasi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Berenyasi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bianya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bianya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bimbilla series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bimbilla_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Birim series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Birim_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Blenko series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Blenko_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Boamang series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Boamang_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bogadzi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bogadzi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Boi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Boi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bombi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bombi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bompata series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bompata_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bomso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bomso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bongo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bongo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bonk series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bonk_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bonzain series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bonzain_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Boso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Boso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bosom series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bosom_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Botoku series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Botoku_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bramm series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bramm_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bremang series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bremang_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Brusheng series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Brusheng_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Buipe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Buipe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Buju', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Buju') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bumbi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bumbi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Bungase series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Bungase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Burbular series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Burbular_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chaiso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Chaiso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Changnalili series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Changnalili_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chichiwere series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Chichiwere_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chinchina series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Chinchina_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chirive series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Chirive_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chiwi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Chiwi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Chovo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Chovo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dabala series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dabala_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dagare series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dagare_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dagbam series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dagbam_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dagero', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dagero') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dakpa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dakpa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Damongo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Damongo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Davilisi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Davilisi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dawdaw series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dawdaw_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Debia series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Debia_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Deme series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Deme_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dendo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dendo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Densu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Densu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Denteso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Denteso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dianda series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dianda_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Didinla series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Didinla_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Djankrom series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Djankrom_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dobidi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dobidi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dodowa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dodowa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dominase series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dominase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dorimon series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dorimon_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Doyum series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Doyum_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Drobonso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Drobonso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dugu (Deep Phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dugu_Deep_Phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dugu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dugu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dukusen series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dukusen_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dzani series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dzani_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dzodzefe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Dzodzefe_series') ON CONFLICT DO NOTHING;


-- SoilClassification continued (E-K)
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ebowu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ebowu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Edina series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Edina_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Edo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Edo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Edumaful series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Edumaful_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Efu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Efu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Egbli series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Egbli_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Eja series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Eja_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ejura series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ejura_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ekple series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ekple_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Emle series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Emle_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Evenu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Evenu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ewofe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ewofe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fesi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Fesi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fete series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Fete_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fise series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Fise_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Frontier series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Frontier_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Fu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gabi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gabi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gavashie series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gavashie_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gayi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gayi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gbache', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gbache') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gbesbi eroded phase', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gbesbi_eroded_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gbeshie series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gbeshie_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gbogame series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gbogame_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Glefe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Glefe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gogodji series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gogodji_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Goi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Goi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Golo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Golo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Guaman series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Guaman_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gulo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Gulo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hacho (brown) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hacho_brown_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hacho (grey) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hacho_grey_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hacho (stony variant) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hacho_stony_variant_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hacho series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hacho_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hake series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hake_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hawdjo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hawdjo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hilum series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hilum_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hwapa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Hwapa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jagogo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jagogo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jana series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jana_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jantilla', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jantilla') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jasikan series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jasikan_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jawpanya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jawpanya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jemora', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jemora') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jemora eroded phase', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jemora_eroded_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jensoso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jensoso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Jewa', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Jewa') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Juaso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Juaso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kabilpe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kabilpe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kadelso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kadelso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kadjebi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kadjebi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kagu', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kagu') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kakum series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kakum_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kala series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kala_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kaleo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kaleo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kalina series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kalina_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kalini series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kalini_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kambale', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kambale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kamgba', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kamgba') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kamgba series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kamgba_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kaple series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kaple_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Karaga series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Karaga_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kasele series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kasele_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kete (Coast) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kete_Coast_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ketre series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ketre_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kintampo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kintampo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kitasi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kitasi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Klemu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Klemu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kobeda series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kobeda_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Koforidua series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Koforidua_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kokofu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kokofu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kokwado series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kokwado_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Koli', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Koli') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kolingu', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kolingu') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kolingu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kolingu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Koloidaw series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Koloidaw_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Konda series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Konda_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Konori series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Konori_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Konsu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Konsu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Koransang series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Koransang_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Korle series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Korle_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kove series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kove_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kowani series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kowani_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpalon series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpalon_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpandu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpandu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpeleho (Shallow Phase) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpeleho_Shallow_Phase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpeleho series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpeleho_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpelesawgu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpelesawgu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpelesawgu series (Deep phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpelesawgu_series_Deep_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpelesawgu/Ghangnalili series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpelesawgu_Ghangnalili_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpeyi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpeyi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kpotame series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kpotame_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Krabo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Krabo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kromating series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kromating_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kubekro series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kubekro_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kudzra series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kudzra_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kuli series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kuli_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kulungu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kulungu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kumasi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kumasi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kumayili series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kumayili_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kunkwa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kunkwa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kuntu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kuntu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kupela series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kupela_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kwaben series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kwaben_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Kwaprakwa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Kwaprakwa_series') ON CONFLICT DO NOTHING;

-- SoilClassification continued (L-N)
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lapilki series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lapilki_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lapliki series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lapliki_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lapliki/Lima series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lapliki_Lima_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lima 1 series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lima_1_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lima 3 series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lima_3_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lima series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lima_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lima series (Calcareous subsoil)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lima_series_Calcareous_subsoil') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lima series (shallow series)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lima_series_shallow_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lima/Volta series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lima_Volta_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lofe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lofe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lu', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lu') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lumo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lumo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lupu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lupu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lura series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Lura_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Maasi', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Maasi') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mado series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mado_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Makuvi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Makuvi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Male', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Male') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Male eroded phase', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Male_eroded_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mamfe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mamfe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Manfe (Deep) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Manfe_Deep_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Manfe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Manfe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Manford series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Manford_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mangu', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mangu') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mankoadzi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mankoadzi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Marodi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Marodi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mate series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mate_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mawso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mawso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Menu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Menu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Meteu', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Meteu') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Meteu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Meteu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mim series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mim_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mimi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mimi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Morno series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Morno_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Motawme series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Motawme_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Motte series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Motte_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mpeasem series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mpeasem_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mprumem series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Mprumem_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Murugu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Murugu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Murugu series (Moderately shallow phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Murugu_series_Moderately_shallow_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Na series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Na_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Naboggo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Naboggo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nakori series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nakori_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nakpayeri series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nakpayeri_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nakwa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nakwa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nalerigu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nalerigu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nambari series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nambari_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nambari series (Deep phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nambari_series_Deep_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nangodi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nangodi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nankasi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nankasi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nankese series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nankese_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ngane series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ngane_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ninisu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ninisu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nkansaku series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nkansaku_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nkrankwanta series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nkrankwanta_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nkwanta series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nkwanta_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nocetoje series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nocetoje_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nsaba series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nsaba_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nsamiah series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nsamiah_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nsukwao series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nsukwao_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nsuta series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nsuta_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nta series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nta_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nterso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nterso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nurugu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nurugu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nyanao series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nyanao_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nyankoadzi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nyankoadzi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nyankpala series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nyankpala_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nyigbenya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nyigbenya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nyive series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nyive_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nyosia', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nyosia') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Nzima series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Nzima_series') ON CONFLICT DO NOTHING;


-- SoilClassification continued (O-Z)
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Obima series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Obima_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Obiri series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Obiri_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ochere series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ochere_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Oda series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Oda_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Odei series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Odei_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Odeso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Odeso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Odumasi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Odumasi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ofin series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ofin_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ofoko series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ofoko_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ogoli series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ogoli_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ogome series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ogome_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ohawu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ohawu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Oka series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Oka_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Oku series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Oku_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Okute series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Okute_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Omamu Seeies', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Omamu_Seeies') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Omappe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Omappe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Opimo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Opimo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Opintin series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Opintin_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Osibi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Osibi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Osumbi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Osumbi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Oyarifa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Oyarifa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Oyibi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Oyibi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pakpe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pakpe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pale series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pale_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pamasua series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pamasua_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Panfa', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Panfa') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pani series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pani_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Papase series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Papase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pasga series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pasga_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pawia series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pawia_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pejeglo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pejeglo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Peji series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Peji_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pepri series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pepri_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pigu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pigu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Piki series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Piki_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pimpimso (deep subseries)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pimpimso_deep_subseries') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pimpimso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pimpimso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pimpimso series (normal)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pimpimso_series_normal') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pli series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pli_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Po', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Po') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Poasi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Poasi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Polee', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Polee') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Prampram series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Prampram_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pu', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pu') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Puga series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Puga_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pugu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pugu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pumpu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pumpu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pusiga series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pusiga_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pusupru series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Pusupru_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sa', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sa') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sakode series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sakode_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Salamkpong series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Salamkpong_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Salom series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Salom_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sambu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sambu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sanda series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sanda_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sang series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sang_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sangebi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sangebi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Santaboma series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Santaboma_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sapeliga series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sapeliga_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sasabi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sasabi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sasekpe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sasekpe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sene series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sene_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sesemi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sesemi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Shia series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Shia_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Siare', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Siare') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Siare series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Siare_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Siare-1 series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Siare-1_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Siare-2 series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Siare-2_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Simpa (eroded phase) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Simpa_eroded_phase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Simpa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Simpa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sirru (Concretionary Phase) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sirru_Concretionary_Phase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sirru series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sirru_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sogakope series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sogakope_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sra series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sra_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Subin series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Subin_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Suiso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Suiso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Suko series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Suko_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Suntawa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Suntawa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Suprudu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Suprudu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sutawa (shallow subseries)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sutawa_shallow_subseries') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sutawa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sutawa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sutawa series (eroded phase)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sutawa_series_eroded_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sutawa series (normal)', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Sutawa_series_normal') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Swedru series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Swedru_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tachem series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tachem_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tafale', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tafale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tafali (Deep Phase) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tafali_Deep_Phase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tafali series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tafali_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tafo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tafo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Takorasi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Takorasi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Takrabi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Takrabi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tamani series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tamani_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tampu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tampu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tanaso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tanaso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tanchera series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tanchera_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tanina series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tanina_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tanokrom series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tanokrom_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tanoso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tanoso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tanyibe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tanyibe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tayi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tayi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Techiman series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Techiman_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tefle series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tefle_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Temang series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Temang_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tepanya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tepanya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tepuca series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tepuca_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tetedwa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tetedwa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Teteman series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Teteman_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tewa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tewa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tindogo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tindogo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tinkong series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tinkong_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tintum series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tintum_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Todome series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Todome_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tofe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tofe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Toje series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Toje_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tondo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tondo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tonkaw series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tonkaw_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tono series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tono_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Torkor series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Torkor_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tosu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tosu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Totua series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Totua_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Toyi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Toyi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Trom (Shallow) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Trom_Shallow_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Trom series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Trom_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tsawe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tsawe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tugbwini series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Tugbwini_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Udu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Udu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Vane series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Vane_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Varempere deep phase', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Varempere_deep_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Varempere series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Varempere_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Varoyiri series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Varoyiri_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Vea series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Vea_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Verempere (Deep Phase) series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Verempere_Deep_Phase_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Vieri', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Vieri') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Volavi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Volavi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Volo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Volo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Volta series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Volta_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Wacri series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Wacri_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Walewale series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Walewale_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Wangao series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Wangao_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Wawa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Wawa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Wenchi deep phase', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Wenchi_deep_phase') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Wenchi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Wenchi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Wiawia series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Wiawia_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Wiawso series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Wiawso_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Winneba series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Winneba_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yagha series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yagha_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yago series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yago_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yapei series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yapei_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yarataga series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yarataga_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yaroyiri series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yaroyiri_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yaya series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yaya_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yeli', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yeli') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yenku series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yenku_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yipiani', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yipiani') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yope series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yope_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yorkuli series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yorkuli_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Yorogo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Yorogo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Zaw series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Zaw_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Zebe series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Zebe_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ziavi series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ziavi_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Zigeo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Zigeo_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Zipa series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Zipa_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Zipu series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Zipu_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ziwai series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Ziwai_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Zoko series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Zoko_series') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Zongo series', 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-Zongo_series') ON CONFLICT DO NOTHING;

-- ============================================================================
-- PART 11.3: Thesaurus entries for LandformComplex
-- ============================================================================

INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('BO', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-BO') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('BS', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-BS') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('CR', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-CR') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('EB', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-EB') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('FS', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-FS') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('LO', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-LO') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('LS', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-LS') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('MS', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-MS') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('OB', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-OB') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('SH', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-SH') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('SU', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-SU') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('TS', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-TS') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('UP', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-UP') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('VB', 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-VB') ON CONFLICT DO NOTHING;

-- ============================================================================
-- PART 11.4: Thesaurus entries for infiltrationRateClassProperty
-- ============================================================================

INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('E', 'http://w3id.org/glosis/model/codelists/infiltrationRateClassValueCode-E') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('I', 'http://w3id.org/glosis/model/codelists/infiltrationRateClassValueCode-I') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('M', 'http://w3id.org/glosis/model/codelists/infiltrationRateClassValueCode-M') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('P', 'http://w3id.org/glosis/model/codelists/infiltrationRateClassValueCode-P') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('V', 'http://w3id.org/glosis/model/codelists/infiltrationRateClassValueCode-V') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('W', 'http://w3id.org/glosis/model/codelists/infiltrationRateClassValueCode-W') ON CONFLICT DO NOTHING;

-- ============================================================================
-- PART 11.5: Thesaurus entries for parentLithologyProperty (115 values)
-- ============================================================================

INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Acidic Gneiss', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Acidic_Gneiss') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluvial', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluvial') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluviall Clay', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluviall_Clay') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluviall Deposits', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluviall_Deposits') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluviall From Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluviall_From_Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluviall sand', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluviall_sand') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluvium And Colluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluvium_And_Colluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Alluvium derived from lower Birrimian Phyllites', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Alluvium_derived_from_lower_Birrimian_Phyllites') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Amphibolite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Amphibolite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Basal Pebble', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Basal_Pebble') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Basal Voltaian Sandstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Basal_Voltaian_Sandstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Basic Gneiss', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Basic_Gneiss') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Biotite Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Biotite_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Biotite Granite/Schist', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Biotite_Granite_Schist') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Biotite Granodiorite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Biotite_Granodiorite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Biotite Schist', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Biotite_Schist') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Birrimian', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Birrimian') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Birrimian Phyllite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Birrimian_Phyllite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Birrimian Rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Birrimian_Rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Black Volta Alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Black_Volta_Alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Cape Coast Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Cape_Coast_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Central Acidic Gneiss', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Central_Acidic_Gneiss') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Clay Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Clay_Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Clay alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Clay_alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Clay loam alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Clay_loam_alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Clay loam and terrace pebbles', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Clay_loam_and_terrace_pebbles') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Clay loam over indurated old terrace pebbles', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Clay_loam_over_indurated_old_terrace_pebbles') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Coastal Sand Bar', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Coastal_Sand_Bar') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Colluvial', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Colluvial') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Colluvial Clay', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Colluvial_Clay') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Colluvial Clay loam', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Colluvial_Clay_loam') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Colluvial sand', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Colluvial_sand') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Colluvio-Alluviall', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Colluvio-Alluviall') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Colluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Colluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Conglomerate', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Conglomerate') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dahomeyan Acidic Gneiss', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Dahomeyan_Acidic_Gneiss') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dahomeyan Garnetiferous Hornblende Gneiss', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Dahomeyan_Garnetiferous_Hornblende_Gneiss') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Decomposed Biotite Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Decomposed_Biotite_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Decomposed Phyllite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Decomposed_Phyllite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Decomposed Schist', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Decomposed_Schist') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Diorite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Diorite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dixcove Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Dixcove_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Drift', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Drift') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Dystric Fluvisol', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Dystric_Fluvisol') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fine Granite Sandstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Fine_Granite_Sandstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Floodbasin', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Floodbasin') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Fragmented Phyllite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Fragmented_Phyllite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('G1 or G2 Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-G1_or_G2_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Gneiss rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Gneiss_rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Granite voltanian Sandstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Granite_voltanian_Sandstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Greenstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Greenstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Greywacke', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Greywacke') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hornblade Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Hornblade_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hornblende', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Hornblende') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Hornblende Schist', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Hornblende_Schist') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Intrusive Rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Intrusive_Rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Ironpan', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Ironpan') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Keta lagoon alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Keta_lagoon_alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lower Birrimian Phyllite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Lower_Birrimian_Phyllite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lower Birrimian Rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Lower_Birrimian_Rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Lower Voltaian Shales', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Lower_Voltaian_Shales') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mixed Alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Mixed_Alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Mixed rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Mixed_rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Muscovite Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Muscovite_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Northern Acidic Gneiss', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Northern_Acidic_Gneiss') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Old Alluviall deposit', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Old_Alluviall_deposit') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Overlying Ironpan', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Overlying_Ironpan') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Pegmatite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Pegmatite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Peneplain', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Peneplain') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Peneplain Drift', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Peneplain_Drift') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Phyllite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Phyllite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Piedmont Drift', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Piedmont_Drift') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Porphyritic Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Porphyritic_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Quartzite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Quartzite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Residual', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Residual') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Residual Clay', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Residual_Clay') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Residual Sand Clay', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Residual_Sand_Clay') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sandstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Sandstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sandstone Overlying', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Sandstone_Overlying') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sandstones', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Sandstones') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Sandy Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Sandy_Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Schist', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Schist') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Shale And Mudstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Shale_And_Mudstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Shales And Sandstones', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Shales_And_Sandstones') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Silty Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Silty_Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tarkwaian Rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Tarkwaian_Rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Terrace Alluviall', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Terrace_Alluviall') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Terrace Gravel', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Terrace_Gravel') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Terrace pebbles', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Terrace_pebbles') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tertiary Alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Tertiary_Alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tertiary Sands', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Tertiary_Sands') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Tillite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Tillite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Togo rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Togo_rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Unconsolidated Tertiary Sediments', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Unconsolidated_Tertiary_Sediments') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Unstratified tertiary deposits', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Unstratified_tertiary_deposits') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Upland Clay Drift', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Upland_Clay_Drift') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Upland Drift', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Upland_Drift') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Upper Birrimian Rocks', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Upper_Birrimian_Rocks') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Upper Voltaian Sandstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Upper_Voltaian_Sandstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Upper Voltaian sediment', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Upper_Voltaian_sediment') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Viotite Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Viotite_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Volta Alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Volta_Alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Volta And Todje Alluvium', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Volta_And_Todje_Alluvium') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Volta Floodplains', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Volta_Floodplains') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Volta river', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Volta_river') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Voltaian', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Voltaian') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Voltaian Sandstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Voltaian_Sandstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Voltaian Sandstone and Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Voltaian_Sandstone_and_Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Voltaian Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Voltaian_Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Voltaian Shales', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Voltaian_Shales') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Voltaian sediment', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Voltaian_sediment') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Voltain Clay Shales', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Voltain_Clay_Shales') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Weathered Biotite Granite/Schist', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Weathered_Biotite_Granite_Schist') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Weathered Porphyritic Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Weathered_Porphyritic_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Weathered Sandstone', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Weathered_Sandstone') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Weathering Biotite Granite', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Weathering_Biotite_Granite') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('Weathering Clay Shale', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-Weathering_Clay_Shale') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_plot (label, uri) VALUES ('White Volta River', 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-White_Volta_River') ON CONFLICT DO NOTHING;

-- ============================================================================
-- PART 11.6: Insert observation_desc_plot entries linking properties to thesaurus
-- Uses procedure_desc_id = 1 (FAO GfSD 2006)
-- ============================================================================

-- soilClassificationFAOProperty observations
INSERT INTO core.observation_desc_plot (property_desc_plot_id, thesaurus_desc_plot_id, procedure_desc_id)
SELECT p.property_desc_plot_id, t.thesaurus_desc_plot_id, 1
FROM core.property_desc_plot p, core.thesaurus_desc_plot t
WHERE p.uri = 'http://w3id.org/glosis/model/profile/soilClassificationFAOProperty'
  AND t.uri LIKE 'http://w3id.org/glosis/model/codelists/soilClassificationFAOValueCode-%'
ON CONFLICT DO NOTHING;

-- SoilClassification observations (Ghana soil series)
INSERT INTO core.observation_desc_plot (property_desc_plot_id, thesaurus_desc_plot_id, procedure_desc_id)
SELECT p.property_desc_plot_id, t.thesaurus_desc_plot_id, 1
FROM core.property_desc_plot p, core.thesaurus_desc_plot t
WHERE p.uri = 'http://w3id.org/glosis/model/profile/SoilClassification'
  AND t.uri LIKE 'http://w3id.org/glosis/model/codelists/soilClassificationValueCode-%'
ON CONFLICT DO NOTHING;

-- LandformComplex observations
INSERT INTO core.observation_desc_plot (property_desc_plot_id, thesaurus_desc_plot_id, procedure_desc_id)
SELECT p.property_desc_plot_id, t.thesaurus_desc_plot_id, 1
FROM core.property_desc_plot p, core.thesaurus_desc_plot t
WHERE p.uri = 'http://w3id.org/glosis/model/siteplot/LandformComplex'
  AND t.uri LIKE 'http://w3id.org/glosis/model/codelists/landformComplexValueCode-%'
ON CONFLICT DO NOTHING;

-- parentLithologyProperty observations
INSERT INTO core.observation_desc_plot (property_desc_plot_id, thesaurus_desc_plot_id, procedure_desc_id)
SELECT p.property_desc_plot_id, t.thesaurus_desc_plot_id, 1
FROM core.property_desc_plot p, core.thesaurus_desc_plot t
WHERE p.uri = 'http://w3id.org/glosis/model/siteplot/parentLithologyProperty'
  AND t.uri LIKE 'http://w3id.org/glosis/model/codelists/parentLithologyValueCode-%'
ON CONFLICT DO NOTHING;

-- infiltrationRateClassProperty observations
INSERT INTO core.observation_desc_plot (property_desc_plot_id, thesaurus_desc_plot_id, procedure_desc_id)
SELECT p.property_desc_plot_id, t.thesaurus_desc_plot_id, 1
FROM core.property_desc_plot p, core.thesaurus_desc_plot t
WHERE p.uri = 'http://w3id.org/glosis/model/common/infiltrationRateClassProperty'
  AND t.uri LIKE 'http://w3id.org/glosis/model/codelists/infiltrationRateClassValueCode-%'
ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 12: Physico-chemical observations for Plot (numeric plot properties)
-- ============================================================================
-- This section adds support for numeric properties measured at the plot level,
-- such as RockDpth (Soil Depth to Bedrock).
-- Requires the observation_phys_chem_plot and result_phys_chem_plot tables
-- from the v1.7 schema migration.

-- Add Centimetre unit of measure (for depth measurements)
INSERT INTO core.unit_of_measure (label, uri)
VALUES ('Centimetre', 'http://qudt.org/vocab/unit/CentiM')
ON CONFLICT DO NOTHING;

-- Add Soil Depth to Bedrock property to property_phys_chem
-- Note: This property already exists in property_desc_plot as a descriptive property,
-- but we need it in property_phys_chem for numeric observations.
INSERT INTO core.property_phys_chem (label, uri)
VALUES ('Soil Depth to Bedrock', 'http://w3id.org/glosis/model/common/soilDepthBedrockProperty')
ON CONFLICT DO NOTHING;

-- Add a generic field observation procedure for depth measurements
-- This is used when no specific laboratory procedure is applicable
INSERT INTO core.procedure_phys_chem (label, uri)
VALUES ('Field observation', 'http://w3id.org/glosis/model/procedure/fieldObservation')
ON CONFLICT DO NOTHING;

-- RockDpth - Soil Depth to Bedrock observation for plots
-- (Field observation, Centimetre, min 0)
INSERT INTO core.observation_phys_chem_plot
       (property_phys_chem_id, procedure_phys_chem_id, unit_of_measure_id, value_min)
VALUES (
    (SELECT property_phys_chem_id FROM core.property_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/common/soilDepthBedrockProperty'),
    (SELECT procedure_phys_chem_id FROM core.procedure_phys_chem
     WHERE uri = 'http://w3id.org/glosis/model/procedure/fieldObservation'),
    (SELECT unit_of_measure_id FROM core.unit_of_measure
     WHERE uri = 'http://qudt.org/vocab/unit/CentiM'),
    0
) ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 13: Specimen descriptive observations (categorical specimen properties)
-- ============================================================================
-- This section adds support for descriptive properties at the specimen level,
-- such as COAsFrg (Coarse Fragments Abundance).

-- Add Coarse Fragments property to property_desc_specimen (for categorical observations)
INSERT INTO core.property_desc_specimen (label, uri)
VALUES ('Coarse Fragments', 'http://w3id.org/glosis/model/layerhorizon/CoarseFragments')
ON CONFLICT DO NOTHING;

-- Add Coarse Fragments Abundance thesaurus entries to thesaurus_desc_specimen
-- Using rockAbundanceValueCode pattern: V=Very few, C=Common, F=Few, A=Abundant, M=Many, D=Dominant
INSERT INTO core.thesaurus_desc_specimen (label, definition) VALUES ('Very few', 'http://w3id.org/glosis/model/codelists/rockAbundanceValueCode-V') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_specimen (label, definition) VALUES ('Common', 'http://w3id.org/glosis/model/codelists/rockAbundanceValueCode-C') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_specimen (label, definition) VALUES ('Few', 'http://w3id.org/glosis/model/codelists/rockAbundanceValueCode-F') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_specimen (label, definition) VALUES ('Abundant', 'http://w3id.org/glosis/model/codelists/rockAbundanceValueCode-A') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_specimen (label, definition) VALUES ('Many', 'http://w3id.org/glosis/model/codelists/rockAbundanceValueCode-M') ON CONFLICT DO NOTHING;
INSERT INTO core.thesaurus_desc_specimen (label, definition) VALUES ('Dominant', 'http://w3id.org/glosis/model/codelists/rockAbundanceValueCode-D') ON CONFLICT DO NOTHING;

-- Link CoarseFragments property to its thesaurus entries
-- Uses procedure_desc_id = 1 (FAO GfSD 2006)
INSERT INTO core.observation_desc_specimen (property_desc_specimen_id, thesaurus_desc_specimen_id, procedure_desc_id)
SELECT p.property_desc_specimen_id, t.thesaurus_desc_specimen_id, 1
FROM core.property_desc_specimen p, core.thesaurus_desc_specimen t
WHERE p.uri = 'http://w3id.org/glosis/model/layerhorizon/CoarseFragments'
  AND t.definition LIKE 'http://w3id.org/glosis/model/codelists/rockAbundanceValueCode-%'
ON CONFLICT DO NOTHING;


-- ============================================================================
-- PART 14: RBAC Role Permissions
-- ============================================================================
-- Project-specific RBAC role permissions for GhaSIS
-- Adapt role names (ghasis_r, ghasis_w) for other projects

-- Role Definitions (create if not exist)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ghasis_r') THEN
        CREATE ROLE ghasis_r NOLOGIN;
        COMMENT ON ROLE ghasis_r IS 'GhaSIS read-only role';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ghasis_w') THEN
        CREATE ROLE ghasis_w NOLOGIN;
        COMMENT ON ROLE ghasis_w IS 'GhaSIS read-write role';
    END IF;
END $$;


-- Schema Access (required for all operations)
GRANT USAGE ON SCHEMA core TO ghasis_r;
GRANT USAGE ON SCHEMA core TO ghasis_w;
GRANT USAGE ON SCHEMA metadata TO ghasis_r;
GRANT USAGE ON SCHEMA metadata TO ghasis_w;


-- ETL Functions (from etl.sql)
-- Write-only: these functions perform INSERT operations
GRANT EXECUTE ON FUNCTION core.etl_insert_individual(text, text) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_address(text, text) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_organisation(text, text, text, text, integer) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_organisation_individual(integer, integer, text) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_site(integer, integer, text, text) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_site_project(integer, integer) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_plot(text, integer, numeric, text, text, numeric, text, text) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_plot_individual(integer, integer) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_result_desc_plot(bigint, text, text) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_specimen(text, integer, integer, integer, integer, integer) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_insert_result_phys_chem_specimen(integer, integer, integer, numeric) TO ghasis_w;


-- Data Management Functions (from current.sql / migrations)
-- Write-only: these functions perform DELETE operations
GRANT EXECUTE ON FUNCTION core.etl_delete_project_data(text) TO ghasis_w;
GRANT EXECUTE ON FUNCTION core.etl_erase_all_data() TO ghasis_w;


-- Plot Numeric Extension
-- Only applied if plot numeric extension is installed
-- Tables and functions checked separately (functions may be in uncommitted migration)
DO $$
BEGIN
    -- Tables
    IF EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'core' AND table_name = 'observation_phys_chem_plot'
    ) THEN
        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.observation_phys_chem_plot TO ghasis_r;
        GRANT ALL ON TABLE core.observation_phys_chem_plot TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.result_phys_chem_plot TO ghasis_r;
        GRANT ALL ON TABLE core.result_phys_chem_plot TO ghasis_w;

        RAISE NOTICE 'Plot numeric extension table permissions applied.';
    ELSE
        RAISE NOTICE 'Plot numeric extension tables not installed - skipping table permissions.';
    END IF;

    -- Functions (check separately - may be in uncommitted migration)
    IF EXISTS (
        SELECT 1 FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'core' AND p.proname = 'etl_insert_result_phys_chem_plot'
    ) THEN
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_phys_chem_plot(integer, integer, integer, numeric) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.check_result_value_plot() TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.check_result_value_plot() TO ghasis_w;

        RAISE NOTICE 'Plot numeric extension function permissions applied.';
    ELSE
        RAISE NOTICE 'Plot numeric extension functions not installed - skipping function permissions.';
    END IF;
END $$;


-- Text Extension
-- Only applied if text extension is installed
-- Tables and functions checked separately (functions may be in uncommitted migration)
DO $$
BEGIN
    -- Tables
    IF EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'core' AND table_name = 'property_text'
    ) THEN
        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.property_text TO ghasis_r;
        GRANT ALL ON TABLE core.property_text TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.observation_text_plot TO ghasis_r;
        GRANT ALL ON TABLE core.observation_text_plot TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.observation_text_specimen TO ghasis_r;
        GRANT ALL ON TABLE core.observation_text_specimen TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.observation_text_element TO ghasis_r;
        GRANT ALL ON TABLE core.observation_text_element TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.result_text_plot TO ghasis_r;
        GRANT ALL ON TABLE core.result_text_plot TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.result_text_specimen TO ghasis_r;
        GRANT ALL ON TABLE core.result_text_specimen TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.result_text_element TO ghasis_r;
        GRANT ALL ON TABLE core.result_text_element TO ghasis_w;

        RAISE NOTICE 'Text extension table permissions applied.';
    ELSE
        RAISE NOTICE 'Text extension tables not installed - skipping table permissions.';
    END IF;

    -- Functions (check separately - may be in uncommitted migration)
    IF EXISTS (
        SELECT 1 FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'core' AND p.proname = 'etl_insert_result_text_plot'
    ) THEN
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_text_plot(integer, text, text) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_text_specimen(integer, text, text) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_text_element(integer, text, text) TO ghasis_w;

        RAISE NOTICE 'Text extension function permissions applied.';
    ELSE
        RAISE NOTICE 'Text extension functions not installed - skipping function permissions.';
    END IF;
END $$;


-- Specimen/Element Descriptive URI Extension
-- Only applied if functions exist (may be in uncommitted migration)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'core' AND p.proname = 'etl_insert_result_desc_specimen'
    ) THEN
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_desc_specimen(integer, text, text) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_desc_element(integer, text, text) TO ghasis_w;

        RAISE NOTICE 'Specimen/element descriptive URI extension permissions applied.';
    ELSE
        RAISE NOTICE 'Specimen/element descriptive URI extension not installed - skipping permissions.';
    END IF;
END $$;


-- Spectral Extension Tables and Functions (from spectral_extension.sql)
-- Tables and functions checked separately for consistency
DO $$
BEGIN
    -- Tables
    IF EXISTS (
        SELECT 1 FROM information_schema.tables
        WHERE table_schema = 'core' AND table_name = 'sensor'
    ) THEN
        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.sensor TO ghasis_r;
        GRANT ALL ON TABLE core.sensor TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.procedure_spectral TO ghasis_r;
        GRANT ALL ON TABLE core.procedure_spectral TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.observation_spectral TO ghasis_r;
        GRANT ALL ON TABLE core.observation_spectral TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.result_spectral_specimen TO ghasis_r;
        GRANT ALL ON TABLE core.result_spectral_specimen TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.calibration_set TO ghasis_r;
        GRANT ALL ON TABLE core.calibration_set TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.calibration_set_result_specimen TO ghasis_r;
        GRANT ALL ON TABLE core.calibration_set_result_specimen TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.model_spectral TO ghasis_r;
        GRANT ALL ON TABLE core.model_spectral TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.observation_spectral_derived_specimen TO ghasis_r;
        GRANT ALL ON TABLE core.observation_spectral_derived_specimen TO ghasis_w;

        GRANT REFERENCES, TRIGGER, SELECT ON TABLE core.result_spectral_derived_specimen TO ghasis_r;
        GRANT ALL ON TABLE core.result_spectral_derived_specimen TO ghasis_w;

        RAISE NOTICE 'Spectral extension table permissions applied.';
    ELSE
        RAISE NOTICE 'Spectral extension tables not installed - skipping table permissions.';
    END IF;

    -- Functions (check separately)
    IF EXISTS (
        SELECT 1 FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'core' AND p.proname = 'etl_insert_result_spectral_specimen'
    ) THEN
        -- Read-only: check function (no mutations)
        GRANT EXECUTE ON FUNCTION core.check_value_result_spectral_derived_specimen() TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.check_value_result_spectral_derived_specimen() TO ghasis_w;

        -- Write-only: insert functions
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_spectral_specimen(integer, integer, text, integer, text) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_insert_result_spectral_derived_specimen(integer, integer, integer, integer, numeric) TO ghasis_w;

        RAISE NOTICE 'Spectral extension function permissions applied.';
    ELSE
        RAISE NOTICE 'Spectral extension functions not installed - skipping function permissions.';
    END IF;
END $$;


-- ISO 28258 Bridge Functions (from iso28258_bridge/functions.sql)
DO $$
BEGIN
    -- Check if bridge functions are installed
    IF EXISTS (
        SELECT 1 FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'core' AND p.proname = 'bridge_process_all'
    ) THEN
        -- Helper functions (read-only)
        GRANT EXECUTE ON FUNCTION core.bridge_has_spectral_extension() TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_has_spectral_extension() TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.bridge_has_plot_phys_chem() TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_has_plot_phys_chem() TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.bridge_has_text_extension() TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_has_text_extension() TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.bridge_has_specimen_desc_uri() TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_has_specimen_desc_uri() TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.generate_code(TEXT, INT) TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.generate_code(TEXT, INT) TO ghasis_w;

        -- Bridge process functions (create materialized views)
        GRANT EXECUTE ON FUNCTION core.bridge_process_observation(JSON, TEXT, DATE) TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_process_observation(JSON, TEXT, DATE) TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.bridge_process_profile(JSON, TEXT, DATE) TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_process_profile(JSON, TEXT, DATE) TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.bridge_process_layer(TEXT, DATE) TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_process_layer(TEXT, DATE) TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.bridge_process_all(JSON, TEXT, DATE) TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_process_all(JSON, TEXT, DATE) TO ghasis_w;

        GRANT EXECUTE ON FUNCTION core.bridge_process_profile_with_plot_numeric(DATE) TO ghasis_r;
        GRANT EXECUTE ON FUNCTION core.bridge_process_profile_with_plot_numeric(DATE) TO ghasis_w;

        RAISE NOTICE 'ISO 28258 Bridge function permissions applied.';
    ELSE
        RAISE NOTICE 'ISO 28258 Bridge not installed - skipping bridge permissions.';
    END IF;
END $$;


-- ============================================================================
-- PART 14: Grant permissions for ISO 28258 v1.8 bulk functions
-- ============================================================================

-- Bulk insert functions for ghasis_w role (only if functions exist)
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_proc p
        JOIN pg_namespace n ON p.pronamespace = n.oid
        WHERE n.nspname = 'core' AND p.proname = 'etl_bulk_insert_sites_projects'
    ) THEN
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_desc_plot_results(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_desc_specimen_results(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_individuals(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_phys_chem_plot_results(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_phys_chem_specimen_results(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_plot_individuals(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_plots(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_sites_projects(jsonb, text) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_specimens(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_text_plot_results(jsonb) TO ghasis_w;
        GRANT EXECUTE ON FUNCTION core.etl_bulk_insert_text_specimen_results(jsonb) TO ghasis_w;

        RAISE NOTICE 'ISO 28258 v1.8 bulk function permissions applied.';
    ELSE
        RAISE NOTICE 'ISO 28258 v1.8 bulk functions not installed - skipping permissions.';
    END IF;
END $$;


-- ============================================================================
-- PART 15: Missing table permissions for data ingestion
-- ============================================================================

-- Core data tables - write permissions for ghasis_w, read for ghasis_r
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'site') THEN
        GRANT SELECT ON TABLE core.site TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.site TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'plot') THEN
        GRANT SELECT ON TABLE core.plot TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.plot TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'specimen') THEN
        GRANT SELECT ON TABLE core.specimen TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.specimen TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'element') THEN
        GRANT SELECT ON TABLE core.element TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.element TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'profile') THEN
        GRANT SELECT ON TABLE core.profile TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.profile TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'surface') THEN
        GRANT SELECT ON TABLE core.surface TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.surface TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'site_project') THEN
        GRANT SELECT ON TABLE core.site_project TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.site_project TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'plot_individual') THEN
        GRANT SELECT ON TABLE core.plot_individual TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.plot_individual TO ghasis_w;
    END IF;
END $$;

-- Metadata tables - write permissions for ghasis_w, read for ghasis_r
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'metadata' AND tablename = 'individual') THEN
        GRANT SELECT ON TABLE metadata.individual TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE metadata.individual TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'metadata' AND tablename = 'organisation') THEN
        GRANT SELECT ON TABLE metadata.organisation TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE metadata.organisation TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'metadata' AND tablename = 'address') THEN
        GRANT SELECT ON TABLE metadata.address TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE metadata.address TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'metadata' AND tablename = 'organisation_individual') THEN
        GRANT SELECT ON TABLE metadata.organisation_individual TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE metadata.organisation_individual TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'metadata' AND tablename = 'organisation_unit') THEN
        GRANT SELECT ON TABLE metadata.organisation_unit TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE metadata.organisation_unit TO ghasis_w;
    END IF;
END $$;

-- Result tables (not already granted in 000001 migration)
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'result_desc_plot') THEN
        GRANT SELECT ON TABLE core.result_desc_plot TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.result_desc_plot TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'result_desc_specimen') THEN
        GRANT SELECT ON TABLE core.result_desc_specimen TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.result_desc_specimen TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'result_desc_element') THEN
        GRANT SELECT ON TABLE core.result_desc_element TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.result_desc_element TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'result_phys_chem') THEN
        GRANT SELECT ON TABLE core.result_phys_chem TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.result_phys_chem TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'result_phys_chem_specimen') THEN
        GRANT SELECT ON TABLE core.result_phys_chem_specimen TO ghasis_r;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE core.result_phys_chem_specimen TO ghasis_w;
    END IF;
END $$;

-- Observation tables for lookups (not already granted in 000001 migration)
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'observation_desc_plot') THEN
        GRANT SELECT ON TABLE core.observation_desc_plot TO ghasis_r;
        GRANT SELECT ON TABLE core.observation_desc_plot TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'observation_desc_specimen') THEN
        GRANT SELECT ON TABLE core.observation_desc_specimen TO ghasis_r;
        GRANT SELECT ON TABLE core.observation_desc_specimen TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'observation_desc_element') THEN
        GRANT SELECT ON TABLE core.observation_desc_element TO ghasis_r;
        GRANT SELECT ON TABLE core.observation_desc_element TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'observation_phys_chem') THEN
        GRANT SELECT ON TABLE core.observation_phys_chem TO ghasis_r;
        GRANT SELECT ON TABLE core.observation_phys_chem TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'observation_phys_chem_specimen') THEN
        GRANT SELECT ON TABLE core.observation_phys_chem_specimen TO ghasis_r;
        GRANT SELECT ON TABLE core.observation_phys_chem_specimen TO ghasis_w;
    END IF;
END $$;

-- Property and thesaurus tables for lookups (read-only for both roles)
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'project') THEN
        GRANT SELECT ON TABLE core.project TO ghasis_r;
        GRANT SELECT ON TABLE core.project TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'property_desc_plot') THEN
        GRANT SELECT ON TABLE core.property_desc_plot TO ghasis_r;
        GRANT SELECT ON TABLE core.property_desc_plot TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'property_desc_specimen') THEN
        GRANT SELECT ON TABLE core.property_desc_specimen TO ghasis_r;
        GRANT SELECT ON TABLE core.property_desc_specimen TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'property_desc_element') THEN
        GRANT SELECT ON TABLE core.property_desc_element TO ghasis_r;
        GRANT SELECT ON TABLE core.property_desc_element TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'property_phys_chem') THEN
        GRANT SELECT ON TABLE core.property_phys_chem TO ghasis_r;
        GRANT SELECT ON TABLE core.property_phys_chem TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'thesaurus_desc_plot') THEN
        GRANT SELECT ON TABLE core.thesaurus_desc_plot TO ghasis_r;
        GRANT SELECT ON TABLE core.thesaurus_desc_plot TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'thesaurus_desc_specimen') THEN
        GRANT SELECT ON TABLE core.thesaurus_desc_specimen TO ghasis_r;
        GRANT SELECT ON TABLE core.thesaurus_desc_specimen TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'thesaurus_desc_element') THEN
        GRANT SELECT ON TABLE core.thesaurus_desc_element TO ghasis_r;
        GRANT SELECT ON TABLE core.thesaurus_desc_element TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'procedure_phys_chem') THEN
        GRANT SELECT ON TABLE core.procedure_phys_chem TO ghasis_r;
        GRANT SELECT ON TABLE core.procedure_phys_chem TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'unit_of_measure') THEN
        GRANT SELECT ON TABLE core.unit_of_measure TO ghasis_r;
        GRANT SELECT ON TABLE core.unit_of_measure TO ghasis_w;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'core' AND tablename = 'specimen_prep_process') THEN
        GRANT SELECT ON TABLE core.specimen_prep_process TO ghasis_r;
        GRANT SELECT ON TABLE core.specimen_prep_process TO ghasis_w;
    END IF;
END $$;

-- Sequence permissions for auto-generated IDs
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'core') THEN
        GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA core TO ghasis_w;
        GRANT SELECT ON ALL SEQUENCES IN SCHEMA core TO ghasis_r;
    END IF;
END $$;

DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = 'metadata') THEN
        GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA metadata TO ghasis_w;
        GRANT SELECT ON ALL SEQUENCES IN SCHEMA metadata TO ghasis_r;
    END IF;
END $$;
