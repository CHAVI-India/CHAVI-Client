# Graph Report - CHAVI-Client  (2026-12-18)

## Corpus Check
- 734 files · ~1,554,355 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 279 file(s) not represented in the graph (top: .doctree 152, .csv 69, (none) 24)

## Summary
- 14238 nodes · 32629 edges · 738 communities (333 shown, 405 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 3827 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3660c404`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- extractor/tasks.py
- extractor/views.py
- .build_extraction_model
- InstructorExtractionService
- patient_data.py
- ProcessedText
- RemoteDICOMNode
- DICOM Archive — Docker deployment
- .stage_extract
- dicom_server/views.py
- QRClientTests
- list_views.py
- task_recover_stuck_batches
- Patient
- TaskRun
- Clinical List Views
- deid_approach_b.py
- form_views.py
- data_import/models.py
- table_fixtures.py
- Data Import Model Writers
- qe
- django_db
- Bulk Patient Study Query
- styleguide/views.py
- Data Import Field Introspection
- extractor/admin.py
- Django Admin Registrations
- JSONGeneratorService
- django_db_models_deletion
- Admin Export Resources & Settings
- 0035_recover_archived_studies.py
- LLM Extraction UI Pages
- ._converted
- ae
- make_test_dataset
- EmbeddingConfiguration
- RoleGroupTests
- django_core_validators
- Os
- BulkScheduleForm
- DICOM Instance Selection
- Qu
- Patient
- review.py
- find_studies_with_series
- lookup/views.py
- url_policy.py
- ArchivedStudy
- LookupLaterality
- jedison.js
- Li
- Allauth Auth UI
- lookup/serializers.py
- ArchiveLocationForm
- RetrievalBatchPatient
- tests_task_resume.py
- EmbeddingIndexTests
- MigrationBase
- LlmNerClient
- DICOMStudyAdmin
- je
- lt
- deid_span_ab_test.py
- ls
- Data Import Wizard
- gi
- Se
- Step1UploadCSVForm
- $n
- Os
- nu
- TemplateView
- pa
- test_frontend.py
- StagedPipelineTests
- $e
- xs
- ExtractionJob
- ArchivePermissionRequiredMixin
- find_patient
- oe
- DICOM Server
- 0029_rbac_roles.py
- pdf_converters.py
- Vs
- Select2WidgetMixin
- os
- i
- pipeline_test.py
- logging
- c
- main.js
- clinical_data_deidentification.py
- DICOM Archive
- EnsureModelsReadyTests
- LlmNerClient
- TextDeidentificationService
- i
- build_table_question_prompt
- K
- text_deidentification.py
- BulkDICOMMatchingView
- re
- make_field
- re
- Li
- LlmDeidEndToEndTests
- resolve_spans
- DiagnosisImportSerializer
- chunk_text
- en
- Iu
- TestLocationCrud
- _SourceIndex
- GapFillTests
- 0011_databasefield_relation_content_type_and_more.py
- ModelPermissionMixin
- chunk_text
- system1_judge.py
- components
- 0034_fix_dicomstudy_folder_paths.py
- ClinicalAllowlistTests
- le
- is
- DurationFilterTests
- ee
- test_bulk_schedule.py
- ExtractionPlanTests
- TableFidelityWiringTests
- In
- Django Admin UI
- AccountAdapter
- import_serializers.py
- PatientDataExportView
- CsvRowPipelineTests
- README.md
- Be
- DICOM Data Export
- EpigeneticData
- Be
- extractor_filters.py
- a
- Bulk DICOM Import
- Xe
- postprocess_markdown
- Xe
- register
- TestTaskStatusView
- ue
- $n
- De-identification
- AdverseEffectsResource
- ComorbidityResource
- ConcomitantMedicationsResource
- CytogeneticsResource
- EmbeddingIndexTests
- EpigeneticDataResource
- GeneExpressionDataResource
- GermlineGenomicAlterationsResource
- embeddings.py
- LaboratoryResultsResource
- LookupEmbedding
- BulkScheduleForm
- deidentify_dicom_study_task
- OutcomeResource
- PathologyResource
- PatientAssessmentResource
- PatientOutcomeResource
- PatientReportedOutcomeResource
- RadiotherapyDoseVolumeDataResource
- RadiotherapyResource
- RadiotherapyVolumeResource
- fn
- StageInformationResource
- SurgeryResource
- SymptomResource
- vi
- SystemicTherapyScheduleResource
- TaskResultAdmin
- _TableNormalizer
- render_markdown_for_review
- ._execute_table_call
- Cytogenetics
- qa
- DateFormatParser
- GermlineGenomicAlterations
- te
- ye
- a
- ye
- ._selected
- Ve
- 0034_seed_default_pipeline.py
- z
- Ii
- H
- LiveDicomServerTest
- CHAVI-Client
- ImportSessionListView
- OpenMedNerRecognizer
- A
- pa
- Base Layout & Auth
- Patient Management
- Task Management
- AdverseEffectImportSerializer
- ComorbidityImportSerializer
- ui
- EpigeneticDataImportSerializer
- te
- data_import/forms.py
- DICOMStudyListView
- LaboratoryResultsImportSerializer
- LesionResponseImportSerializer
- D
- PatientAssessmentImportSerializer
- H
- PatientReportedOutcomeImportSerializer
- DoclingSeedMigrationTests
- SurgeryImportSerializer
- SystemicTherapyImportSerializer
- zt
- views_lookup_embeddings.py
- Independent Validation — MedDeID English Synthetic Benchmark
- BaseCommand
- jquery.min.js
- 0002_comorbidity_comorbidity_resolved_and_more.py
- 0006_alter_symptom_duration_of_symptom.py
- 0009_patientdicomfile_processed_and_more.py
- Se
- matcherFromTokens
- LookupAJCCTStageDescriptor
- LookupAbstract
- .get_export_resource_class
- .get_model_hierarchy
- KwargComponent
- .get_export_resource_class
- _auto_retrieve_patient_node
- FolderPathMigrationTests
- Te
- LookupIHCAntibody
- de
- TaskRunResumeRetryViewTests
- classifier.py
- 0007_databasetable_date_validation_pairs.py
- OtherTreatment
- Plan: Docling PDF converter + rendered Markdown review views
- .refreshDisabledState
- 0025_alter_clientconfiguration_context_size_and_more.py
- 0027_model_max_tokens_nullable.py
- Migration Diagnostic and Repair Scripts
- select2.full.min.js
- PatientListFilterTests
- bulk_selection.py
- Results
- Ya
- Utils
- client_app/forms.py
- html/_static/english-stemmer.js
- _build/_static/english-stemmer.js
- SelectAdapter
- CeleryProgressBar
- n
- LookupOutcomeType
- review.js
- FK Relationship Tracking
- Extractor App (LLM Extraction)
- Index (page)
- Indian Locations Reference Data
- Indian Names Reference Data
- zt
- API Connection Testing
- Pydantic Model Builder
- html/_static/searchtools.js
- _build/_static/searchtools.js
- json
- RelatedObjectLookups.js
- XRegExp
- LookupPathologyDescriptors
- webauthn-json.js
- Body
- Ks
- draw
- Ks
- gs
- test_j2k_roundtrip.py
- .get_template_data
- ForeignKeyInitMixin
- AttachBody
- _classCallCheck
- Headers
- chaviclient-dicom
- LookupRadiotherapyType
- .readthedocs.yaml
- actions.js
- domManip
- BaseSelection
- PatientAutoRetrievalSignalTests
- LoopbackSCPTests
- kn
- find_patient
- Containers
- Help Text Expansion Plan (client_app models)
- Search
- _upsert_study
- LintUITest
- LlmNerRecognizer
- Information about icons in this directory
- data_import/models.py
- Animation
- InputData
- Tags
- webauthn.js
- bi
- bi
- Da
- chaviclient-database
- qn
- Lookup App API Integration
- LookupSizeUnits
- FileImportJSON
- ks
- UrlTemplate
- js/wNumb.min.js
- wnumb/wNumb.min.js
- TestLocationTestView
- Da
- LookupStagingSystem
- chaviclient-celery-beat
- chaviclient-celery-deid-worker
- chaviclient-celery-worker
- chaviclient-database
- chaviclient-django
- chaviclient-proxy
- chaviclient-rabbitmq
- viewsets.py
- qe
- django
- TestCase
- TestPageRendering
- static/extractor/review.js
- make_rt_dataset
- LookupAJCCNStageDescriptor
- t
- s
- LlmDeidEndToEndTests
- SemanticSearchService
- invertBmp
- TestManualTriggers
- ImmnuohistochemistryResource
- LesionResponseResource
- LookupNodalAssessmentType
- pandas
- 0006_lookup_presentation.py
- BulkPatientListTests
- 0007_lookup_outcome_type.py
- FileImportUUIDValues
- nodeName
- SomaticGenomicAlterationsResource
- ._initBody
- primitiveToNode
- LookupRadiotherapyVolumeType
- 0009_lookup_response_type.py
- services
- healthcheck
- 0013_lookup_treatment_sequence.py
- Client-App Model Docstrings Implementation Plan
- diagnose-migrations.sh
- repair-migrations.sh
- 0042_seed_docling_conversion_method.py
- api.js
- 0012_lookup_treatment_intent.py
- PdfConversionMethod
- ThemeUnfold
- ajax-form.js
- html/_static/language_data.js
- _build/_static/language_data.js
- 0014_lookup_systemic_agent.py
- LookupComorbidity
- export_selectable_fields.js
- 0020_lookup_ajcc_suffix.py
- js/alpine.persist.js
- 0016_lookup_drug_route.py
- html/_static/doctools.js
- _highlight
- _build/_static/doctools.js
- _highlight
- 0018_lookup_outcome.py
- 0021_lookup_ajcc_prefix.py
- 0025_lookup_diagnostic_modality.py
- resources.py
- 0029_lookup_pathology.py
- Command
- django_apps
- Vs
- DicomFrontendTestCase
- _serialize_patient_clinical_data
- 0023_lookup_ajcc_nstage.py
- RbacPermissionRequiredMixin
- 0024_lookup_ajcc_mstage.py
- 0035_lookup_radiotherapy_technique.py
- _parse_entity_output
- 0030_lookup_grade.py
- 0042_lookup_systemic_regimen.py
- ChunkedEmbeddingServiceTests
- 0047_lookup_radiotherapy_anatomical_location.py
- LookupAJCCMStageDescriptor
- LookupStagingType
- OtherTreatmentResource
- 0039_lookup_margin_status.py
- nt
- 0005_lookup_fma_code.py
- LookupExpressionUnits
- Je
- LookupGrade
- 0011_lookup_cosmic.py
- probe_qr_capabilities
- LookupSymptoms
- LookupPerformanceStatus
- bi
- 0040_lookup_treatment_effect.py
- 0043_lookup_mass_units.py
- markdown_view.js
- 0043_seed_pymupdf_conversion_method.py
- 0041_seed_builtin_conversion_methods.py
- URL
- 0038_lookup_ihc_staining_intensity.py
- LookupSeverity
- 0050_lookup_severity.py
- 0010_lookup_uniprot.py
- LookupTreatmentSequence
- DoclingOptionsTests
- ds
- 0055_lookup_cytogentic_abnormality_units.py
- verify_easyocr_model_store.sh
- 0045_seed_docling_v2_conversion_method.py
- PatientAssessmentListView
- theme.js
- AjaxAdapter
- CeleryWebSocketProgressBar
- 0033_lookup_radiotherapy_modality.py
- RtInstanceSelectionE2ETests
- Task 8: Treatment tables
- Stepper
- MedDeID English synthetic data v3
- 0057_lookup_surgical_procedure.py
- 0037_lookup_ihc_result.py
- initSidebarQuickFilter
- urlify.js
- resolve
- initHeavy
- hi
- BulkActionToolbar
- be
- 0022_lookup_ajcc_tstage.py
- 0044_lookup_length_units.py
- ui.py
- FilterBar
- hi
- 0051_lookup_ihc_antibody.py
- DiagnosisListView
- html/_static/documentation_options.js
- _build/_static/documentation_options.js
- SOFTWARE-AND-MODEL-LICENSING.md
- INSTALL_PGVECTOR.sh
- inspect
- 0052_lookup_comorbidity.py
- 0054_lookup_gene_expression_units.py
- EpigeneticDataListView
- l
- Accordion
- 0034_lookup_radiotherapy_type.py
- 0036_lookup_clinical_significance.py
- staticfiles/extractor/markdown_view.js
- 0053_lookup_performance_status.py
- InfiniteScroll
- Button
- D
- Card
- FeatureTile
- LinkChip
- LogFeed
- Message
- Pe
- PageHeader
- SearchBar
- import_filters.py
- PathologyAdmin
- Comorbidity
- Symptom
- norm_value
- PymupdfSeedMigrationTests
- .insertLineBreak
- export_dicom_data
- Task 6: Pathology and pathology-linked lab tables
- 0004_lookup_icd_code.py
- buildAstral
- getContextualTokenSeparator
- LookupClinicalSignificance
- LookupDoseUnits
- LookupGene
- LookupLaboratoryTest
- LookupLesionType
- LookupRadiotherapyTechnique
- LookupResponseType
- 0017_lookup_ctcae_grade.py
- LookupStageDescriptor
- 0019_lookup_staging_system.py
- LookupSystemicAgent
- LookupVolumeUnits
- 0027_lookup_radiotherapy_volume_type.py
- 0028_lookup_stage_descriptor.py
- 0031_lookup_pathology_descriptors.py
- 0032_lookup_major_cancer_category.py
- file_processor.py
- EpigeneticData
- GermlineGenomicAlterations
- LaboratoryResults
- Lesion
- LesionResponse
- Outcome
- PatientReportedOutcome
- RadiotherapyDoseVolumeData
- SomaticGenomicAlterations
- StageInformation
- 0045_lookup_dose_units.py
- 0046_lookup_lab_value_units.py
- LegacyImportTaskTests
- 0048_lookup_laboratory_test.py
- .test_task_fails_fast_when_get_not_negotiated
- DeidPatientListView
- DiagnosisAdmin
- import_serializers.py
- deid_list.py
- DiagnosisResource
- LesionResource
- SystemicTherapyResource
- 0058_lookup_nodal_assessment_type.py
- A
- _link_series_references
- 0015_lookup_units.py
- 0026_lookup_systemictherapy_type.py
- 0041_lookup_staging_type.py
- ComorbidityImportSerializer
- CytogeneticsImportSerializer
- EpigeneticDataImportSerializer
- Pagination
- GeneExpressionDataImportSerializer
- GermlineGenomicAlterationsImportSerializer
- CheckCard
- ImmunohistochemistryImportSerializer
- LaboratoryResultsImportSerializer
- LesionResponseImportSerializer
- OtherTreatmentImportSerializer
- Progress
- OutcomeImportSerializer
- createCache
- PatientAssessmentImportSerializer
- PatientOutcomeImportSerializer
- PatientReportedOutcomeImportSerializer
- RadiotherapyImportSerializer
- SurgeryImportSerializer
- SystemicTherapyImportSerializer
- SymptomImportSerializer
- SomaticGenomicAlterationsImportSerializer
- _get_storage_uids

## God Nodes (most connected - your core abstractions)
1. `Patient` - 139 edges
2. `lt()` - 136 edges
3. `DICOMStudy` - 129 edges
4. `c()` - 118 edges
5. `is` - 115 edges
6. `UnifiedClinicalDataResource` - 114 edges
7. `TaskRun` - 112 edges
8. `gi` - 87 edges
9. `gi` - 87 edges
10. `RemoteDICOMNode` - 83 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: System-1 judge service (`extractor/services/system1_judge.py`)` --references--> `ClientConfiguration`  [INFERRED]
  docs/superpowers/plans/2026-10-17-deid-pipeline-config.md → extractor/models.py
- `Recommendation` --references--> `ClientConfiguration`  [INFERRED]
  docs/superpowers/plans/2026-10-17-deid-pipeline-test.md → extractor/models.py
- ``TextDeidentificationPipelineConfig` (new)` --references--> `TextDeidentificationPipelineConfig`  [INFERRED]
  docs/superpowers/plans/2026-10-17-deid-pipeline-config.md → extractor/models.py
- `3.2 Seed migration `extractor/migrations/0042_seed_docling_conversion_method.py`` --references--> `PdfConversionMethod`  [INFERRED]
  docs/plans/2026-12-10-docling-and-markdown-review-rendering.md → extractor/models.py
- ``ProcessedText` delta` --references--> `ProcessedText`  [INFERRED]
  docs/superpowers/plans/2026-10-17-deid-pipeline-config.md → extractor/models.py

## Import Cycles
- None detected.

## Communities (738 total, 405 thin omitted)

### Community 1 - "extractor/tasks.py"
Cohesion: 0.04
Nodes (31): TaskRegistryCoverageTests, _redispatch_task_run(), task_run_can_resume(), Task 4: Point the dispatcher at the first chunk task, `extractor/tasks.py` (tracked on `BackgroundTask`, **not** `TaskRun` — separate UI), BackgroundTask, Meta, advance_extraction_job() (+23 more)

### Community 2 - "extractor/views.py"
Cohesion: 0.03
Nodes (87): 2.3 View changes (3 views, additive context only), File Map, Task 1: `extraction_fields_per_call` client configuration, File Structure, Task 2: Client configuration create/edit/detail/list UI, Task 6: Celery task, dispatch view, management command, Task 6: Dispatch wiring — task / command / views carry `pipeline_id`, Task 7: `ClientConfiguration` UI — `model_type` in, obsolete flags out (+79 more)

### Community 3 - ".build_extraction_model"
Cohesion: 0.04
Nodes (12): Execution Handoff, Global Constraints, Per-Table Question-Style Prompt Redesign Implementation Plan, Self-Review, Task 4: Per-chunk pydantic models (`build_chunk_response_model`), check(), build_node(), emit() (+4 more)

### Community 4 - "InstructorExtractionService"
Cohesion: 0.02
Nodes (117): Aa(), add(), addControllers(), addPlugins(), addScales(), Ai(), apply(), be() (+109 more)

### Community 5 - "patient_data.py"
Cohesion: 0.02
Nodes (71): Global Constraints, Task 2: Call planning (`plan_extraction_calls`), Task 8: End-to-end regression and docs, Command, DatabaseField, Meta, DatabaseTable, Meta (+63 more)

### Community 6 - "ProcessedText"
Cohesion: 0.05
Nodes (19): FileUpload, Meta, ProcessedText, Meta, build_row_markdown(), expand_csv_to_row_documents(), _find_column(), _match_patients() (+11 more)

### Community 7 - "RemoteDICOMNode"
Cohesion: 0.02
Nodes (56): RetrievalSkipDoneTests, AutoRetrievalStateAdmin, DICOMServerConfigurationAdmin, InboundDICOMInstanceAdmin, PatientIDAliasInline, RemoteDICOMNodeAdmin, RetrievalBatchAdmin, RetrievalBatchPatientAdmin (+48 more)

### Community 8 - "DICOM Archive — Docker deployment"
Cohesion: 0.29
Nodes (6): DICOM Archive — Docker deployment, Scenario 1 — another folder inside the app's media volume, Scenario 2 — NAS/LAN drive mounted on the Docker host, Scenario 3 — Windows host with an SMB share (Docker Desktop), Scenario 4 — Docker-managed share volume (no host-side mount), Verification

### Community 9 - ".stage_extract"
Cohesion: 0.07
Nodes (12): ResponseModelTableField, Meta, GapFillTests, InferenceContractTests, create(), create(), TableExtractParallelTests, create() (+4 more)

### Community 10 - "dicom_server/views.py"
Cohesion: 0.03
Nodes (54): RemoteDICOMNodeForm, Meta, RetrievalBatch, Meta, Status, RetrievalBatchPatient, Meta, QueryStatus (+46 more)

### Community 11 - "QRClientTests"
Cohesion: 0.05
Nodes (4): get_series(), move_study(), QRClientTests, _StubPACS

### Community 12 - "list_views.py"
Cohesion: 0.05
Nodes (27): BaseUpdateView, AdverseEffectsUpdateView, ComorbidityUpdateView, ConcomitantMedicationsUpdateView, CytogeneticsUpdateView, EpigeneticDataUpdateView, GeneExpressionDataUpdateView, GermlineGenomicAlterationsUpdateView (+19 more)

### Community 13 - "task_recover_stuck_batches"
Cohesion: 0.12
Nodes (16): _fail_stuck_batch(), _fire_query_finalizer(), _fire_retrieval_finalizer(), _schedule_for_batch(), task_recover_stuck_batches(), 5.2 `templates/client_app/taskrun_list.html`, 5.3 `templates/client_app/taskrun_detail.html`, 5.4 `templates/client_app/task_progress.html` (+8 more)

### Community 14 - "Patient"
Cohesion: 0.03
Nodes (57): Migration, BulkDICOMStudyMatch, MatchStatus, Meta, BulkDICOMUpload, Meta, BulkDICOMUploadSession, Meta (+49 more)

### Community 15 - "TaskRun"
Cohesion: 0.04
Nodes (71): TaskRun, Meta, Status, TaskType, cleanup_manifest(), _auto_continue_task(), _complete_task_run(), _create_task_run() (+63 more)

### Community 16 - "Clinical List Views"
Cohesion: 0.03
Nodes (25): BaseListView, AdverseEffectsListView, ComorbidityListView, ConcomitantMedicationsListView, CytogeneticsListView, GeneExpressionDataListView, GermlineGenomicAlterationsListView, ImmunohistochemistryListView (+17 more)

### Community 17 - "deid_approach_b.py"
Cohesion: 0.09
Nodes (25): File Structure, Task 2: Extract the ground-truth catalog into `scripts/deid_ground_truth.py`, load_catalog(), apipe_nimble_deid(), _build_context(), _is_date_surface(), judge_tag(), _minimal_filter() (+17 more)

### Community 18 - "form_views.py"
Cohesion: 0.04
Nodes (30): AdverseEffectsCreateView, BaseFormView, ComorbidityCreateView, ConcomitantMedicationsCreateView, CytogeneticsCreateView, DiagnosisCreateView, EpigeneticDataCreateView, GeneExpressionDataCreateView (+22 more)

### Community 19 - "data_import/models.py"
Cohesion: 0.09
Nodes (17): FileImportSessionStep, FileMappedField, Meta, FileMappedModel, Meta, CSVProcessorService, FieldIntrospectionService, BaseImportView (+9 more)

### Community 20 - "table_fixtures.py"
Cohesion: 0.12
Nodes (15): borderless(), cross_page(), _doc(), empty_irregular(), label_value(), _label_value_lines(), multiline_cells(), narrative_numeric() (+7 more)

### Community 23 - "django_db"
Cohesion: 0.01
Nodes (98): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+90 more)

### Community 24 - "Bulk Patient Study Query"
Cohesion: 0.08
Nodes (6): task_query_patient_studies(), _finish(), BulkViewTests, CandidateIDTests, QueryTaskTests, RetrieveTaskTests

### Community 27 - "extractor/admin.py"
Cohesion: 0.06
Nodes (29): ClientConfigurationAdmin, DatabaseFieldAdmin, DatabaseFieldInline, DatabaseTableAdmin, EmbeddingConfigurationAdmin, ExtractionJobAdmin, ExtractionResultAdmin, ExtractionResultInline (+21 more)

### Community 28 - "Django Admin Registrations"
Cohesion: 0.10
Nodes (37): AdverseEffectsAdmin, BulkDICOMUploadAdmin, ComorbidityAdmin, ConcomitantMedicationsAdmin, CytogeneticsAdmin, DICOMStudyProjectAdmin, EpigeneticDataAdmin, GeneExpressionDataAdmin (+29 more)

### Community 30 - "django_db_models_deletion"
Cohesion: 0.02
Nodes (101): Aa(), add(), addControllers(), addElements(), addPlugins(), addScales(), Ai(), apply() (+93 more)

### Community 31 - "Admin Export Resources & Settings"
Cohesion: 0.05
Nodes (30): AdverseEffectsExportResource, Meta, CytogeneticsInline, DiagnosisExportResource, Meta, DICOMStudyProjectInline, EpigeneticDataInline, GeneExpressionDataInline (+22 more)

### Community 32 - "0035_recover_archived_studies.py"
Cohesion: 0.06
Nodes (24): _check_patient_ids(), _delete_study_rows(), _dicom_date(), _expected_folder_path(), Migration, _parse_dt(), _parse_manifest(), recover_archived_studies() (+16 more)

### Community 33 - "LLM Extraction UI Pages"
Cohesion: 0.09
Nodes (42): Extraction Wizard Flow, LLM-Powered Data Extraction, Base (page), Form Template (page), Homepage (page), Model List (page), Client Configuration Create (page), Client Configuration Detail (page) (+34 more)

### Community 34 - "._converted"
Cohesion: 0.11
Nodes (7): build_suite(), _engine_available(), _label_value_pairing_violations(), _Method, ScenarioRegressionTests, _skip_heavy(), _variant_region()

### Community 35 - "ae"
Cohesion: 0.08
Nodes (10): ae, at(), dt(), e, Fa, lt(), nt(), rt() (+2 more)

### Community 36 - "make_test_dataset"
Cohesion: 0.09
Nodes (11): ingest_dataset(), reject(), IngestResult, sanitize(), _selection_reject_reason(), _StubRemotePACS, IngestDatasetTests, make_test_dataset() (+3 more)

### Community 37 - "EmbeddingConfiguration"
Cohesion: 0.10
Nodes (6): ExtractorConfig, Command, Command, EmbeddingConfiguration, Meta, finalize_lookup_index()

### Community 38 - "RoleGroupTests"
Cohesion: 0.08
Nodes (4): NavbarVisibilityTests, PatientSummaryPermissionTests, PermissionGatingTests, RoleGroupTests

### Community 39 - "django_core_validators"
Cohesion: 0.03
Nodes (74): Ae(), backspace(), beforeinput(), compositionend(), compositionstart(), compositionupdate(), copy(), cut() (+66 more)

### Community 40 - "Os"
Cohesion: 0.06
Nodes (12): _calculateBarValuePixels(), ks(), Ms(), Os, Ps(), _s(), Ss(), updateElements() (+4 more)

### Community 41 - "BulkScheduleForm"
Cohesion: 0.03
Nodes (71): Ae(), backspace(), beforeinput(), compositionend(), compositionstart(), compositionupdate(), copy(), cut() (+63 more)

### Community 42 - "DICOM Instance Selection"
Cohesion: 0.10
Nodes (10): instance_ancestors(), normalize_selection(), SelectionError, _series_by_uid(), _sop_index(), sop_series_uid(), InstanceAncestorsTests, NormalizeSelectionTests (+2 more)

### Community 43 - "Qu"
Cohesion: 0.20
Nodes (19): co(), ds(), fs(), io(), ku(), _l(), le(), lo() (+11 more)

### Community 44 - "Patient"
Cohesion: 0.03
Nodes (107): A(), Ae(), Sr(), xr(), ar(), at(), Bn(), Br() (+99 more)

### Community 45 - "review.py"
Cohesion: 0.07
Nodes (55): DataAccuracyChoices, RecordOperationChoices, ResultSourceChoices, ReviewChangeChoices, ReviewStatusChoices, _format_existing_cell(), _apply_snapshot(), approve_review() (+47 more)

### Community 46 - "find_studies_with_series"
Cohesion: 0.07
Nodes (27): _backfill_study_fields(), _collect_subop_stats(), _connect(), echo(), find_series(), _find_series_on_assoc(), find_studies(), find_studies_for_patient() (+19 more)

### Community 47 - "lookup/views.py"
Cohesion: 0.07
Nodes (58): LookupRTLocationSerializer, Meta, LookupAJCCMStageDescriptorListView, LookupAJCCNStageDescriptorListView, LookupAJCCStagePrefixListView, LookupAJCCStageSuffixListView, LookupAJCCTStageDescriptorListView, LookupClinicalSignificanceListView (+50 more)

### Community 48 - "url_policy.py"
Cohesion: 0.03
Nodes (88): ai(), Ao(), ar(), bn(), bo(), br(), Bt(), Ce() (+80 more)

### Community 49 - "ArchivedStudy"
Cohesion: 0.02
Nodes (79): ArchiveConfigurationAdmin, ArchivedStudyAdmin, ArchiveLocationAdmin, ArchiveConfiguration, Meta, ArchivedStudy, Meta, Reason (+71 more)

### Community 50 - "LookupLaterality"
Cohesion: 0.15
Nodes (9): Usage in CSV Import, LookupLaterality, LookupPathology, LookupLateralitySerializer, Meta, LookupPathologySerializer, Meta, LookupLateralityViewSet (+1 more)

### Community 51 - "jedison.js"
Cohesion: 0.03
Nodes (76): a(), adaptForHorizontalArrayControl(), adaptForHorizontalCheckboxesControl(), adaptForHorizontalInputControl(), adaptForHorizontalMultipleControl(), adaptForHorizontalObjectControl(), adaptForHorizontalRadiosControl(), adaptForHorizontalSelectControl() (+68 more)

### Community 52 - "Li"
Cohesion: 0.08
Nodes (6): keypress(), left(), Li, right(), Si, yi

### Community 53 - "Allauth Auth UI"
Cohesion: 0.08
Nodes (26): Allauth Auth UI, Alert (page), Badge (page), Button (page), Button Group (page), Details (page), Field (page), Fields (page) (+18 more)

### Community 54 - "lookup/serializers.py"
Cohesion: 0.05
Nodes (28): LookupAJCCStageSuffix, LookupCTCAEGrade, LookupLabResultsUnits, LookupMarginStatus, LookupOutcome, LookupProtein, LookupTreatmentEffect, LookupAJCCStageSuffixSerializer (+20 more)

### Community 55 - "ArchiveLocationForm"
Cohesion: 0.06
Nodes (78): #A(), #Ae(), ajax(), #at(), #b(), #Be(), #C(), #ce() (+70 more)

### Community 56 - "RetrievalBatchPatient"
Cohesion: 0.05
Nodes (4): kn, perform(), tab(), "Tab+Shift"()

### Community 57 - "tests_task_resume.py"
Cohesion: 0.09
Nodes (7): ArchiveIdempotencyTests, _encrypt_value(), _ensure_site(), LegacyImportServiceTests, _make_legacy_db(), StuckBatchRecoveryTests, TaskProgressResumeBarTests

### Community 58 - "EmbeddingIndexTests"
Cohesion: 0.08
Nodes (97): n(), A(), ae(), an(), at(), B(), bn(), bt() (+89 more)

### Community 59 - "MigrationBase"
Cohesion: 0.16
Nodes (4): ArchiveRecoveryTests, make_dcm(), MigrationBase, VerifyLocalStudiesTests

### Community 60 - "LlmNerClient"
Cohesion: 0.06
Nodes (3): kn, perform(), "Tab+Shift"()

### Community 62 - "je"
Cohesion: 0.03
Nodes (12): as, bt(), gs, je, ls, ms, ns, os (+4 more)

### Community 63 - "lt"
Cohesion: 0.14
Nodes (5): e(), getDescription(), getInfo(), lt(), ps

### Community 64 - "deid_span_ab_test.py"
Cohesion: 0.09
Nodes (15): Command, llm_chat(), _nearest_occurrence(), _norm_span(), parse_tagged(), run_match(), run_tag(), score_entities_pairs() (+7 more)

### Community 65 - "ls"
Cohesion: 0.10
Nodes (33): au(), bs(), cs(), cu(), du(), ec(), es(), gn() (+25 more)

### Community 66 - "Data Import Wizard"
Cohesion: 0.17
Nodes (17): Step 10 Missing FK Relationships, CSV Data Import Workflow, Data Import Wizard, Base Import (page), Session List (page), Step10 Missing Relations (page), Step11 Review (page), Step12 Complete (page) (+9 more)

### Community 70 - "$n"
Cohesion: 0.05
Nodes (20): afterInit(), An(), Ci(), Di(), Fn(), generateLabels(), He(), I() (+12 more)

### Community 71 - "Os"
Cohesion: 0.06
Nodes (12): _calculateBarValuePixels(), ks(), Ms(), Os, Ps(), _s(), Ss(), updateElements() (+4 more)

### Community 72 - "nu"
Cohesion: 0.14
Nodes (18): ao(), Bo(), ea(), Eo(), eu(), Go(), Ho(), ie() (+10 more)

### Community 73 - "TemplateView"
Cohesion: 0.07
Nodes (60): LookupAJCCMStageDescriptorAdmin, LookupAJCCNStageDescriptorAdmin, LookupAJCCStagePrefixAdmin, LookupAJCCStageSuffixAdmin, LookupAJCCTStageDescriptorAdmin, LookupClinicalSignificanceAdmin, LookupComorbidityAdmin, LookupCTCAEGradeAdmin (+52 more)

### Community 74 - "pa"
Cohesion: 0.08
Nodes (15): ca(), _calculateBarIndexPixels(), da(), getMaxOverflow(), _getRuler(), _getStackCount(), _getStackIndex(), _getStacks() (+7 more)

### Community 76 - "StagedPipelineTests"
Cohesion: 0.07
Nodes (10): buildTicks(), d(), Es(), ia(), Is(), L(), Rs(), Si() (+2 more)

### Community 77 - "$e"
Cohesion: 0.05
Nodes (6): $e, ge, ke, Ne, Ye, ze

### Community 78 - "xs"
Cohesion: 0.08
Nodes (4): bs, es, fe, xs

### Community 79 - "ExtractionJob"
Cohesion: 0.03
Nodes (20): Task 3: Per-call prompt builder (`build_chunk_prompt`), Command, ExtractionJob, Meta, active_extractable_fields(), walk(), FieldSnippetEntry, InstructorExtractionService (+12 more)

### Community 80 - "ArchivePermissionRequiredMixin"
Cohesion: 0.03
Nodes (35): ArchiveConfigurationForm, Meta, ArchiveLocationForm, Meta, TestArchiveConfigurationForm, TestArchiveLocationForm, TestComponentExtraClassIsolation, TestLocationCrud (+27 more)

### Community 81 - "find_patient"
Cohesion: 0.06
Nodes (10): buildTicks(), d(), Es(), He(), ia(), Is(), L(), Rs() (+2 more)

### Community 82 - "oe"
Cohesion: 0.07
Nodes (5): he, o(), oe, r(), V()

### Community 83 - "DICOM Server"
Cohesion: 0.12
Nodes (16): DICOM Server, Batch Detail (page), Batch List (page), Batch Select (page), Config Form (page), Dashboard (page), Job Detail (page), Job List (page) (+8 more)

### Community 84 - "0029_rbac_roles.py"
Cohesion: 0.16
Nodes (5): Migration, add_archive_perms_to_dicom_admin(), _archive_perm_codenames(), Migration, remove_archive_perms_from_dicom_admin()

### Community 85 - "pdf_converters.py"
Cohesion: 0.11
Nodes (12): 8. Implementation log (2026-12-10), ConversionOutput, convert_pdf(), convert_pdf_with_report(), convert_with_docling(), convert_with_markitdown(), convert_with_mineru(), convert_with_pymupdf() (+4 more)

### Community 86 - "Vs"
Cohesion: 0.39
Nodes (3): stop(), _update(), Vs

### Community 87 - "Select2WidgetMixin"
Cohesion: 0.10
Nodes (26): AdverseEffectsForm, Meta, ConcomitantMedicationsForm, Meta, CrispyFormMixin, DiagnosisForm, Meta, ImmunohistochemistryForm (+18 more)

### Community 88 - "os"
Cohesion: 0.04
Nodes (10): _add_hostname(), _remove_legacy_import_inputs(), Command, _default_mineru_tiers(), ensure_models_ready(), _seed_easyocr(), basename(), get_item() (+2 more)

### Community 89 - "i"
Cohesion: 0.07
Nodes (7): Ce(), ea(), i, k(), ra(), ta(), W()

### Community 90 - "pipeline_test.py"
Cohesion: 0.12
Nodes (22): score(), load_notes(), main(), match_ratio(), run(), score_note(), apply_precision(), judge() (+14 more)

### Community 91 - "logging"
Cohesion: 0.03
Nodes (82): DICOMInstance, Meta, DICOMSeries, Meta, DeidentificationJobAdmin, DeidInstanceAdmin, DeidPatientAdmin, DeidSeriesAdmin (+74 more)

### Community 92 - "c"
Cohesion: 0.11
Nodes (44): at(), b(), c(), ct(), d(), dt(), et(), f() (+36 more)

### Community 93 - "main.js"
Cohesion: 0.06
Nodes (39): _a(), Aa(), ar(), at(), n(), Ba(), Br(), Bu() (+31 more)

### Community 94 - "clinical_data_deidentification.py"
Cohesion: 0.21
Nodes (10): deidentify_clinical_data(), find_date_fields(), find_patient_id_keys(), find_study_uid_keys(), get_nested_value(), is_date_format(), set_nested_value(), shift_date() (+2 more)

### Community 95 - "DICOM Archive"
Cohesion: 0.18
Nodes (11): Archive Operator Role, Archive Viewer Role, DICOM Administrator Role, DICOM Archive Permissions, DICOM Archive, Archived List (page), Browse (page), Config Edit (page) (+3 more)

### Community 96 - "EnsureModelsReadyTests"
Cohesion: 0.07
Nodes (9): _ensure_shared_model_store(), _run_cli(), CeleryWorkerReadyGuardTests, EnsureModelsReadyTests, fake_seed(), waiter(), ModelStoreSettingsTests, _patch_everything() (+1 more)

### Community 97 - "LlmNerClient"
Cohesion: 0.18
Nodes (6): Execution Status (2026-10-15), Part 4 — End-to-end LLM deid test + rollout, Task 8: End-to-end LLM deidentification (text + CSV, mocked LLM), Task 9: Real-environment evaluation checklist (manual, no code), LlmNerClient, LlmNerClientTests

### Community 98 - "TextDeidentificationService"
Cohesion: 0.03
Nodes (23): build_indian_id_recognizers(), Task 5: Build the analyzer + run deid from a pipeline, Command, build_patient_recognizers(), build_text_recognizers(), _load_gazetteer(), _resolve_device(), _dateparser_languages() (+15 more)

### Community 99 - "i"
Cohesion: 0.07
Nodes (6): Ce(), ea(), i, k(), ra(), ta()

### Community 100 - "build_table_question_prompt"
Cohesion: 0.10
Nodes (19): File Map, Task 1: `table_docstring()` + `build_table_question_prompt`, Task 2: Gap-fill re-ask helper, Task 3: One call per table + 3-attempt loop; delete chunking machinery, Task 4: Live validation run, Execution Handoff, Known Limitations (accepted, documented on the job page only via logs), Post-run revisions (2026-10-12, after live runs on jobs 4–5) (+11 more)

### Community 101 - "K"
Cohesion: 0.08
Nodes (29): jo(), Po(), ae(), entries(), every(), filter(), find(), findIndex() (+21 more)

### Community 102 - "text_deidentification.py"
Cohesion: 0.09
Nodes (65): a(), at(), b(), C(), ct(), d(), dt(), e() (+57 more)

### Community 103 - "BulkDICOMMatchingView"
Cohesion: 0.09
Nodes (65): a(), at(), b(), C(), ct(), d(), dt(), e() (+57 more)

### Community 104 - "re"
Cohesion: 0.32
Nodes (13): c(), ee(), F(), I(), ne(), o(), Q(), re() (+5 more)

### Community 105 - "make_field"
Cohesion: 0.13
Nodes (7): Global Constraints, ExtractionModelTests, ExtractionPlanTests, make_field(), make_response_model(), make_table(), ReviewDropdownTests

### Community 106 - "re"
Cohesion: 0.07
Nodes (17): backfill(), Migration, _expected_folder_path(), fix_dicomstudy_folder_paths(), Migration, _sanitize(), apply_transforms(), TransformTests (+9 more)

### Community 107 - "Li"
Cohesion: 0.10
Nodes (4): keypress(), Li, Si, yi

### Community 108 - "LlmDeidEndToEndTests"
Cohesion: 0.07
Nodes (52): a(), b(), c(), h(), v(), A(), b(), Be() (+44 more)

### Community 109 - "resolve_spans"
Cohesion: 0.18
Nodes (3): resolve_spans(), _SourceIndex, ResolveSpansTests

### Community 110 - "DiagnosisImportSerializer"
Cohesion: 0.17
Nodes (6): DiagnosisImportSerializer, Meta, LesionImportSerializer, Meta, PathologyImportSerializer, Meta

### Community 111 - "chunk_text"
Cohesion: 0.19
Nodes (6): Part 2 — LLM NER service (`extractor/services/llm_ner.py`), Task 3: Chunking + verbatim span resolution (pure, testable), Task 4: LlmNerClient + LlmNerRecognizer (LLM call + Presidio adapter), chunk_text(), LlmNerError, ChunkTextTests

### Community 112 - "en"
Cohesion: 0.05
Nodes (21): configure(), determineDataLimits(), en, g(), _generate(), getPixelForTick(), getPixelForValue(), _getTimestampsForTable() (+13 more)

### Community 113 - "Iu"
Cohesion: 0.23
Nodes (13): ca(), da(), fa(), fu(), ia(), Iu(), ju(), oa() (+5 more)

### Community 114 - "TestLocationCrud"
Cohesion: 0.13
Nodes (48): A(), At(), b(), Bt(), C(), ct(), Dt(), E() (+40 more)

### Community 118 - "ModelPermissionMixin"
Cohesion: 0.11
Nodes (3): DiagnosisUpdateView, ModelPermissionMixin, PatientUpdateView

### Community 119 - "chunk_text"
Cohesion: 0.05
Nodes (19): determineDataLimits(), en, r(), g(), _generate(), getPixelForTick(), getPixelForValue(), _getTimestampsForTable() (+11 more)

### Community 120 - "system1_judge.py"
Cohesion: 0.08
Nodes (41): an(), o(), b(), ce(), cn(), ct(), De(), dt() (+33 more)

### Community 121 - "components"
Cohesion: 0.25
Nodes (7): components, button, card, custom_form, legacy_card, pagination, table

### Community 122 - "0034_fix_dicomstudy_folder_paths.py"
Cohesion: 0.14
Nodes (47): A(), At(), b(), Bt(), C(), ct(), Dt(), E() (+39 more)

### Community 126 - "DurationFilterTests"
Cohesion: 0.04
Nodes (26): De-Identification Pipeline Configuration Implementation Plan, File Structure, Global Constraints, Locked Design (the contract), Open items / assumptions, `ProcessedText` delta, Status: COMPLETE (2026-10-17), Task 1: `ClientConfiguration` — add `model_type`, drop obsolete flags, rework `clean()` (+18 more)

### Community 127 - "ee"
Cohesion: 0.07
Nodes (5): ce, de, ee, ie, le

### Community 128 - "test_bulk_schedule.py"
Cohesion: 0.04
Nodes (30): BulkRetrievalSchedule, Meta, Mode, build_selections_for_patient(), select_study(), SelectionCriteria, AggregateTests, BulkRetrievalScheduleModelTests (+22 more)

### Community 129 - "ExtractionPlanTests"
Cohesion: 0.06
Nodes (6): ce, de, ee, ie, le, Xt

### Community 132 - "Django Admin UI"
Cohesion: 0.33
Nodes (5): Django Admin UI, Card (page), Change Form (page), Change List (page), Index (page)

### Community 133 - "AccountAdapter"
Cohesion: 0.11
Nodes (12): AccountAdapter, Boundaries, Components (`{% component %}`), `data-*` attributes, Layout scheme (Cool Canvas + V6), Lint, Modal JS contract, Palette (+4 more)

### Community 135 - "PatientDataExportView"
Cohesion: 0.05
Nodes (13): BurnedInAnnotationGateTests, DatetimeBoundParsingTests, DeidQueueRoutingTests, IndianIdRecognizerTests, OcrWholeTextScrubTests, _burnt_in_annotation_is_no(), _get_engine(), _get_ocr() (+5 more)

### Community 137 - "README.md"
Cohesion: 0.04
Nodes (44): Accessing the Application, Administrative Features, Adverse Effects, Assign Roles, Background workers, Best Practices, Clinical Data Management, Clinical Monitoring (+36 more)

### Community 139 - "DICOM Data Export"
Cohesion: 0.33
Nodes (5): Associate DICOM to Project (admin action), DICOM Data Export, Dicom Data Export (page), Dicom Export Progress (page), Dicomstudy List (page)

### Community 140 - "EpigeneticData"
Cohesion: 0.05
Nodes (18): AttachContainer(), callDep(), ContainerCSS(), countResults(), DropdownCSS(), handler(), hasProp(), InitSelection() (+10 more)

### Community 142 - "extractor_filters.py"
Cohesion: 0.05
Nodes (43): condition, container_name, env_file, healthcheck, image, ports, restart, volumes (+35 more)

### Community 143 - "a"
Cohesion: 0.12
Nodes (31): C(), Ce(), ee(), G(), Hr(), Ht(), hu(), i() (+23 more)

### Community 144 - "Bulk DICOM Import"
Cohesion: 0.33
Nodes (6): Bulk DICOM Import, Bulk Dicom Complete (page), Bulk Dicom Confirmation (page), Bulk Dicom Matching (page), Bulk Dicom Session List (page), Bulk Dicom Upload (page)

### Community 146 - "postprocess_markdown"
Cohesion: 0.18
Nodes (3): _pipe_table_report(), postprocess_markdown(), TableNormalizerTests

### Community 147 - "Xe"
Cohesion: 0.14
Nodes (5): be(), n(), r(), formatter(), Xe

### Community 148 - "register"
Cohesion: 0.11
Nodes (8): ActionTile, BackLink, Dropzone, FileTypeBadge, IconButton, Modal, Table, Tabs

### Community 149 - "TestTaskStatusView"
Cohesion: 0.08
Nodes (3): ge, Ni, Qt

### Community 150 - "ue"
Cohesion: 0.15
Nodes (4): getObjectControl(), i(), n(), ue

### Community 151 - "$n"
Cohesion: 0.13
Nodes (10): afterInit(), Fn(), hn(), initialize(), jn(), ln(), $n, rn() (+2 more)

### Community 152 - "De-identification"
Cohesion: 0.40
Nodes (5): De-identification, Legacy Import (page), Legacy Import Results (page), Patient Detail (page), Patient List (page)

### Community 157 - "EmbeddingIndexTests"
Cohesion: 0.10
Nodes (6): Chunked Lookup Embeddings Implementation Plan, Global Constraints, Task 5: Full-suite regression gate + docs, compute_lookup_embeddings(), EmbeddingIndexTests, _inflight_embedding_tasks_alive()

### Community 161 - "embeddings.py"
Cohesion: 0.09
Nodes (10): Task 3: Add the self-perpetuating chunk task + table-advance helper, _warm_embedding_provider(), Command, BaseEmbeddingProvider, build_provider(), _CudaSmokeTestFailed, EmbeddingUnavailableError, get_provider() (+2 more)

### Community 163 - "LookupEmbedding"
Cohesion: 0.14
Nodes (14): Task 1: Add chunk primitives to the embedding service, Task 2: Refactor `compute_lookup_table_embeddings` onto the chunk primitives, LookupEmbedding, Meta, collect_pending_rows(), compute_lookup_table_embeddings(), embed_one_chunk(), _lookup_model() (+6 more)

### Community 164 - "BulkScheduleForm"
Cohesion: 0.13
Nodes (7): BulkScheduleForm, Meta, parse_transform_lines(), transforms_to_lines(), validate_transforms(), BulkScheduleFormTests, Task 6: `BulkScheduleForm`

### Community 165 - "deidentify_dicom_study_task"
Cohesion: 0.06
Nodes (24): write_manifest_entry(), _deid_dispatch_next(), _deid_record_result(), _deid_run_study_ids(), deidentify_dicom_studies_bulk_task(), deidentify_dicom_study_task(), manifest_write_callback(), parent_progress() (+16 more)

### Community 174 - "fn"
Cohesion: 0.12
Nodes (24): A(), an(), Be(), cn(), dn(), ee(), fn(), j() (+16 more)

### Community 178 - "vi"
Cohesion: 0.13
Nodes (19): ae(), ai(), be(), de(), ei(), gi(), he(), ii() (+11 more)

### Community 182 - "render_markdown_for_review"
Cohesion: 0.13
Nodes (4): _protect_deid_tags(), _render_html(), render_markdown_for_review(), RenderMarkdownForReviewTests

### Community 183 - "._execute_table_call"
Cohesion: 0.06
Nodes (12): ajaxConvert(), ajaxHandleResponses(), computeStyleTests(), dataAttr(), done(), finalPropName(), getData(), leverageNative() (+4 more)

### Community 184 - "Cytogenetics"
Cohesion: 0.07
Nodes (4): ge, Ni, Qt, Xt

### Community 185 - "qa"
Cohesion: 0.11
Nodes (9): _calculateBarIndexPixels(), _getRuler(), _getStackCount(), _getStackIndex(), _getStacks(), label(), P(), qa (+1 more)

### Community 187 - "GermlineGenomicAlterations"
Cohesion: 0.05
Nodes (24): ae, at(), de(), dt(), e, ee(), Et(), Fa (+16 more)

### Community 190 - "a"
Cohesion: 0.17
Nodes (21): a(), as(), di(), dn(), Fl(), gu(), hi(), hn() (+13 more)

### Community 191 - "ye"
Cohesion: 0.06
Nodes (6): be(), n(), r(), formatter(), nt, ye

### Community 192 - "._selected"
Cohesion: 0.16
Nodes (18): b(), c(), n(), r(), t(), d(), f(), g() (+10 more)

### Community 193 - "Ve"
Cohesion: 0.09
Nodes (3): be, us, Ve

### Community 194 - "0034_seed_default_pipeline.py"
Cohesion: 0.08
Nodes (20): addInlineTemplateHandler(), applyLastClass(), checkFormsetEmpty(), crispyFormset(), crispyFormsetAdd(), crispyFormsetDelete(), crispyFormsetReindex(), crispyFormsetToggleAdd() (+12 more)

### Community 195 - "z"
Cohesion: 0.06
Nodes (31): An(), beforeDatasetDraw(), beforeDatasetsDraw(), beforeDraw(), Ci(), configure(), Di(), draw() (+23 more)

### Community 197 - "H"
Cohesion: 0.06
Nodes (6): Ft, H, Oi, ui, X, Yt

### Community 198 - "LiveDicomServerTest"
Cohesion: 0.12
Nodes (3): get_study(), LiveDicomServerTest, push_dataset()

### Community 201 - "OpenMedNerRecognizer"
Cohesion: 0.09
Nodes (13): Apples-to-apples principle, Axes, Stages (sequential; each varies one axis, holds the rest constant), Task 3: Build the staged harness `scripts/pipeline_test.py`, Task 4: Stage 1 — traditional NER (`R1` vs `R2` vs `R3`, held `P1 + T0`), Task 5: Stage 2 — add LLM to W (`W`, `W+gemma`, `W+OpenMed`, held `P1 + T0`), Task 6: Stage 3 — precision (`P1` vs `P2`) on R\*, held `T0`, Task 7: Stage 5 — assemble and document the final recommendation (+5 more)

### Community 202 - "A"
Cohesion: 0.07
Nodes (25): A(), addElements(), afterDatasetsUpdate(), bs, _e(), ei(), Fs, Gs() (+17 more)

### Community 203 - "pa"
Cohesion: 0.11
Nodes (8): ca(), da(), ma, pa, parseArrayData(), parseObjectData(), parsePrimitiveData(), resolveDataElementOptions()

### Community 204 - "Base Layout & Auth"
Cohesion: 0.50
Nodes (3): Base Layout & Auth, 403 (page), Login (page)

### Community 205 - "Patient Management"
Cohesion: 0.50
Nodes (4): Patient Management, Patient Data Export (page), Patient Search (page), Patient Summary New (page)

### Community 206 - "Task Management"
Cohesion: 0.50
Nodes (4): Task Management, Task Progress (page), Taskrun Detail (page), Taskrun List (page)

### Community 207 - "AdverseEffectImportSerializer"
Cohesion: 0.09
Nodes (25): Ae(), B(), Be(), ee(), F(), fe(), Ge(), ht() (+17 more)

### Community 212 - "data_import/forms.py"
Cohesion: 0.07
Nodes (16): Step1UploadCSVForm, Meta, Step2PatientIDMappingForm, Step3ModelSelectionForm, Step4FieldMappingForm, Step5ColumnValueMappingForm, Step6DateFormatForm, Step7DurationDateForm (+8 more)

### Community 214 - "LaboratoryResultsImportSerializer"
Cohesion: 0.07
Nodes (29): 400 Bad Request, 404 Not Found, Authentication, Available Endpoints, Base URL, Clinical Assessment, Core Lookup Tables, Error Responses (+21 more)

### Community 215 - "LesionResponseImportSerializer"
Cohesion: 0.07
Nodes (3): getCookie(), SessionAuthentication(), trim()

### Community 216 - "D"
Cohesion: 0.20
Nodes (8): calendarMonth(), onClick(), kt(), m(), Tt(), Ut(), b(), D()

### Community 217 - "PatientAssessmentImportSerializer"
Cohesion: 0.08
Nodes (35): Ae(), $e(), Ee(), ge(), f(), r(), H(), h() (+27 more)

### Community 218 - "H"
Cohesion: 0.08
Nodes (6): Ft, H, Ii, Je, Oi, Yt

### Community 219 - "PatientReportedOutcomeImportSerializer"
Cohesion: 0.06
Nodes (30): Gender, 1. `test_import_basic.csv` - Basic Import with Missing Relationships, 2. `test_import_duration.csv` - Duration Field Testing, 3. `test_import_wide_format.csv` - Column-Value Mapping (Wide Format), 4. `test_import_long_format.csv` - Repeating Rows (Long Format), 5. `test_import_hierarchy.csv` - Deep Hierarchy Testing, 6. `test_import_missing_values.csv` - Missing Values & Default Values, Expected Results (+22 more)

### Community 220 - "DoclingSeedMigrationTests"
Cohesion: 0.08
Nodes (4): ConverterRegistryTests, DoclingSeedMigrationTests, DoclingV2SeedMigrationTests, MinerUStandardSeedMigrationTests

### Community 221 - "SurgeryImportSerializer"
Cohesion: 0.10
Nodes (13): G(), _arrayLikeToArray(), augment(), cacheInvertedBmp(), charCode(), clipDuplicates(), copyRegex(), _createForOfIteratorHelper() (+5 more)

### Community 222 - "SystemicTherapyImportSerializer"
Cohesion: 0.12
Nodes (5): CloseOnSelect(), Defaults(), Dropdown(), EventRelay(), Translation()

### Community 224 - "views_lookup_embeddings.py"
Cohesion: 0.18
Nodes (7): compute_embeddings(), embedding_config_activate(), embedding_config_create(), embedding_config_delete(), embedding_config_edit(), get_embedding_progress(), lookup_embeddings()

### Community 225 - "Independent Validation — MedDeID English Synthetic Benchmark"
Cohesion: 0.14
Nodes (13): De-Identification Pipeline Test Implementation Plan, Effect on the recommendation, Findings, Global Constraints, Independent Validation — MedDeID English Synthetic Benchmark, Per-category recall (R2+gemma, P1), Recommendation, Results (+5 more)

### Community 226 - "BaseCommand"
Cohesion: 0.07
Nodes (26): runs-on, steps, env, IMAGE_NAME, jobs, docker-build, name, on (+18 more)

### Community 227 - "jquery.min.js"
Cohesion: 0.11
Nodes (16): Ae(), B(), Be(), $e(), fe(), Ge(), Ie(), it() (+8 more)

### Community 228 - "0002_comorbidity_comorbidity_resolved_and_more.py"
Cohesion: 0.17
Nodes (3): HidePlaceholder(), MultipleSelection(), Placeholder()

### Community 229 - "0006_alter_symptom_duration_of_symptom.py"
Cohesion: 0.15
Nodes (3): AllowClear(), MaximumInputLength(), MinimumInputLength()

### Community 230 - "0009_patientdicomfile_processed_and_more.py"
Cohesion: 0.21
Nodes (14): J(), B(), C(), E(), L(), e(), h(), m() (+6 more)

### Community 232 - "matcherFromTokens"
Cohesion: 0.18
Nodes (17): addCombinator(), assert(), compile(), condense(), createPositionalPseudo(), elementMatcher(), find(), markFunction() (+9 more)

### Community 233 - "LookupAJCCTStageDescriptor"
Cohesion: 0.33
Nodes (4): LookupAJCCTStageDescriptor, LookupAJCCTStageDescriptorSerializer, Meta, LookupAJCCTStageDescriptorViewSet

### Community 234 - "LookupAbstract"
Cohesion: 0.08
Nodes (16): BulkRetrieveView, LookupAbstract, Meta, LookupDiagnosticModality, LookupMajorCancerCategory, LookupPresentation, LookupRTLocation, LookupDiagnosticModalitySerializer (+8 more)

### Community 235 - ".get_export_resource_class"
Cohesion: 0.09
Nodes (22): 1. `test_single_row_per_patient.csv`, 2. `test_multiple_rows_per_patient.csv`, 3. `test_missing_data_inconsistencies.csv`, 4. `test_deep_nested_relationships.csv`, 5. `test_validation_errors.csv`, 6. `test_complex_hierarchical.csv`, CHAVI Data Import Test Files, Expected Results by File (+14 more)

### Community 237 - "KwargComponent"
Cohesion: 0.12
Nodes (8): Alert, CodeBlock, DataList, EmptyState, KwargComponent, LoadingOverlay, NavDropdownItem, NotificationDropdown

### Community 239 - ".get_export_resource_class"
Cohesion: 0.06
Nodes (23): A(), afterDatasetsUpdate(), bs, _e(), ei(), Fs, Gs(), H() (+15 more)

### Community 240 - "_auto_retrieve_patient_node"
Cohesion: 0.13
Nodes (7): AutoRetrievalState, Meta, _auto_retrieve_patient_node(), task_auto_retrieve_patient(), task_auto_retrieve_patient_batch(), AutoRetrievalTaskTests, _fake_async_result()

### Community 242 - "Te"
Cohesion: 0.13
Nodes (3): j(), Te, Xe

### Community 243 - "LookupIHCAntibody"
Cohesion: 0.33
Nodes (4): LookupIHCAntibody, LookupIHCAntibodySerializer, Meta, LookupIHCAntibodyViewSet

### Community 245 - "TaskRunResumeRetryViewTests"
Cohesion: 0.14
Nodes (3): FlashMessageRenderingTests, ModelDocstringTests, TaskRunResumeRetryViewTests

### Community 246 - "classifier.py"
Cohesion: 0.09
Nodes (17): Radiotherapy, Meta, StudyTypeChoices, StudyTypeRule, Meta, Operator, ReferenceEvent, SystemicTherapy (+9 more)

### Community 247 - "0007_databasetable_date_validation_pairs.py"
Cohesion: 0.07
Nodes (14): Ae(), as(), cs(), de(), ds(), gs, hs(), Ji (+6 more)

### Community 248 - "OtherTreatment"
Cohesion: 0.11
Nodes (13): CytogeneticsForm, Meta, OtherTreatmentForm, Meta, SurgeryForm, Meta, Cytogenetics, Meta (+5 more)

### Community 249 - "Plan: Docling PDF converter + rendered Markdown review views"
Cohesion: 0.11
Nodes (17): 2.1 Why server-side (vs client-side marked.js), 2.2 New module: `extractor/services/markdown_render.py`, 2.4 Template changes, 2.5 JavaScript changes — surgical, behavior-preserving, 2. Part A — server-side Markdown rendering for human review, 3.1 Registry function (`extractor/services/pdf_converters.py`), 3.2 Seed migration `extractor/migrations/0042_seed_docling_conversion_method.py`, 3.3 Docker (decided: pre-cache the models in the image) (+9 more)

### Community 250 - ".refreshDisabledState"
Cohesion: 0.04
Nodes (7): ae, ce, cs, Ie, Se, ts, we

### Community 251 - "0025_alter_clientconfiguration_context_size_and_more.py"
Cohesion: 0.20
Nodes (12): A(), b(), f(), g(), p(), v(), x(), d() (+4 more)

### Community 252 - "0027_model_max_tokens_nullable.py"
Cohesion: 0.20
Nodes (12): A(), b(), f(), g(), p(), v(), x(), d() (+4 more)

### Community 253 - "Migration Diagnostic and Repair Scripts"
Cohesion: 0.11
Nodes (17): 1. `diagnose-migrations.sh`, 2. `repair-migrations.sh`, Apply migrations normally, Best Practices, Check database tables, Check migration status, Common Issues and Solutions, Fake-apply a migration (tables already exist) (+9 more)

### Community 254 - "select2.full.min.js"
Cohesion: 0.16
Nodes (17): L(), N(), T(), A(), c(), e(), i(), l() (+9 more)

### Community 255 - "PatientListFilterTests"
Cohesion: 0.12
Nodes (3): DeidentificationChainTests, PatientListFilterTests, Task 4: Verification — run the existing deidentification suite (no regression)

### Community 256 - "bulk_selection.py"
Cohesion: 0.18
Nodes (14): ancestors_of(), _approval_visible(), _dcm_date_to_iso(), descendants_of(), _plan_approval_state(), _rt_labels(), _series_by_uid(), _series_modality() (+6 more)

### Community 258 - "Ya"
Cohesion: 0.28
Nodes (20): b(), F(), js(), Qa(), Ya(), c(), d(), f() (+12 more)

### Community 259 - "Utils"
Cohesion: 0.15
Nodes (5): BaseConstructor(), ctr(), getMethods(), Utils, Options()

### Community 260 - "client_app/forms.py"
Cohesion: 0.12
Nodes (7): GeneExpressionDataForm, Meta, PatientDicomFileForm, Meta, GeneExpressionData, Meta, PatientDicomFile

### Community 261 - "html/_static/english-stemmer.js"
Cohesion: 0.22
Nodes (8): r_R1(), r_R2(), r_shortv(), r_Step_1b(), r_Step_2(), r_Step_3(), r_Step_4(), r_Step_5()

### Community 262 - "_build/_static/english-stemmer.js"
Cohesion: 0.22
Nodes (8): r_R1(), r_R2(), r_shortv(), r_Step_1b(), r_Step_2(), r_Step_3(), r_Step_4(), r_Step_5()

### Community 264 - "SelectAdapter"
Cohesion: 0.13
Nodes (3): ArrayAdapter(), BaseAdapter(), SelectAdapter()

### Community 266 - "n"
Cohesion: 0.23
Nodes (21): a(), e(), i(), l(), n(), r(), s(), u() (+13 more)

### Community 267 - "LookupOutcomeType"
Cohesion: 0.33
Nodes (4): LookupOutcomeType, LookupOutcomeTypeSerializer, Meta, LookupOutcomeTypeViewSet

### Community 268 - "review.js"
Cohesion: 0.37
Nodes (14): changed(), collect(), comparable(), fieldValue(), initialize(), initializeSelect(), loadExisting(), operation() (+6 more)

### Community 292 - "html/_static/searchtools.js"
Cohesion: 0.18
Nodes (6): _displayItem(), _displayNextItem(), _escapeHTML(), _finishSearch(), Search, SearchResultKind

### Community 293 - "_build/_static/searchtools.js"
Cohesion: 0.18
Nodes (6): _displayItem(), _displayNextItem(), _escapeHTML(), _finishSearch(), Search, SearchResultKind

### Community 294 - "json"
Cohesion: 0.12
Nodes (14): _aggregate(), _append_doc(), _load_done(), load_notes(), load_pipelines(), main(), match_ratio(), pipeline_info() (+6 more)

### Community 295 - "RelatedObjectLookups.js"
Cohesion: 0.24
Nodes (10): addPopupIndex(), dismissAddRelatedObjectPopup(), dismissChangeRelatedObjectPopup(), dismissDeleteRelatedObjectPopup(), dismissRelatedLookupPopup(), removePopupIndex(), showAdminPopup(), showRelatedObjectLookupPopup() (+2 more)

### Community 296 - "XRegExp"
Cohesion: 0.16
Nodes (14): _arrayLikeToArray(), augment(), clipDuplicates(), copyRegex(), _createForOfIteratorHelper(), getNativeFlags(), hasNamedCapture(), isType() (+6 more)

### Community 297 - "LookupPathologyDescriptors"
Cohesion: 0.33
Nodes (4): LookupPathologyDescriptors, LookupPathologyDescriptorsSerializer, Meta, LookupPathologyDescriptorsViewSet

### Community 298 - "webauthn-json.js"
Cohesion: 0.27
Nodes (9): base64urlToBuffer(), bufferToBase64url(), convert(), create(), createRequestFromJSON(), createResponseToJSON(), get(), getRequestFromJSON() (+1 more)

### Community 299 - "Body"
Cohesion: 0.36
Nodes (6): Body(), consumed(), decode(), fileReaderReady(), readBlobAsArrayBuffer(), readBlobAsText()

### Community 300 - "Ks"
Cohesion: 0.14
Nodes (4): Bs(), js(), Ks, Xs()

### Community 302 - "draw"
Cohesion: 0.18
Nodes (16): a(), b(), c(), u(), draw(), r(), Fe(), Ge() (+8 more)

### Community 304 - "Ks"
Cohesion: 0.15
Nodes (4): Bs(), js(), Ks, Xs()

### Community 305 - "gs"
Cohesion: 0.14
Nodes (11): Ae(), as(), cs(), ds(), gs, hs(), ns(), os() (+3 more)

### Community 306 - "test_j2k_roundtrip.py"
Cohesion: 0.12
Nodes (13): compress_to_j2k_lossless(), is_compressible(), process_unprocessed_dicom(), check_file(), check_image(), check_no_pixel(), check_uncompressible(), discover() (+5 more)

### Community 307 - ".get_template_data"
Cohesion: 0.20
Nodes (4): _nav_active(), NavDropdown, NavLink, NavMobileItem

### Community 311 - "_classCallCheck"
Cohesion: 0.20
Nodes (12): BasicAuthentication(), _classCallCheck(), Client(), CoreJSONCodec(), ErrorMessage(), HTTPTransport(), JSONCodec(), LinkLookupError() (+4 more)

### Community 312 - "Headers"
Cohesion: 0.32
Nodes (4): Headers(), iteratorFor(), normalizeName(), normalizeValue()

### Community 313 - "chaviclient-dicom"
Cohesion: 0.15
Nodes (13): command, container_name, cpus, depends_on, env_file, image, mem_limit, ports (+5 more)

### Community 314 - "LookupRadiotherapyType"
Cohesion: 0.33
Nodes (4): LookupRadiotherapyType, LookupRadiotherapyTypeSerializer, Meta, LookupRadiotherapyTypeViewSet

### Community 315 - ".readthedocs.yaml"
Cohesion: 0.18
Nodes (10): build, os, tools, requirements, python, install, sphinx, configuration (+2 more)

### Community 316 - "actions.js"
Cohesion: 0.38
Nodes (8): checker(), clearAcross(), hide(), reset(), show(), showClear(), showQuestion(), updateCounter()

### Community 317 - "domManip"
Cohesion: 0.22
Nodes (11): buildFragment(), buildParams(), disableScript(), DOMEval(), domManip(), getAll(), isArrayLike(), remove() (+3 more)

### Community 321 - "kn"
Cohesion: 0.16
Nodes (17): An(), bl(), bn(), n(), cl(), In(), jn(), ke() (+9 more)

### Community 322 - "find_patient"
Cohesion: 0.15
Nodes (4): find_patient(), FindPatientTests, SanitizeTests, Task 3: Update `ingest.py` to resolve patient from running job

### Community 323 - "Containers"
Cohesion: 0.18
Nodes (10): Celery Configuration, Containers, DICOM Server, GPU Acceleration (Optional), Logs, Model store (model weights), Query/Retrieve networking, RabbitMQ Management UI (+2 more)

### Community 324 - "Help Text Expansion Plan (client_app models)"
Cohesion: 0.07
Nodes (29): 1.1 SiteConfiguration, 1.2 Project, 1.3 Patient, 1.4 PatientDicomFile, 2.1 DICOMStudy, 2.2 StudyTypeRule (admin config — human-only, no LLM exposure), 2.3 DICOMSeries / 2.4 DICOMInstance, 3.1 Diagnosis (+21 more)

### Community 326 - "_upsert_study"
Cohesion: 0.12
Nodes (11): _upsert_study(), _subop_stats(), 2. Connect-path comparison — the code is identical, 3. Production log analysis, 4. Discriminating checks (production host, read-only), 5. Findings — chavi_client `dicom_server`, 6. draw-client observations (context only — not to be changed unless asked), DICOM services audit — chavi_client vs draw-client-2.0 (+3 more)

### Community 328 - "LlmNerRecognizer"
Cohesion: 0.07
Nodes (19): 3-way A/B on the synthetic Indian docs (scripts/ab_deid_test.py), Engine architecture note (evaluated), Follow-up (2026-10-15): OpenMed engine + age/duration/allowlist fixes, Global Constraints, LLM NER Alternative for Text Deidentification — Implementation Plan, Part 1 — Data model, validation, config UI, Part 3 — Pipeline integration, dispatch, views, frontend, Self-Review (+11 more)

### Community 329 - "Information about icons in this directory"
Cohesion: 0.22
Nodes (8): Adding a new icon, Contributing SVG Icons, Example SVG Structure, ⚠️ Important: Changing Font Awesome Version, Information about icons in this directory, License, Modifications, Usage

### Community 330 - "data_import/models.py"
Cohesion: 0.05
Nodes (16): Step10ReviewForm, FieldLookupValues, Meta, FileColumnFieldValueMapping, Meta, FileDateFieldMapping, Meta, FileDefaultValues (+8 more)

### Community 331 - "Animation"
Cohesion: 0.22
Nodes (9): Animation(), camelCase(), createFxNow(), createTween(), defaultPrefilter(), fcamelCase(), getDefaultDisplay(), propFilter() (+1 more)

### Community 334 - "webauthn.js"
Cohesion: 0.44
Nodes (8): addForm(), addOrSignupForm(), authenticateForm(), createCredentials(), dispatchError(), getData(), loginForm(), signupForm()

### Community 337 - "Da"
Cohesion: 0.12
Nodes (5): Da, kn(), mn(), xn(), yn

### Community 338 - "chaviclient-database"
Cohesion: 0.36
Nodes (8): depends_on, depends_on, depends_on, condition, depends_on, condition, chaviclient-database, chaviclient-rabbitmq

### Community 339 - "qn"
Cohesion: 0.36
Nodes (7): b(), d(), g(), m(), p(), qn(), track()

### Community 340 - "Lookup App API Integration"
Cohesion: 0.25
Nodes (7): API URL Format, Authentication, Configuration, Customizing API Endpoints, Error Handling, Lookup App API Integration, Using the API Sync

### Community 341 - "LookupSizeUnits"
Cohesion: 0.33
Nodes (4): LookupSizeUnits, LookupSizeUnitsSerializer, Meta, LookupSizeUnitsViewSet

### Community 342 - "FileImportJSON"
Cohesion: 0.16
Nodes (5): PatientImportSerializer, Meta, FileImportJSON, Meta, ImportExecutorService

### Community 343 - "ks"
Cohesion: 0.21
Nodes (12): bi(), cr(), dr(), fr(), ja(), ks(), mr(), pr() (+4 more)

### Community 345 - "js/wNumb.min.js"
Cohesion: 0.43
Nodes (6): f(), h(), n(), r(), w(), x()

### Community 346 - "wnumb/wNumb.min.js"
Cohesion: 0.43
Nodes (6): f(), h(), n(), r(), w(), x()

### Community 348 - "Da"
Cohesion: 0.13
Nodes (4): Da, mn(), xn(), yn

### Community 349 - "LookupStagingSystem"
Cohesion: 0.33
Nodes (4): LookupStagingSystem, LookupStagingSystemSerializer, Meta, LookupStagingSystemViewSet

### Community 350 - "chaviclient-celery-beat"
Cohesion: 0.22
Nodes (9): command, container_name, cpus, env_file, image, mem_limit, restart, volumes (+1 more)

### Community 351 - "chaviclient-celery-deid-worker"
Cohesion: 0.22
Nodes (9): command, container_name, cpus, env_file, image, mem_limit, restart, volumes (+1 more)

### Community 352 - "chaviclient-celery-worker"
Cohesion: 0.22
Nodes (9): command, container_name, cpus, env_file, image, mem_limit, restart, volumes (+1 more)

### Community 353 - "chaviclient-database"
Cohesion: 0.22
Nodes (9): container_name, cpus, env_file, image, mem_limit, ports, restart, volumes (+1 more)

### Community 354 - "chaviclient-django"
Cohesion: 0.22
Nodes (9): command, container_name, cpus, env_file, image, mem_limit, restart, volumes (+1 more)

### Community 355 - "chaviclient-proxy"
Cohesion: 0.22
Nodes (9): container_name, cpus, depends_on, image, mem_limit, ports, restart, volumes (+1 more)

### Community 356 - "chaviclient-rabbitmq"
Cohesion: 0.22
Nodes (9): container_name, cpus, env_file, image, mem_limit, ports, restart, volumes (+1 more)

### Community 357 - "viewsets.py"
Cohesion: 0.04
Nodes (38): LookupAJCCStagePrefix, LookupCytogeneticAbnormality, LookupIHCResult, LookupIHCStainingIntensity, LookupMassUnits, LookupRadiotherapyModality, LookupSurgicalProcedures, LookupSystemicTherapyType (+30 more)

### Community 359 - "django"
Cohesion: 0.17
Nodes (6): entrypoint.docker.sh script, main(), export_csvs(), main(), parse_migrations(), patch_read_csv()

### Community 360 - "TestCase"
Cohesion: 0.05
Nodes (8): ClientConfigurationDeidValidationTests, ClientConfigurationDeidViewTests, ClientConfigurationSystem1CapabilityTests, CsvRowViewTests, DeidDispatchViewTests, DeidPipelineResolutionTests, FileUploadDetailDeidRenderTests, StagePlanningTests

### Community 362 - "static/extractor/review.js"
Cohesion: 0.37
Nodes (14): changed(), collect(), comparable(), fieldValue(), initialize(), initializeSelect(), loadExisting(), operation() (+6 more)

### Community 363 - "make_rt_dataset"
Cohesion: 0.30
Nodes (3): IngestSelectionFilterTests, make_rt_dataset(), _ref_sop_item()

### Community 364 - "LookupAJCCNStageDescriptor"
Cohesion: 0.33
Nodes (4): LookupAJCCNStageDescriptor, LookupAJCCNStageDescriptorSerializer, Meta, LookupAJCCNStageDescriptorViewSet

### Community 365 - "t"
Cohesion: 0.14
Nodes (14): get(), he(), Hi(), Ot(), pe(), qn(), ri(), set() (+6 more)

### Community 366 - "s"
Cohesion: 0.35
Nodes (14): l(), n(), r(), s(), b(), d(), f(), g() (+6 more)

### Community 369 - "invertBmp"
Cohesion: 0.33
Nodes (6): cacheInvertedBmp(), charCode(), dec(), hex(), invertBmp(), pad4()

### Community 375 - "LookupNodalAssessmentType"
Cohesion: 0.33
Nodes (4): LookupNodalAssessmentType, LookupNodalAssessmentTypeSerializer, Meta, LookupNodalAssessmentTypeViewSet

### Community 376 - "pandas"
Cohesion: 0.15
Nodes (8): import_csv_data(), Migration, import_csv_data(), Migration, import_csv_data(), Migration, import_csv_data(), Migration

### Community 378 - "BulkPatientListTests"
Cohesion: 0.10
Nodes (9): BulkPatientListTests, LookupFMACode, LookupICDCode, LookupFMACodeSerializer, Meta, LookupICDCodeSerializer, Meta, LookupFMACodeViewSet (+1 more)

### Community 380 - "FileImportUUIDValues"
Cohesion: 0.20
Nodes (3): FileImportUUIDValues, Meta, UUIDManager

### Community 381 - "nodeName"
Cohesion: 0.29
Nodes (7): boxModelAdjustment(), createButtonPseudo(), createInputPseudo(), curCSS(), getWidthOrHeight(), manipulationTarget(), nodeName()

### Community 383 - "._initBody"
Cohesion: 0.29
Nodes (4): bufferClone(), normalizeMethod(), Request(), Response()

### Community 384 - "primitiveToNode"
Cohesion: 0.29
Nodes (7): getArray(), getBoolean(), getContent(), getObject(), getString(), primitiveToNode(), unescapeKey()

### Community 385 - "LookupRadiotherapyVolumeType"
Cohesion: 0.33
Nodes (4): LookupRadiotherapyVolumeType, LookupRadiotherapyVolumeTypeSerializer, Meta, LookupRadiotherapyVolumeTypeViewSet

### Community 387 - "services"
Cohesion: 0.33
Nodes (5): services, volumes, chaviclient_app_data, chaviclient_postgres_data, chaviclient_rabbitmq_data

### Community 388 - "healthcheck"
Cohesion: 0.53
Nodes (6): healthcheck, healthcheck, interval, retries, test, timeout

### Community 390 - "Client-App Model Docstrings Implementation Plan"
Cohesion: 0.33
Nodes (5): Client-App Model Docstrings Implementation Plan, Global Constraints, Self-Review, Task 1: Docstring standard + lint test (failing first), Tasks 2–28: One docstring per model

### Community 391 - "diagnose-migrations.sh"
Cohesion: 0.53
Nodes (4): count_data_import_tables(), migration_applied(), migration_not_applied(), diagnose-migrations.sh script

### Community 392 - "repair-migrations.sh"
Cohesion: 0.53
Nodes (4): count_data_import_tables(), migration_applied(), migration_not_applied(), repair-migrations.sh script

### Community 396 - "PdfConversionMethod"
Cohesion: 0.15
Nodes (8): 1. Context & goals, Current state (verified), Hard constraint (from user), Non-goals / explicitly unchanged, PdfConversionMethod, Meta, default_method(), resolve_method()

### Community 398 - "ajax-form.js"
Cohesion: 0.50
Nodes (3): RFC-2046, doAjaxSubmit(), replaceDocument()

### Community 403 - "LookupComorbidity"
Cohesion: 0.33
Nodes (4): LookupComorbidity, LookupComorbiditySerializer, Meta, LookupComorbidityViewSet

### Community 404 - "export_selectable_fields.js"
Cohesion: 0.60
Nodes (3): hideUnselectedResourceFields(), onResourceSelected(), showSelectedResourceFields()

### Community 406 - "js/alpine.persist.js"
Cohesion: 0.70
Nodes (4): d(), g(), m(), p()

### Community 410 - "_highlight"
Cohesion: 0.67
Nodes (3): _highlight(), _highlightText(), SphinxHighlight

### Community 412 - "_highlight"
Cohesion: 0.67
Nodes (3): _highlight(), _highlightText(), SphinxHighlight

### Community 416 - "resources.py"
Cohesion: 0.07
Nodes (17): ModalityChoices, QualitativeLaboratoryResult, RadiationCourseTypeChoices, SpecimenTypeChoices, TumorFocalityChoices, LookupDrugRoute, LookupEpigeneticAbnormalityType, LookupSystemicTherapyRegimen (+9 more)

### Community 418 - "Command"
Cohesion: 0.40
Nodes (3): Command, line_of(), ok()

### Community 419 - "django_apps"
Cohesion: 0.07
Nodes (7): ClientAppConfig, DataImportConfig, DeidentificationConfig, DicomArchiveConfig, DicomServerConfig, LookupConfig, StyleguideConfig

### Community 420 - "Vs"
Cohesion: 0.39
Nodes (3): stop(), _update(), Vs

### Community 421 - "DicomFrontendTestCase"
Cohesion: 0.18
Nodes (3): DicomFrontendTestCase, TestConfigView, TestPermissionGating

### Community 422 - "_serialize_patient_clinical_data"
Cohesion: 0.03
Nodes (96): AdverseEffects, Meta, ConcomitantMedications, Meta, DateValidationMixin, DICOMStudyProject, Meta, Immunohistochemistry (+88 more)

### Community 424 - "RbacPermissionRequiredMixin"
Cohesion: 0.03
Nodes (30): Notification, Meta, NotificationType, AutoContinueTaskTests, BulkDICOMCompleteView, BulkDICOMConfirmationView, BulkDICOMMatchingView, BulkDICOMSessionListView (+22 more)

### Community 427 - "_parse_entity_output"
Cohesion: 0.27
Nodes (3): LlmNerParseError, _parse_entity_output(), LlmNerParseTests

### Community 432 - "LookupAJCCMStageDescriptor"
Cohesion: 0.33
Nodes (4): LookupAJCCMStageDescriptor, LookupAJCCMStageDescriptorSerializer, Meta, LookupAJCCMStageDescriptorViewSet

### Community 433 - "LookupStagingType"
Cohesion: 0.33
Nodes (4): LookupStagingType, LookupStagingTypeSerializer, Meta, LookupStagingTypeViewSet

### Community 438 - "LookupExpressionUnits"
Cohesion: 0.33
Nodes (4): LookupExpressionUnits, LookupExpressionUnitsSerializer, Meta, LookupExpressionUnitsViewSet

### Community 440 - "LookupGrade"
Cohesion: 0.33
Nodes (4): LookupGrade, LookupGradeSerializer, Meta, LookupGradeViewSet

### Community 442 - "probe_qr_capabilities"
Cohesion: 0.20
Nodes (4): probe_qr_capabilities(), Global Constraints, RT Instance Selection Implementation Plan (Bulk DICOM Retrieval), Self-Review (run before executing)

### Community 443 - "LookupSymptoms"
Cohesion: 0.33
Nodes (4): LookupSymptoms, LookupSymptomsSerializer, Meta, LookupSymptomsViewSet

### Community 444 - "LookupPerformanceStatus"
Cohesion: 0.33
Nodes (4): LookupPerformanceStatus, LookupPerformanceStatusSerializer, Meta, LookupPerformanceStatusViewSet

### Community 445 - "bi"
Cohesion: 0.18
Nodes (16): bi(), G(), Hr(), Ir(), L(), qr(), Se(), sn() (+8 more)

### Community 451 - "URL"
Cohesion: 0.40
Nodes (3): extractProtocol(), resolve(), URL()

### Community 453 - "LookupSeverity"
Cohesion: 0.33
Nodes (4): LookupSeverity, LookupSeveritySerializer, Meta, LookupSeverityViewSet

### Community 456 - "LookupTreatmentSequence"
Cohesion: 0.33
Nodes (4): LookupTreatmentSequence, LookupTreatmentSequenceSerializer, Meta, LookupTreatmentSequenceViewSet

### Community 465 - "theme.js"
Cohesion: 0.83
Nodes (3): cycleTheme(), initTheme(), setTheme()

### Community 471 - "Task 8: Treatment tables"
Cohesion: 0.20
Nodes (10): 8.1 OtherTreatment, 8.2 Radiotherapy, 8.3 RadiotherapyVolume, 8.4 RadiotherapyDoseVolumeData, 8.5 Surgery, 8.6 ConcomitantMedications, 8.7 SystemicTherapy, 8.8 SystemicTherapySchedule (+2 more)

### Community 479 - "resolve"
Cohesion: 0.67
Nodes (3): Identity(), resolve(), Thrower()

### Community 483 - "be"
Cohesion: 0.83
Nodes (4): be(), k(), xe(), ye()

### Community 486 - "ui.py"
Cohesion: 0.12
Nodes (7): Badge, FormField, InfoBox, SectionHeader, StatCard, StatTile, Tag

### Community 614 - "l"
Cohesion: 0.50
Nodes (4): ht(), vt(), l(), yt()

### Community 624 - "D"
Cohesion: 0.33
Nodes (7): kt(), Tt(), Ut(), D(), e(), h(), b()

### Community 634 - "import_filters.py"
Cohesion: 0.28
Nodes (3): get_item(), get_nested_item(), index()

### Community 636 - "Comorbidity"
Cohesion: 0.29
Nodes (4): ComorbidityForm, Meta, Comorbidity, Meta

### Community 637 - "Symptom"
Cohesion: 0.29
Nodes (4): SymptomForm, Meta, Symptom, Meta

### Community 638 - "norm_value"
Cohesion: 0.32
Nodes (4): match_records(), overlap(), norm_value(), score_records()

### Community 642 - "Task 6: Pathology and pathology-linked lab tables"
Cohesion: 0.29
Nodes (7): 6.1 Pathology (largest table), 6.2 Immunohistochemistry, 6.3 Cytogenetics, 6.4 SomaticGenomicAlterations, 6.5 GeneExpressionData, 6.6 EpigeneticData, Task 6: Pathology and pathology-linked lab tables

### Community 646 - "LookupClinicalSignificance"
Cohesion: 0.33
Nodes (4): LookupClinicalSignificance, LookupClinicalSignificanceSerializer, Meta, LookupClinicalSignificanceViewSet

### Community 647 - "LookupDoseUnits"
Cohesion: 0.33
Nodes (4): LookupDoseUnits, LookupDoseUnitsSerializer, Meta, LookupDoseUnitsViewSet

### Community 648 - "LookupGene"
Cohesion: 0.33
Nodes (4): LookupGene, LookupGeneSerializer, Meta, LookupGeneViewSet

### Community 649 - "LookupLaboratoryTest"
Cohesion: 0.33
Nodes (4): LookupLaboratoryTest, LookupLaboratoryTestSerializer, Meta, LookupLaboratoryTestViewSet

### Community 650 - "LookupLesionType"
Cohesion: 0.33
Nodes (4): LookupLesionType, LookupLesionTypeSerializer, Meta, LookupLesionTypeViewSet

### Community 651 - "LookupRadiotherapyTechnique"
Cohesion: 0.33
Nodes (4): LookupRadiotherapyTechnique, LookupRadiotherapyTechniqueSerializer, Meta, LookupRadiotherapyTechniqueViewSet

### Community 652 - "LookupResponseType"
Cohesion: 0.33
Nodes (4): LookupResponseType, LookupResponseTypeSerializer, Meta, LookupResponseTypeViewSet

### Community 654 - "LookupStageDescriptor"
Cohesion: 0.33
Nodes (4): LookupStageDescriptor, LookupStageDescriptorSerializer, Meta, LookupStageDescriptorViewSet

### Community 656 - "LookupSystemicAgent"
Cohesion: 0.33
Nodes (4): LookupSystemicAgent, LookupSystemicAgentSerializer, Meta, LookupSystemicAgentViewSet

### Community 657 - "LookupVolumeUnits"
Cohesion: 0.33
Nodes (4): LookupVolumeUnits, LookupVolumeUnitsSerializer, Meta, LookupVolumeUnitsViewSet

### Community 669 - "EpigeneticData"
Cohesion: 0.33
Nodes (4): EpigeneticDataForm, Meta, EpigeneticData, Meta

### Community 670 - "GermlineGenomicAlterations"
Cohesion: 0.33
Nodes (4): GermlineGenomicAlterationsForm, Meta, GermlineGenomicAlterations, Meta

### Community 671 - "LaboratoryResults"
Cohesion: 0.33
Nodes (4): LaboratoryResultsForm, Meta, LaboratoryResults, Meta

### Community 672 - "Lesion"
Cohesion: 0.33
Nodes (4): LesionForm, Meta, Lesion, Meta

### Community 673 - "LesionResponse"
Cohesion: 0.33
Nodes (4): LesionResponseForm, Meta, LesionResponse, Meta

### Community 674 - "Outcome"
Cohesion: 0.33
Nodes (4): OutcomeForm, Meta, Outcome, Meta

### Community 675 - "PatientReportedOutcome"
Cohesion: 0.33
Nodes (4): PatientReportedOutcomeForm, Meta, PatientReportedOutcome, Meta

### Community 676 - "RadiotherapyDoseVolumeData"
Cohesion: 0.33
Nodes (4): RadiotherapyDoseVolumeDataForm, Meta, RadiotherapyDoseVolumeData, Meta

### Community 677 - "SomaticGenomicAlterations"
Cohesion: 0.33
Nodes (4): SomaticGenomicAlterationsForm, Meta, SomaticGenomicAlterations, Meta

### Community 678 - "StageInformation"
Cohesion: 0.33
Nodes (4): StageInformationForm, Meta, StageInformation, Meta

### Community 693 - "A"
Cohesion: 1.00
Nodes (3): A(), et(), W()

## Knowledge Gaps
- **39 isolated node(s):** `RFC-2046`, `Card (page)`, `403 (page)`, `FK Relationship Tracking`, `Schema Discovery Service` (+34 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 4855 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **405 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Ei()` connect `url_policy.py` to `Li`, `Li`, `fn`, `Patient`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 85 inferred relationships involving `Patient` (e.g. with `PatientForm` and `UnifiedClinicalDataResource`) actually correct?**
  _`Patient` has 85 INFERRED edges - model-reasoned connections that need verification._
- **What connects `RFC-2046`, `Card (page)`, `403 (page)` to the rest of the system?**
  _39 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `xregexp.js` be split into smaller, more focused modules?**
  _Cohesion score 0.009259259259259259 - nodes in this community are weakly interconnected._
- **Why does `Me()` connect `EmbeddingIndexTests` to `n`, `jquery.min.js`, `LlmDeidEndToEndTests`, `Pe`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 82 inferred relationships involving `DICOMStudy` (e.g. with `DiagnosisUpdateView` and `ForeignKeyInitMixin`) actually correct?**
  _`DICOMStudy` has 82 INFERRED edges - model-reasoned connections that need verification._
- **Should `extractor/tasks.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03753127606338615 - nodes in this community are weakly interconnected._